"""Session service of the social floors (3 and 4): lifecycle, persistence and projection.

It owns no floor rule. Each turn is delegated to `floor_03.turn` / `floor_04.turn`; this module
supplies the session state, the optional LLM proposer (validated, with deterministic fallback),
the generic negotiation of the talk action, and the client-safe projection (D08/D11/D17:
impressions only, no secret, no raw relation metric, no puzzle solution).
"""

from __future__ import annotations

import logging
import os
import uuid
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from ..common.characters import first_name
from ..common.social.agents import DeterministicAgents
from ..common.social.models import (
    ROLE_ORDER,
    AgentMemory,
    CharacterState,
    Commitment,
    Relations,
    characters_from_previous_result,
    impression,
    memories_from_previous_result,
    spawn_tile,
)
from ..common.social.observation import agent_observation
from ..common.social.table import active_roles, visible_events
from ..common.text import tr
from ..floor_03 import dialogue as floor3_dialogue
from ..floor_03 import persistence as floor3_persistence
from ..floor_03 import turn as floor3_turn
from ..floor_03.rules import Floor3Handler, Floor3State
from ..floor_04 import persistence as floor4_persistence
from ..floor_04 import turn as floor4_turn
from ..floor_04.handoff import floor5_handoff
from ..floor_04.projection import public_projection as floor4_projection
from ..floor_04.rules import Floor4Handler, Floor4State
from .decision_log import DecisionLog
from .llm_adapter import _read_dotenv, adapter_from_env
from .repositories import InMemoryRepository, SessionRepository, SqliteRepository

__all__ = ["CampaignService", "InMemoryRepository", "Session", "SqliteRepository"]

logger = logging.getLogger("axiome.decisions")
PAYLOAD_VERSION = 2
TALK_TOPICS = frozenset({"cooperate", "deposit", "offer_clue", "request_clue"})


@dataclass
class Session:
    session_id: str
    player_role: str
    chars: dict[str, CharacterState]
    memories: dict[str, AgentMemory] = field(default_factory=dict)
    floor3: Floor3State = field(default_factory=Floor3State)
    floor4: Floor4State = field(default_factory=Floor4State)
    global_turn: int = 0
    events: list[dict] = field(default_factory=list)
    public_facts: list[str] = field(default_factory=list)
    floor_history: dict = field(default_factory=dict)
    floor5_handoff: dict | None = None
    private_notes: dict[str, str] = field(default_factory=dict)
    llm_proposals: int = 0
    fallback_proposals: int = 0

    def __post_init__(self) -> None:
        for role in ROLE_ORDER:
            self.memories.setdefault(role, AgentMemory())

    @property
    def floor(self) -> int:
        return 4 if self.floor3.finished else 3


def _repository_from_env() -> SessionRepository:
    """PostgreSQL when a DSN is configured and reachable, otherwise memory."""
    dsn = os.environ.get("AXIOME_DATABASE_URL") or os.environ.get("DATABASE_URL")
    if not dsn:
        env = _read_dotenv()
        if env.get("POSTGRES_USER"):
            dsn = (
                f"postgresql://{env['POSTGRES_USER']}:{env.get('POSTGRES_PASSWORD', '')}"
                f"@{env.get('DB_HOST', '127.0.0.1')}:{env.get('DB_PORT', '5433')}"
                f"/{env.get('POSTGRES_DB', 'axiome')}"
            )
    if not dsn:
        return InMemoryRepository()
    try:
        from .repositories import PostgresRepository

        return PostgresRepository(dsn)
    except Exception:  # unreachable database: the slice still runs in memory
        logger.warning("PostgreSQL unavailable, falling back to in-memory sessions")
        return InMemoryRepository()


class CampaignService:
    def __init__(
        self,
        repository: SessionRepository | None = None,
        agents=None,
        llm_adapter="env",
        decisions: DecisionLog | None = None,
    ):
        self.llm = adapter_from_env() if llm_adapter == "env" else llm_adapter
        self.decisions = decisions  # R-08b: record live proposals, feed them back on replay
        self.repo = repository if repository is not None else _repository_from_env()
        self.agents = agents or DeterministicAgents()
        self.f3 = Floor3Handler()
        self.f4 = Floor4Handler()
        self._sessions: dict[str, Session] = {}

    # -- lifecycle -----------------------------------------------------------
    def create_session(
        self,
        player_role: str,
        previous_floor_result: dict | None = None,
        session_id: str | None = None,
    ) -> Session:
        if player_role not in ROLE_ORDER:
            raise ValueError(f"unknown role {player_role!r}")
        if previous_floor_result:
            survivors = [
                str(c["id"])
                for c in previous_floor_result.get("characters", [])
                if not c.get("eliminated") and str(c.get("id")) in ROLE_ORDER
            ]
            if player_role not in survivors:
                raise ValueError(f"player {player_role!r} is not a survivor of the previous floor")
        previous = previous_floor_result or {}
        history = previous.get("floor_history")
        session = Session(
            session_id=session_id or uuid.uuid4().hex,
            player_role=player_role,
            chars=characters_from_previous_result(previous_floor_result),
            memories=memories_from_previous_result(previous_floor_result),
            public_facts=list(previous.get("public_events", [])),
            floor_history=dict(history) if isinstance(history, dict) else {},
            private_notes={
                k: str(v)
                for k, v in dict(previous.get("private_notes", {})).items()
                if k in ROLE_ORDER
            },
        )
        self._sessions[session.session_id] = session
        self._persist(session)
        return session

    def get(self, session_id: str) -> Session:
        if session_id in self._sessions:
            return self._sessions[session_id]
        payload = self.repo.load(session_id)
        if payload is None:
            raise KeyError(f"unknown session {session_id}")
        if payload.get("payload_version") != PAYLOAD_VERSION:
            raise KeyError(
                f"session {session_id} persisted in an older payload format "
                "(pre-restoration); restart a new game"
            )
        session = _deserialize_session(session_id, payload)
        self._sessions[session_id] = session
        return session

    @contextmanager
    def _atomic(self, session_id: str) -> Iterator[Session]:
        """All-or-nothing change: a rejected action leaves the last saved state live.

        The live session is dropped on any error, so the next `get` reloads the snapshot that
        was persisted after the previous accepted action.
        """
        session = self.get(session_id)
        try:
            yield session
        except BaseException:
            self._sessions.pop(session_id, None)
            raise
        self._persist(session)

    # -- turns ---------------------------------------------------------------
    def play_floor3_turn(
        self,
        session_id: str,
        human_choice: str,
        human_pledges: list[dict] | None = None,
        human_destination=None,
        puzzle_guess=None,
    ) -> dict:
        with self._atomic(session_id) as s:
            return self._floor3_turn(
                s, human_choice, human_pledges, human_destination, puzzle_guess
            )

    def _floor3_turn(self, s, human_choice, human_pledges, human_destination, puzzle_guess):
        max_turns = self.f3.config.max_turns
        result = floor3_turn.play_turn(
            s,
            s.floor3,
            self.f3,
            self.agents,
            self._decider(
                s,
                floor=3,
                context=lambda: floor3_turn.llm_context(s.floor3, max_turns),
                ask=lambda obs: self.llm.propose_choice(obs, list(floor3_turn.CHOICES)),
                accept=lambda actor, proposal: proposal,
            ),
            human_choice=human_choice,
            human_pledges=human_pledges,
            human_destination=human_destination,
            puzzle_guess=puzzle_guess,
        )
        return {**result, "projection": self.public_state(s)}

    def play_floor4_turn(
        self,
        session_id: str,
        human_actions: list[dict] | None = None,
        human_destination=None,
    ) -> dict:
        with self._atomic(session_id) as s:
            return self._floor4_turn(s, human_actions, human_destination)

    def _floor4_turn(self, s, human_actions, human_destination):
        if not s.floor3.finished:
            raise ValueError("floor 4 starts only after floor 3 resolution (D13 normal transition)")
        max_turns = self.f4.config.max_turns
        result = floor4_turn.play_turn(
            s,
            s.floor4,
            self.f4,
            self.agents,
            self._decider(
                s,
                floor=4,
                context=lambda: floor4_turn.llm_context(s.floor4, max_turns),
                ask=lambda obs: self.llm.propose_json(obs, floor4_turn.LLM_INSTRUCTION),
                accept=lambda actor, proposal: floor4_turn.validate_action(
                    s, s.floor4, actor, proposal
                ),
            ),
            human_actions=human_actions,
            human_destination=human_destination,
        )
        if s.floor4.finished:
            s.floor5_handoff = floor5_handoff(s, s.floor4, s.floor3.puzzle.solver_id)
            s.events.append(
                {
                    "type": "FLOOR5_HANDOFF_READY",
                    "next_floor": 5,
                    "audience": sorted(active_roles(s)),
                }
            )
        return {**result, "projection": self.public_state(s)}

    @staticmethod
    def _record_accepted_pledge(s: Session, player: str, target: str) -> None:
        """Create the commitment the player just accepted, as the next turn would have."""
        if s.floor == 3:
            state3 = s.floor3
            if any(
                c.status == "PENDING" and c.obligor == player and c.beneficiary == target
                for c in state3.pledges
            ):
                return
            state3.pledges.append(
                Commitment(
                    commitment_id=f"f3-pledge-{player}-{target}-t{state3.turn + 1}",
                    kind="COOPERATE_NEXT",
                    obligor=player,
                    beneficiary=target,
                    due_global_turn=s.global_turn + 1,
                )
            )
            return
        Floor4Handler.record_pledge(s.floor4, player, target, 1, s.global_turn, s.events)

    def _decider(
        self,
        s: Session,
        *,
        floor: int,
        context: Callable[[], dict],
        ask: Callable[[dict], Any],
        accept: Callable[[str, Any], Any],
    ) -> Callable[[dict[str, Any]], dict[str, Any]]:
        """Turn deterministic agent decisions into final ones, asking the LLM when enabled.

        A proposal is kept only if `accept` returns it (engine validation); otherwise the
        deterministic decision stands. Agents are asked in parallel: each sees only its own
        private observation (D08).
        """

        def decide(deterministic: dict[str, Any]) -> dict[str, Any]:
            log = self.decisions
            replaying = log is not None and log.replaying
            if (self.llm is None and not replaying) or not deterministic:
                s.fallback_proposals += len(deterministic)
                return dict(deterministic)
            if replaying:
                provider, model = log.provider, log.model
            else:
                provider, model = self.llm.provider_label, self.llm.model

            def one(actor: str) -> Any:
                observation = {**agent_observation(s, actor), **context()}
                if floor == 3:
                    observation["instruction_competitive"] = floor3_turn.LLM_INSTRUCTION
                if log is None:
                    raw = ask(observation)
                else:  # replay answers from the save and never calls the model
                    raw = log.ask(f"{floor}:{actor}", lambda: ask(observation))
                proposal = accept(actor, raw)
                source = "llm" if proposal else "fallback"
                if proposal:
                    s.llm_proposals += 1
                else:
                    s.fallback_proposals += 1
                final = proposal or deterministic[actor]
                # The decision itself is secret (hidden votes, D17): never written to logs.
                logger.info("AXIOME-DECISION actor=%s floor=%s source=%s", actor, floor, source)
                s.events.append(
                    {
                        "type": "LLM_PROPOSAL",
                        "actor": actor,
                        "floor": floor,
                        "provider": provider,
                        "model": model,
                        "source": source,
                        "audience": [actor],  # private audit only
                    }
                )
                return final

            with ThreadPoolExecutor(max_workers=len(deterministic)) as pool:
                return dict(zip(deterministic, pool.map(one, deterministic), strict=True))

        return decide

    # -- talk ----------------------------------------------------------------
    def talk(self, session_id: str, target: str, answer=None, topic: str | None = None) -> dict:
        """Memory-backed negotiation, plus the floor-3 clue topics.

        Topics: None / "cooperate" / "deposit" (negotiate a pledge), and on floor 3
        "offer_clue" / "request_clue" (see `floor_03.dialogue`).
        """
        if topic is not None and topic not in TALK_TOPICS:
            raise ValueError(f"unknown talk topic {topic!r}")
        if answer is not None and not isinstance(answer, bool):
            raise ValueError("answer must be true or false")
        with self._atomic(session_id) as s:
            return self._talk(s, target, answer, topic)

    def _talk(self, s: Session, target: str, answer, topic: str | None) -> dict:
        player = s.player_role
        if s.floor4.finished:
            raise ValueError("game is finished")
        if target not in s.chars or target == player:
            raise ValueError(f"invalid talk target {target!r}")
        if s.chars[player].eliminated:
            raise ValueError(f"player {player} is eliminated")
        actor = s.chars[target]
        if actor.eliminated:
            raise ValueError(f"{target} is eliminated")
        memory = s.memories[target]
        floor = s.floor
        name = first_name(target)
        pname = first_name(player)
        default_topic = "deposit" if floor == 4 else "cooperate"

        def record(topic_: str, answer_) -> None:
            memory.note_conversation(player, topic_, answer_, s.global_turn)
            s.memories[player].note_conversation(target, topic_, answer_, s.global_turn)

        def reply(text, decision=None, pledge=None, topic_=default_topic, clue=None) -> dict:
            return {
                "message": {
                    "speaker": name,
                    "speakerId": target,
                    "text": text,
                    "type": "character",
                },
                "decision": decision,
                "pledge": pledge,
                "clue": clue,
                "topic": topic_,
                "floor": floor,
            }

        if floor == 3 and topic in ("offer_clue", "request_clue"):
            act = (
                floor3_dialogue.offer_clue
                if topic == "offer_clue"
                else floor3_dialogue.request_clue
            )
            verdict, text, clue = act(s, s.floor3, target)
            record(topic, verdict)
            return reply(text, None, None, topic, clue)

        # ---- the player answers a pending offer ----------------------------
        if answer is not None:
            # Only an offer this character actually made can be answered; its topic comes
            # from the agent's memory, never from the request.
            if player not in memory.pending_offers:
                raise ValueError(f"{target} has no pending offer to answer")
            topic_ = memory.pending_offers[player]
            verdict = "accepted" if answer else "refused"
            memory.answered_offers[player] = verdict
            memory.pending_offers.pop(player, None)
            record(topic_, verdict)
            if not answer:
                text = tr(
                    "Comme tu veux, {name}. Je me souviendrai de ce refus dans mes prochaines "
                    "décisions.",
                    name=pname,
                )
                return reply(text, None, None, topic_)
            # The promise binds from here, on the server (D05/D06): the client neither has to
            # send it back nor can drop it to escape a broken promise.
            self._record_accepted_pledge(s, player, target)
            if floor == 3:
                pledge = {"obligor": player, "beneficiary": target}
                text = tr(
                    "Marché conclu, {name}. J'ai noté ta promesse pour le prochain tour, et je "
                    "surveillerai ton engagement.",
                    name=pname,
                )
            else:
                pledge = {"action": "pledge_deposit", "amount": 1, "beneficiary": target}
                text = tr(
                    "Marché conclu, {name}. Ton engagement de dépôt compte pour ce tour, et "
                    "j'agirai selon ton geste.",
                    name=pname,
                )
            return reply(text, None, pledge, topic_)

        # ---- start or revisit a cooperation / deposit negotiation ----------
        mood = impression(actor.relation_to(player))
        last = memory.last_conversation_with(player)
        pledges = s.floor4.pledges if floor == 4 else s.floor3.pledges
        pending_pledge = any(
            c.status == "PENDING" and c.obligor == player and c.beneficiary == target
            for c in pledges
        )
        held_cells = actor.energy_cells.get(target, 0)
        if mood == "HOSTILE":
            record("hostile", None)
            text = tr(
                "Éloigne-toi, {name}. Je ne coopérerai pas avec toi et je ne te promets rien.",
                name=pname,
            )
            return reply(text, None, None, "hostile")
        if player in memory.pending_offers:
            pending = memory.pending_offers[player]
            record(pending, None)
            text = tr(
                "Je t'ai proposé de coopérer et tu n'as pas encore répondu, {name}. "
                "Que décides-tu ?",
                name=pname,
            )
            return reply(text, {"kind": pending, "from": target}, None, pending)
        if memory.answered_offers.get(player) == "accepted" and pending_pledge:
            record(default_topic, "accepted")
            return reply(
                "Rappelle-toi : nous avons un accord, et ta promesse tient toujours. "
                "Respecte-la à ce tour."
            )
        if (
            memory.answered_offers.get(player) == "refused"
            and last is not None
            and s.global_turn - int(last.get("turn", 0)) < 3
        ):
            record(default_topic, None)
            return reply(
                tr(
                    "Tu as refusé mon offre tout à l'heure, {name}, et je ne la répéterai pas. "
                    "J'ai {credits} CR et {cells} cellules d'énergie, et j'agis en conséquence.",
                    name=pname,
                    credits=actor.credits,
                    cells=held_cells,
                )
            )

        reconsider = memory.answered_offers.get(player) == "refused"
        memory.pending_offers[player] = default_topic
        if floor == 3:
            offers = {
                "adrian": tr(
                    "J'ai {credits} CR et des informations qui peuvent changer l'issue. "
                    "Coopères-tu avec moi au prochain tour ?",
                    credits=actor.credits,
                ),
                "emma": "Coopérer pourrait nous servir à ce stade. Es-tu d'accord pour coopérer "
                "au prochain tour ?",
                "lena": tr(
                    "Je garde ma priorité pour moi, et j'ai {credits} CR. T'engages-tu à coopérer "
                    "au prochain tour, comme preuve ?",
                    credits=actor.credits,
                ),
            }
            base = offers.get(target) or "Es-tu d'accord pour coopérer au prochain tour ?"
        else:
            base = tr(
                "J'ai {credits} CR et {cells} cellules d'énergie. T'engages-tu à déposer une "
                "cellule dans le réacteur dans les deux prochains tours ?",
                credits=actor.credits,
                cells=held_cells,
            )
        if memory.betrayed_by.get(player, 0) > 0:
            base = tr(
                "Tu as déjà trahi ta promesse envers moi : je ne te ferai pas confiance "
                "facilement. {offer}",
                offer=base,
            )
        elif reconsider:
            base = tr(
                "Tu as refusé avant, {name}, mais la situation a changé. {offer}",
                name=pname,
                offer=base,
            )
        elif memory.answered_offers.get(player) == "accepted":
            base = tr("Tu as respecté notre accord la dernière fois. {offer}", offer=base)
        record(default_topic, None)
        return reply(base, {"kind": default_topic, "from": target}, None, default_topic)

    # -- projection ----------------------------------------------------------
    def public_state(self, s: Session) -> dict:
        """Client-safe projection: impressions only, no secrets, no raw trust metrics."""
        group = [
            {
                "id": role,
                "is_player": role == s.player_role,
                "eliminated": c.eliminated,
                "credits": c.credits,
                "integrity": c.integrity,
                "energy_cells": dict(c.energy_cells),
                "pos": list(c.pos),
                "inventory": dict(c.inventory),
                "impressions": {
                    t: impression(c.relation_to(t))
                    for t in ROLE_ORDER
                    if t != role and not s.chars[t].eliminated
                },
            }
            for role, c in ((r, s.chars[r]) for r in ROLE_ORDER)
        ]
        return {
            "session_id": s.session_id,
            "player_role": s.player_role,
            "global_turn": s.global_turn,
            "ai_status": {
                "mode": self.llm.provider_label if self.llm is not None else "deterministic",
                "model": self.llm.model if self.llm is not None else "local-policy",
                "llm_proposals": s.llm_proposals,
                "fallback_proposals": s.fallback_proposals,
            },
            "public_facts": list(s.public_facts),
            # The player's own private note only, never another competitor's.
            "player_private_note": s.private_notes.get(s.player_role, ""),
            "floor3": Floor3Handler.public_projection(
                s.floor3,
                active_roles(s),
                player_role=s.player_role,
                eliminated_roles=[r for r in ROLE_ORDER if s.chars[r].eliminated],
            ),
            "floor4": floor4_projection(s, s.floor4, self.f4.config.max_turns),
            "group": group,
            "events": visible_events(s),
            "floor5_handoff": s.floor5_handoff,
        }

    def _persist(self, s: Session) -> None:
        self.repo.save(s.session_id, _serialize_session(s))


# ---------------------------------------------------------------------------
# Session snapshot (payload_version 2) for restart restoration.
# ---------------------------------------------------------------------------


def _relation_dict(relation: Relations) -> dict:
    return {
        "trust": relation.trust,
        "affinity": relation.affinity,
        "suspicion": relation.suspicion,
        "hostility": relation.hostility,
    }


def _serialize_session(s: Session) -> dict:
    return {
        "payload_version": PAYLOAD_VERSION,
        "player_role": s.player_role,
        "global_turn": s.global_turn,
        "floor3_finished": s.floor3.finished,
        "floor4_finished": s.floor4.finished,
        "events": s.events,
        "public_facts": s.public_facts,
        "floor_history": s.floor_history,
        "floor5_handoff": s.floor5_handoff,
        "private_notes": dict(s.private_notes),
        "llm_proposals": s.llm_proposals,
        "fallback_proposals": s.fallback_proposals,
        "characters": {
            role: {
                "integrity": c.integrity,
                "credits": c.credits,
                "energy_cells": c.energy_cells,
                "inventory": dict(c.inventory),
                "pos": list(c.pos),
                "eliminated": c.eliminated,
                "relations": {t: _relation_dict(rel) for t, rel in c.relations.items()},
            }
            for role, c in s.chars.items()
        },
        "memories": {
            role: {
                "fulfilled_by": dict(m.fulfilled_by),
                "betrayed_by": dict(m.betrayed_by),
                "betrayals_suffered": m.betrayals_suffered,
                "conversations": [dict(c) for c in m.conversations],
                "pending_offers": dict(m.pending_offers),
                "answered_offers": dict(m.answered_offers),
            }
            for role, m in s.memories.items()
        },
        "floor3": floor3_persistence.dump(s.floor3),
        "floor4": floor4_persistence.dump(s.floor4),
    }


def _deserialize_character(role: str, raw: dict) -> CharacterState:
    cells = raw.get("energy_cells", 0)
    character = CharacterState(
        id=role,
        integrity=raw.get("integrity", 100),
        credits=raw.get("credits", 5),
        energy_cells=(
            {r: int(cells.get(r, 0)) for r in ROLE_ORDER}
            if isinstance(cells, dict)
            else {r: 0 for r in ROLE_ORDER}
        ),
        inventory=dict(raw.get("inventory", {})),
        pos=tuple(raw.get("pos", spawn_tile(role, 3))),
        eliminated=bool(raw.get("eliminated", False)),
    )
    defaults = (("trust", 50), ("affinity", 50), ("suspicion", 0), ("hostility", 0))
    for target, rel in raw.get("relations", {}).items():
        character.relations[target] = Relations(**{k: int(rel.get(k, d)) for k, d in defaults})
    return character


def _deserialize_memory(raw: dict) -> AgentMemory:
    conversations = raw.get("conversations") if isinstance(raw.get("conversations"), list) else []
    return AgentMemory(
        fulfilled_by=dict(raw.get("fulfilled_by", {})),
        betrayed_by=dict(raw.get("betrayed_by", {})),
        betrayals_suffered=int(raw.get("betrayals_suffered", 0)),
        conversations=[dict(c) for c in conversations if isinstance(c, dict)][-20:],
        pending_offers=dict(raw.get("pending_offers", {})),
        answered_offers=dict(raw.get("answered_offers", {})),
    )


def _deserialize_session(session_id: str, p: dict) -> Session:
    return Session(
        session_id=session_id,
        player_role=p["player_role"],
        chars={r: _deserialize_character(r, p["characters"].get(r, {})) for r in ROLE_ORDER},
        memories={r: _deserialize_memory(p.get("memories", {}).get(r, {})) for r in ROLE_ORDER},
        floor3=floor3_persistence.load(p["floor3"]),
        floor4=floor4_persistence.load(p["floor4"]),
        global_turn=int(p["global_turn"]),
        events=list(p.get("events", [])),
        public_facts=list(p.get("public_facts", [])),
        floor_history=dict(p.get("floor_history", {})),
        floor5_handoff=p.get("floor5_handoff"),
        private_notes=dict(p.get("private_notes", {})),
        llm_proposals=int(p.get("llm_proposals", 0)),
        fallback_proposals=int(p.get("fallback_proposals", 0)),
    )
