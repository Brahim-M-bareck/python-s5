"""Campaign slice service: historical Floor 1-2 transition -> Floor 3 -> Floor 4 -> Floor 5 handoff.

Owns simultaneous turn resolution (human choice + independent LLM/deterministic agents),
dynamic memory-backed character conversations & clue exchange, public projection
(D08/D11/D17: impressions only, no secrets, no raw trust metrics, no puzzle solution),
event accumulation, decision source telemetry, and persistence through a repository port.
"""

from __future__ import annotations

import json
import logging
import sqlite3
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Protocol

from .agents import PROFILE_GOALS, DeterministicAgents
from .floor_03 import (
    CHARACTER_CLUE,
    COOPERATE,
    Floor3Handler,
    Floor3State,
    PuzzleState,
    evaluate_clue_exchange,
)
from .floor_04 import MARKET, Floor4Handler, Floor4State
from .llm_adapter import adapter_from_env
from .models import (
    GRID_H,
    GRID_W,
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

logger = logging.getLogger("axiome.decisions")


class SessionRepository(Protocol):
    def save(self, session_id: str, snapshot: dict) -> None: ...
    def load(self, session_id: str) -> dict | None: ...


class InMemoryRepository:
    def __init__(self) -> None:
        self._data: dict[str, dict] = {}

    def save(self, session_id: str, snapshot: dict) -> None:
        self._data[session_id] = json.loads(json.dumps(snapshot))

    def load(self, session_id: str) -> dict | None:
        raw = self._data.get(session_id)
        return json.loads(json.dumps(raw)) if raw else None


class SqliteRepository:
    """TEST-ONLY adapter (isolated unit tests). Primary persistence is PostgreSQL 17."""

    def __init__(self, path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._conn.execute(
                "CREATE TABLE IF NOT EXISTS floor34_sessions "
                "(session_id TEXT PRIMARY KEY, snapshot TEXT NOT NULL)"
            )
            self._conn.commit()

    def save(self, session_id: str, snapshot: dict) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO floor34_sessions VALUES (?, ?)",
                (session_id, json.dumps(snapshot)),
            )
            self._conn.commit()

    def load(self, session_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT snapshot FROM floor34_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        return json.loads(row[0]) if row else None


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
        for r in ROLE_ORDER:
            self.memories.setdefault(r, AgentMemory())


class CampaignService:
    def __init__(self, repository: SessionRepository | None = None, agents=None, llm_adapter="env"):
        self.llm = adapter_from_env() if llm_adapter == "env" else llm_adapter
        if repository is not None:
            self.repo = repository
        else:
            import os
            dsn = os.environ.get("AXIOME_DATABASE_URL") or os.environ.get("DATABASE_URL")
            if not dsn:
                from .llm_adapter import _read_dotenv
                env = _read_dotenv()
                if env.get("POSTGRES_USER"):
                    dsn = (
                        f"postgresql://{env['POSTGRES_USER']}:{env.get('POSTGRES_PASSWORD', '')}"
                        f"@{env.get('DB_HOST', '127.0.0.1')}:{env.get('DB_PORT', '5433')}"
                        f"/{env.get('POSTGRES_DB', 'axiome')}"
                    )
            if dsn:
                try:
                    from .postgres_repository import PostgresRepository
                    self.repo = PostgresRepository(dsn)
                except Exception:
                    self.repo = InMemoryRepository()
            else:
                self.repo = InMemoryRepository()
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
            survivor_ids = [
                str(c["id"]) for c in previous_floor_result.get("characters", [])
                if not c.get("eliminated") and str(c.get("id")) in ROLE_ORDER
            ]
            if player_role not in survivor_ids:
                raise ValueError(f"player {player_role!r} is not a survivor of the previous floor")
        prev = previous_floor_result or {}
        session = Session(
            session_id=session_id or uuid.uuid4().hex,
            player_role=player_role,
            chars=characters_from_previous_result(previous_floor_result),
            memories=memories_from_previous_result(previous_floor_result),
            public_facts=list(prev.get("public_events", [])),
            floor_history=dict(prev.get("floor_history", {})) if isinstance(prev.get("floor_history"), dict) else {},
            private_notes={
                k: str(v) for k, v in dict(prev.get("private_notes", {})).items()
                if k in ROLE_ORDER
            },
        )
        self._sessions[session.session_id] = session
        self.repo.save(session.session_id, _serialize_session(session))
        return session

    def get(self, session_id: str) -> Session:
        if session_id in self._sessions:
            return self._sessions[session_id]
        payload = self.repo.load(session_id)
        if payload is None:
            raise KeyError(f"unknown session {session_id}")
        if payload.get("payload_version") != 2:
            raise KeyError(
                f"session {session_id} persisted in an older payload format "
                "(pre-restoration); restart a new game"
            )
        session = _deserialize_session(session_id, payload)
        self._sessions[session_id] = session
        return session

    # -- private agent observation & LLM proposals ---------------------------
    def _agent_observation(self, s: Session, actor: str) -> dict:
        """Private observation: strictly this agent's memory/resources/goal plus public state."""
        me = s.chars[actor]
        mem = s.memories[actor]
        return {
            "personnage": actor,
            "objectif_individuel": PROFILE_GOALS.get(actor, ""),
            "tour_global": s.global_turn,
            "mes_credits": me.credits,
            "mon_integrite": me.integrity,
            "mes_cellules": me.energy_cells.get(actor, 0),
            "mon_inventaire": dict(me.inventory),
            "ma_memoire": {
                "promesses_tenues_recues_de": dict(mem.fulfilled_by),
                "trahisons_subies_de": dict(mem.betrayed_by),
                "nb_trahisons_subies": mem.betrayals_suffered,
                "conversations_recentes": [dict(c) for c in mem.conversations[-5:]],
                "offres_en_attente": dict(mem.pending_offers),
                "dernieres_reponses": dict(mem.answered_offers),
            },
            "mes_impressions": {t: impression(me.relation_to(t)) for t in ROLE_ORDER if t != actor},
            "etat_public_groupe": [
                {
                    "id": r,
                    "credits": s.chars[r].credits,
                    "integrite": s.chars[r].integrity,
                    "elimine": s.chars[r].eliminated,
                }
                for r in ROLE_ORDER
            ],
            "ma_note_privee": s.private_notes.get(actor, ""),
        }

    def _llm_floor3_choice(self, s: Session, actor: str, deterministic: str) -> str:
        if self.llm is None:
            s.fallback_proposals += 1
            return deterministic
        obs = self._agent_observation(s, actor)
        obs.update({
            "etage": 3,
            "tours_restants": max(0, 5 - s.floor3.turn),
            "engagements_publics": [
                {"de": c.obligor, "pour": c.beneficiary}
                for c in s.floor3.pledges if c.status == "PENDING"
            ],
        })
        obs["instruction_competitive"] = (
            "أنت متنافس مستقل تلعب للفوز شخصياً، ولست جزءاً من فريق دائم. "
            "قيّم ذاكرتك ومواردك وخيانات الآخرين قبل اختيار cooperate أو keep_reward أو abstain."
        )
        proposed = self.llm.propose_choice(obs, ["cooperate", "keep_reward", "abstain"])
        if proposed:
            s.llm_proposals += 1
            source = "llm"
        else:
            s.fallback_proposals += 1
            source = "fallback"
        print(
            f"AXIOME-DECISION actor={actor} floor=3 source={source} choice={proposed or deterministic}",
            flush=True,
        )
        s.events.append({
            "type": "LLM_PROPOSAL",
            "actor": actor,
            "floor": 3,
            "provider": self.llm.provider_label,
            "model": self.llm.model,
            "source": source,
            "audience": [actor],  # private audit only
        })
        return proposed or deterministic

    def _llm_floor4_action(self, s: Session, actor: str, deterministic: dict) -> dict:
        if self.llm is None:
            s.fallback_proposals += 1
            return deterministic
        obs = self._agent_observation(s, actor)
        obs.update({
            "etage": 4,
            "tour": s.floor4.turn + 1,
            "max_tours": 8,
            "depose": s.floor4.deposited,
            "requis": s.floor4.required_cells,
            "stock": dict(s.floor4.stock),
            "prix": {k: v["price"] for k, v in MARKET.items()},
        })
        parsed = self.llm.propose_json(
            obs,
            "أنت متنافس مستقل في الطابق الرابع. اقترح إجراءً واحداً بصيغة JSON فقط من بين: "
            '{"action":"buy","item_id":"energy_cell|repair_kit|confidential_document|protection_token","amount":1}, '
            '{"action":"deposit_energy","amount":1}, {"action":"use_repair_kit","amount":1}, '
            '{"action":"pledge_deposit","amount":1,"beneficiary":"<role>"}, {"action":"wait"}.',
        )
        action = self._validate_floor4_action(s, actor, parsed)
        if action is not None:
            s.llm_proposals += 1
            source = "llm"
        else:
            s.fallback_proposals += 1
            source = "fallback"
        print(
            f"AXIOME-DECISION actor={actor} floor=4 source={source} action={(action or deterministic).get('action')}",
            flush=True,
        )
        s.events.append({
            "type": "LLM_PROPOSAL",
            "actor": actor,
            "floor": 4,
            "provider": self.llm.provider_label,
            "model": self.llm.model,
            "source": source,
            "audience": [actor],
        })
        return action or deterministic

    @staticmethod
    def _validate_floor4_action(s: Session, actor: str, parsed) -> dict | None:
        if not isinstance(parsed, dict):
            return None
        kind = parsed.get("action")
        me = s.chars[actor]
        if kind == "wait":
            return {"action": "wait"}
        if kind == "buy" and parsed.get("item_id") in MARKET:
            item_id = parsed["item_id"]
            amount = parsed.get("amount", 1)
            price = MARKET[item_id]["price"]
            if (
                isinstance(amount, int)
                and 1 <= amount <= 3
                and s.floor4.stock.get(item_id, 0) >= amount
                and me.credits >= price * amount
            ):
                return {"action": "buy", "item_id": item_id, "amount": amount}
        if kind == "deposit_energy":
            amount = parsed.get("amount", 0)
            held = me.energy_cells.get(actor, 0)
            if isinstance(amount, int) and 1 <= amount <= held:
                return {"action": "deposit_energy", "amount": amount}
        if kind == "use_repair_kit":
            if me.inventory.get("repair_kit", 0) >= 1:
                return {"action": "use_repair_kit", "amount": 1}
        if kind == "pledge_deposit":
            bene = parsed.get("beneficiary")
            amount = parsed.get("amount", 0)
            if bene in s.chars and bene != actor and isinstance(amount, int) and amount >= 1:
                return {"action": "pledge_deposit", "amount": amount, "beneficiary": bene}
        return None

    # -- movement ------------------------------------------------------------
    def _apply_movement(self, s: Session, actor: str, dest, events: list[dict]) -> None:
        if not dest:
            return
        c = s.chars[actor]
        tx = max(0, min(GRID_W - 1, int(dest[0])))
        ty = max(0, min(GRID_H - 1, int(dest[1])))
        x, y = c.pos
        for _ in range(6):
            if x == tx and y == ty:
                break
            if x != tx:
                x += 1 if tx > x else -1
            elif y != ty:
                y += 1 if ty > y else -1
        if (x, y) != c.pos:
            events.append({
                "type": "MOVEMENT",
                "actor": actor,
                "from": list(c.pos),
                "to": [x, y],
                "audience": sorted(self._active(s)),
            })
            c.pos = (x, y)

    # -- dynamic memory-backed conversations & clue exchange -----------------
    _DISPLAY_AR = {"victor": "فيكتور", "lena": "لينا", "adrian": "أدريان", "emma": "إيما"}

    def talk(self, session_id: str, target: str, answer=None, topic: str | None = None) -> dict:
        """Memory-backed, personality-driven competitive dialogue & clue exchange.

        Supported topics:
          - None / "cooperate" / "deposit": negotiate cooperation or deposit pledge.
          - "request_clue": ask `target` for their private Floor 3 clue (may share
            true clue, deceive, or refuse — never leaks deception flag to client!).
          - "offer_clue": share the player's own starting clue with `target` to build
            trust and unlock reciprocity.
        """
        s = self.get(session_id)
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
        mem = s.memories[target]
        pmem = s.memories[player]
        floor = 4 if s.floor3.finished else 3
        name = self._DISPLAY_AR.get(target, target)
        pname = self._DISPLAY_AR.get(player, player)
        default_topic = "deposit" if floor == 4 else "cooperate"

        def record(topic_: str, answer_):
            mem.note_conversation(player, topic_, answer_, s.global_turn)
            pmem.note_conversation(target, topic_, answer_, s.global_turn)
            self._persist(s)

        def reply(text_: str, decision_=None, pledge_=None, topic_: str = default_topic, clue_=None):
            return {
                "message": {"speaker": name, "speakerId": target, "text": text_, "type": "character"},
                "decision": decision_,
                "pledge": pledge_,
                "clue": clue_,
                "topic": topic_,
                "floor": floor,
            }

        # ---- Floor 3: Offer the player's own starting clue to earn reciprocity -----
        if topic == "offer_clue" and floor == 3:
            if target in s.floor3.puzzle.shared_clue_with:
                record("offer_clue", "already_shared")
                return reply("سبق أن شاركتني هذا التلميح. إن كنتَ تريد شيئاً مقابله، اطلبه مباشرة.", None, None, "offer_clue")
            s.floor3.puzzle.shared_clue_with.add(target)
            s.floor3.puzzle.clue_conversation_topics.add(f"offered:{target}")
            rel = actor.relation_to(player)
            rel.apply(d_trust=12, d_suspicion=-6)
            # TEMPORARY integration rule (option 1): offering the player's own clue
            # clears THIS character's hostility toward the player, making their clue
            # reachable via request_clue even when the carried relation was HOSTILE.
            if impression(rel) == "HOSTILE":
                rel.hostility = 0
            mem.note_fulfilled(player)
            record("offer_clue", "accepted")
            s.events.append({
                "type": "FLOOR3_CLUE_OFFERED",
                "from": player,
                "to": target,
                "audience": sorted({player, target}),
            })
            if target == "lena":
                txt = f"أحسنتَ بتقديم الدليل أولاً يا {pname}. هذا ما كنتُ أنتظره — يمكنك الآن سؤالي عن معلومتي."
            elif target == "emma":
                txt = f"شكراً لثقتك يا {pname}! سأخذ هذا بعين الاعتبار عند تبادل المعلومات."
            else:
                txt = f"معلومة مثيرة للاهتمام يا {pname}. لن أضمن لك شيئاً بعد، لكنك كسبتَ انتباهي."
            return reply(
                txt,
                None,
                None,
                "offer_clue",
                {"shared_with": target, "hint": CHARACTER_CLUE[player]},
            )

        # ---- Floor 3: Request private clue from NPC ------------------------
        if topic == "request_clue" and floor == 3:
            already = s.floor3.puzzle.clues_received.get(target)
            if already:
                record("request_clue", "repeated")
                return reply(f"سبق وأعطيتك معلومتي: «{already}».", None, None, "request_clue", {"from": target, "text": already})

            player_cooperated = any(
                v.get(player) == COOPERATE for v in s.floor3.votes_by_turn.values()
            )
            outcome, clue_text, is_deceptive, pos_known = evaluate_clue_exchange(
                target=target,
                target_char=actor,
                target_memory=mem,
                requester_id=player,
                requester_char=s.chars[player],
                floor3_turn=s.floor3.turn,
                player_shared_clue_with=s.floor3.puzzle.shared_clue_with,
                player_cooperated_this_floor=player_cooperated,
            )
            if outcome in ("shared_true", "deceived") and clue_text:
                s.floor3.puzzle.clues_received[target] = clue_text
                if is_deceptive:
                    s.floor3.puzzle.deceptive_givers.add(target)
                if pos_known is not None:
                    s.floor3.puzzle.known_positions.add(pos_known)
                s.floor3.puzzle.clue_conversation_topics.add(f"clue:{target}")
                record("request_clue", "shared")
                s.events.append({
                    "type": "FLOOR3_CLUE_RECEIVED",
                    "from": target,
                    "to": player,
                    "audience": [player],  # private to receiver; never spoils lies!
                })
                if target == "lena":
                    intro = "أثبتَّ حسن نيتك، لذا سأشاركك ما لديّ بدقة: "
                elif target == "emma":
                    intro = "بما أننا نتصرف بإنصاف، إليك تلميحي: "
                else:
                    intro = "تفضّل هذه المعلومة — استخدمها بحكمة: "
                # Client receives {from, text} ONLY; deceptive flag stays strictly server-side!
                return reply(intro + clue_text, None, None, "request_clue", {"from": target, "text": clue_text})

            record("request_clue", "refused")
            if target == "lena":
                refuse_txt = "لن أعطيك معلومتي بلا مقابل أو دليل. شاركني تلميحك أولاً أو أثبت التزامك."
            elif target == "emma":
                refuse_txt = "لا أستطيع المجازفة الآن. أظهر تعاوناً حقيقياً وسأشاركك ما أعرف."
            else:
                refuse_txt = f"معلوماتي ليست مجانية يا {pname}. أثبت لي أولاً لماذا يجب أن أساعدك."
            return reply(refuse_txt, None, None, "request_clue")

        # ---- Player answers a pending offer -------------------------------
        if answer is not None:
            topic_ = topic or mem.pending_offers.get(player) or default_topic
            verdict = "accepted" if answer else "refused"
            mem.answered_offers[player] = verdict
            mem.pending_offers.pop(player, None)
            record(topic_, verdict)
            if answer:
                pledge_ = (
                    {"obligor": player, "beneficiary": target}
                    if floor == 3
                    else {"action": "pledge_deposit", "amount": 1, "beneficiary": target}
                )
                text_ = (
                    f"اتفقنا يا {pname}. سجّلتُ وعدك للدور القادم، وسأراقب التزامك."
                    if floor == 3
                    else f"اتفقنا يا {pname}. أضفنا تعهّد الإيداع لهذا الدور، وسأتصرف بناءً على فعلك."
                )
                return reply(text_, None, pledge_, topic_)
            return reply(f"كما تشاء يا {pname}. سأتذكّر رفضك هذا في قراراتي القادمة.", None, None, topic_)

        # ---- Start or revisit a cooperation/deposit negotiation ------------
        imp = impression(actor.relation_to(player))
        last = mem.last_conversation_with(player)
        pending_pledge = any(
            c.status == "PENDING" and c.obligor == player and c.beneficiary == target
            for c in (s.floor4.pledges if floor == 4 else s.floor3.pledges)
        )
        held_cells = actor.energy_cells.get(target, 0)
        if imp == "HOSTILE":
            record("hostile", None)
            return reply(f"ابتعد عنّي يا {pname}. لن أتعاون معك ولن أعدك بشيء.", None, None, "hostile")
        if player in mem.pending_offers:
            record(mem.pending_offers[player], None)
            return reply(
                f"كنتُ قد سألتُك عن التعاون ولم تُجب بعد يا {pname}. ما قرارك؟",
                {"kind": mem.pending_offers[player], "from": target},
                None,
                mem.pending_offers[player],
            )
        if mem.answered_offers.get(player) == "accepted" and pending_pledge:
            record(default_topic, "accepted")
            return reply("تذكّر: اتفقنا مسبقاً، ووعدك ما زال قائماً. التزم به في هذا الدور.")
        if (
            mem.answered_offers.get(player) == "refused"
            and last is not None
            and s.global_turn - int(last.get("turn", 0)) < 3
        ):
            record(default_topic, None)
            return reply(
                f"رفضتَ عرضي قبل قليل يا {pname}، ولن أكرّره الآن. لديّ {actor.credits} قرشاً "
                f"و{held_cells} خلية طاقة، وأتصرّف على هذا الأساس."
            )

        reconsider = mem.answered_offers.get(player) == "refused"
        mem.pending_offers[player] = default_topic
        if floor == 3:
            base = {
                "adrian": f"لديّ {actor.credits} قرشاً ومعلومات قد تغيّر النتيجة. هل تتعاون معي في الدور القادم؟",
                "emma": "قد يكون التعاون مفيداً لنا في هذه المرحلة. هل تتفق على التعاون في الدور القادم؟",
                "lena": f"أحتفظ بأولويتي لنفسي، ولديّ {actor.credits} قرشاً. هل تلتزم بالتعاون في الدور القادم كدليل؟",
            }.get(target, "هل تتفق على التعاون في الدور القادم؟")
        else:
            base = (
                f"لديّ {actor.credits} قرشاً و{held_cells} خلية طاقة. "
                "هل تتعهّد بإيداع خلية في المفاعل خلال الدورين القادمين؟"
            )
        if mem.betrayed_by.get(player, 0) > 0:
            base = "أخلفتَ وعدك معي سابقاً، لذا لن أثق بك بسهولة. " + base
        elif reconsider:
            base = f"رفضتَ من قبل يا {pname}، لكن الظروف تغيّرت. " + base
        elif mem.answered_offers.get(player) == "accepted":
            base = "احترمتَ اتفاقنا سابقاً. " + base
        record(default_topic, None)
        return reply(base, {"kind": default_topic, "from": target}, None, default_topic)

    # -- floor 3 -------------------------------------------------------------
    def play_floor3_turn(
        self,
        session_id: str,
        human_choice: str,
        human_pledges: list[dict] | None = None,
        human_destination=None,
        puzzle_guess=None,
    ) -> dict:
        s = self.get(session_id)
        if s.floor3.finished:
            raise ValueError("floor 3 already finished; use its result to enter floor 4")
        active = [r for r in ROLE_ORDER if s.chars[r].active]
        pledge_map = {p.obligor: COOPERATE for p in s.floor3.pledges if p.status == "PENDING"}
        choices: dict[str, str] = {}
        det_choices: dict[str, str] = {}
        for role in active:
            if role == s.player_role:
                choices[role] = human_choice
            else:
                det_choices[role] = self.agents.floor3_choice(
                    role, s.floor3.turn + 1, self.f3.config.max_turns, active, pledge_map, s.memories[role]
                )
        if self.llm is not None and det_choices:
            with ThreadPoolExecutor(max_workers=len(det_choices)) as ex:
                for role, final in zip(
                    det_choices,
                    ex.map(lambda r: self._llm_floor3_choice(s, r, det_choices[r]), det_choices),
                ):
                    choices[role] = final
        else:
            s.fallback_proposals += len(det_choices)
            choices.update(det_choices)

        # Agents pledge ONLY when their independent strategy approves it!
        pledges = list(human_pledges or [])
        for role in active:
            if role != s.player_role and hasattr(self.agents, "should_pledge_floor3"):
                if self.agents.should_pledge_floor3(
                    role, s.floor3.turn + 1, self.f3.config.max_turns, s.memories[role], human_choice
                ):
                    pledges.append({"obligor": role, "beneficiary": s.player_role})

        # Independent movements.
        for role in active:
            if role == s.player_role:
                self._apply_movement(s, role, human_destination, s.events)
            else:
                dest = self.agents.floor3_destination(
                    role, choices[role], s.chars, s.memories[role], s.floor3.turn + 1
                )
                self._apply_movement(s, role, dest, s.events)

        result = self.f3.apply_turn(
            s.floor3,
            s.chars,
            s.memories,
            choices,
            pledges,
            s.global_turn,
            s.events,
            guess=puzzle_guess,
            solver_actor=s.player_role,
            player_actor=s.player_role,
        )
        s.global_turn += 1
        self._persist(s)
        return {**result, "projection": self.public_state(s)}

    # -- floor 4 -------------------------------------------------------------
    def play_floor4_turn(
        self,
        session_id: str,
        human_actions: list[dict] | None = None,
        human_destination=None,
    ) -> dict:
        s = self.get(session_id)
        if not s.floor3.finished:
            raise ValueError("floor 4 starts only after floor 3 resolution (D13 normal transition)")
        if s.floor4.finished:
            raise ValueError("floor 4 already finished")
        active = [r for r in ROLE_ORDER if s.chars[r].active]

        class _View:
            deposited = s.floor4.deposited
            required = s.floor4.required_cells
            stock = dict(s.floor4.stock)
            pledges_by = {c.obligor: c.amount for c in s.floor4.pledges if c.status == "PENDING"}

        actions: dict[str, list[dict]] = {}
        det_actions: dict[str, dict] = {}
        for role in active:
            if role == s.player_role:
                actions[role] = list(human_actions or [{"action": "wait"}])
            else:
                det_actions[role] = self.agents.floor4_action(
                    role, s.floor4.turn + 1, _View, s.chars, s.memories[role]
                )
        if self.llm is not None and det_actions:
            with ThreadPoolExecutor(max_workers=len(det_actions)) as ex:
                for role, final in zip(
                    det_actions,
                    ex.map(lambda r: self._llm_floor4_action(s, r, det_actions[r]), det_actions),
                ):
                    actions[role] = [final]
        else:
            s.fallback_proposals += len(det_actions)
            for role, det in det_actions.items():
                actions[role] = [det]

        if s.floor4.turn == 0:
            for role in active:
                s.chars[role].pos = spawn_tile(role, 4)
            s.events.append({"type": "FLOOR4_ENTRY", "audience": sorted(active)})

        for role in active:
            if role == s.player_role:
                self._apply_movement(s, role, human_destination, s.events)
            else:
                act = actions[role][0] if actions.get(role) else {"action": "wait"}
                dest = self.agents.floor4_destination(role, act, s.chars, s.memories[role])
                self._apply_movement(s, role, dest, s.events)

        result = self.f4.apply_turn(
            s.floor4, s.chars, s.memories, actions, s.public_facts, s.global_turn, s.events
        )
        s.global_turn += 1
        if s.floor4.finished:
            s.floor5_handoff = self._floor5_handoff(s)
            s.events.append({
                "type": "FLOOR5_HANDOFF_READY",
                "next_floor": 5,
                "audience": sorted(self._active(s)),
            })
        self._persist(s)
        return {**result, "projection": self.public_state(s)}

    # -- projections / handoff -----------------------------------------------
    @staticmethod
    def _active(s: Session) -> list[str]:
        return [r for r in ROLE_ORDER if s.chars[r].active]

    def public_state(self, s: Session) -> dict:
        """Client-safe projection: impressions only, no secrets, no raw trust metrics."""
        group = []
        for role in ROLE_ORDER:
            c = s.chars[role]
            group.append({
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
                    for t in ROLE_ORDER if t != role and not s.chars[t].eliminated
                },
            })
        # Player's own private note ONLY (never expose other competitors' notes!).
        player_note = s.private_notes.get(s.player_role, "")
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
            "player_private_note": player_note,
            "floor3": Floor3Handler.public_projection(
                s.floor3,
                self._active(s),
                player_role=s.player_role,
                eliminated_roles=[r for r in ROLE_ORDER if s.chars[r].eliminated],
            ),
            "floor4": {
                "turn": s.floor4.turn,
                "max_turns": self.f4.config.max_turns,
                "deposited": s.floor4.deposited,
                "required": s.floor4.required_cells,
                "reactor_slots": [s.floor4.reactor_slots[i] for i in range(3)],
                "stock": dict(s.floor4.stock),
                "prices": {k: v["price"] for k, v in MARKET.items()},
                "pending_pledges": [
                    {"obligor": c.obligor, "beneficiary": c.beneficiary, "amount": c.amount, "due_global_turn": c.due_global_turn}
                    for c in s.floor4.pledges if c.status == "PENDING"
                ],
                "finished": s.floor4.finished,
                "success": s.floor4.success if s.floor4.finished else None,
                "emergency_exit": s.floor4.emergency_exit,
                "deposited_by": dict(s.floor4.deposited_by),
                "protected_actors": list(s.floor4.protected_actors),
                "verified_document": (
                    {
                        "public_facts": list(s.public_facts),
                        "floor4_deposited": s.floor4.deposited,
                        "floor4_required": s.floor4.required_cells,
                    }
                    if s.chars[s.player_role].inventory.get("confidential_document", 0) > 0
                    or s.player_role in s.floor4.documents_inspected_by
                    else None
                ),
            },
            "group": group,
            "events": [
                e for e in s.events
                if s.player_role in e.get("audience", []) or not e.get("audience")
            ],
            "floor5_handoff": s.floor5_handoff,
        }

    def _floor5_handoff(self, s: Session) -> dict:
        characters = []
        for r in ROLE_ORDER:
            c = s.chars[r]
            dep = s.floor4.deposited_by.get(r, 0)
            rep = s.floor4.repair_kits_used_by.get(r, 0)
            docs_held = c.inventory.get("confidential_document", 0)
            doc_inspected = r in s.floor4.documents_inspected_by
            token_used = r in s.floor4.protected_actors
            token_held = c.inventory.get("protection_token", 0)
            contributed = dep >= 1 or rep >= 1

            # Individual clearance: reactor success does NOT auto-clear freeriders!
            if s.floor4.success:
                if contributed:
                    cleared, cleared_via = True, "reactor_contributor"
                elif docs_held >= 1 or doc_inspected:
                    cleared, cleared_via = True, "document_clearance"
                elif token_held >= 1:
                    cleared, cleared_via = True, "token_clearance"
                else:
                    cleared, cleared_via = False, "not_cleared_no_contribution"
            else:
                if token_used:
                    cleared, cleared_via = True, "protected_emergency_exit"
                elif docs_held >= 1 or doc_inspected:
                    cleared, cleared_via = True, "document_clearance"
                else:
                    cleared, cleared_via = False, "emergency_exit"

            characters.append({
                "id": r,
                "integrity": c.integrity,
                "credits": c.credits,
                "energy_cells": dict(c.energy_cells),
                "inventory": dict(c.inventory),
                "eliminated": c.eliminated,
                "deposited_cells": dep,
                "repair_kits_used": rep,
                "documents_held": docs_held,
                "document_inspected": doc_inspected,
                "protection_token_held": token_held,
                "protection_token_used": token_used,
                "cleared": cleared,
                "cleared_via": cleared_via,
                "clearance_evidence": {
                    "reactor_success": bool(s.floor4.success),
                    "contributed_to_reactor": contributed,
                    "deposited_cells": dep,
                    "repair_kits_used": rep,
                    "has_verified_document": bool(docs_held >= 1 or doc_inspected),
                    "has_protection_token": bool(token_held >= 1 or token_used),
                    "floor3_solved_by_actor": s.floor3.puzzle.solver_id == r,
                },
            })
        return {
            "next_floor": 5,
            "emergency_exit": s.floor4.emergency_exit,
            "deposited_cells": s.floor4.deposited,
            "required_cells": s.floor4.required_cells,
            "floor3_solver": s.floor3.puzzle.solver_id,
            "characters": characters,
            "public_events": s.public_facts + [e["type"] for e in s.events],
        }

    def _persist(self, s: Session) -> None:
        self.repo.save(s.session_id, _serialize_session(s))


# ---------------------------------------------------------------------------
# Session (de)serialisation for restart restoration (payload_version 2).
# ---------------------------------------------------------------------------


def _commitment_dict(c: Commitment) -> dict:
    return {
        "commitment_id": c.commitment_id,
        "kind": c.kind,
        "obligor": c.obligor,
        "beneficiary": c.beneficiary,
        "due_global_turn": c.due_global_turn,
        "subject_id": c.subject_id,
        "amount": c.amount,
        "status": c.status,
    }


def _commitment(data: dict) -> Commitment:
    return Commitment(**data)


def _serialize_session(s: Session) -> dict:
    return {
        "payload_version": 2,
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
            r: {
                "integrity": c.integrity,
                "credits": c.credits,
                "energy_cells": c.energy_cells,
                "inventory": dict(c.inventory),
                "pos": list(c.pos),
                "eliminated": c.eliminated,
                "relations": {
                    t: {
                        "trust": rel.trust,
                        "affinity": rel.affinity,
                        "suspicion": rel.suspicion,
                        "hostility": rel.hostility,
                    }
                    for t, rel in c.relations.items()
                },
            }
            for r, c in s.chars.items()
        },
        "memories": {
            r: {
                "fulfilled_by": dict(m.fulfilled_by),
                "betrayed_by": dict(m.betrayed_by),
                "betrayals_suffered": m.betrayals_suffered,
                "conversations": [dict(c) for c in m.conversations],
                "pending_offers": dict(m.pending_offers),
                "answered_offers": dict(m.answered_offers),
            }
            for r, m in s.memories.items()
        },
        "floor3": {
            "turn": s.floor3.turn,
            "points": dict(s.floor3.points),
            "votes_by_turn": {str(k): dict(v) for k, v in s.floor3.votes_by_turn.items()},
            "pledges": [_commitment_dict(c) for c in s.floor3.pledges],
            "finished": s.floor3.finished,
            "success": s.floor3.success,
            "eliminated_id": s.floor3.eliminated_id,
            "rewarded_turn": s.floor3.rewarded_turn,
            "puzzle": {
                "solution": list(s.floor3.puzzle.solution),
                "submission": (
                    list(s.floor3.puzzle.submission)
                    if s.floor3.puzzle.submission is not None else None
                ),
                "wrong_attempts": s.floor3.puzzle.wrong_attempts,
                "door_opened": s.floor3.puzzle.door_opened,
                "solver_id": s.floor3.puzzle.solver_id,
                "clues_received": dict(s.floor3.puzzle.clues_received),
                "deceptive_givers": sorted(s.floor3.puzzle.deceptive_givers),
                "known_positions": sorted(s.floor3.puzzle.known_positions),
                "shared_clue_with": sorted(s.floor3.puzzle.shared_clue_with),
                "clue_conversation_topics": sorted(s.floor3.puzzle.clue_conversation_topics),
                "attempts_history": list(s.floor3.puzzle.attempts_history),
                "integrity_penalty_applied": s.floor3.puzzle.integrity_penalty_applied,
            },
        },
        "floor4": {
            "turn": s.floor4.turn,
            "deposited": s.floor4.deposited,
            "stock": dict(s.floor4.stock),
            "inventory": {k: dict(v) for k, v in s.floor4.inventory.items()},
            "pledges": [_commitment_dict(c) for c in s.floor4.pledges],
            "reactor_slots": {str(k): bool(v) for k, v in s.floor4.reactor_slots.items()},
            "deposited_by": dict(s.floor4.deposited_by),
            "repair_kits_used_by": dict(s.floor4.repair_kits_used_by),
            "documents_inspected_by": {k: list(v) for k, v in s.floor4.documents_inspected_by.items()},
            "protected_actors": list(s.floor4.protected_actors),
            "required_cells": s.floor4.required_cells,
            "finished": s.floor4.finished,
            "success": s.floor4.success,
            "emergency_exit": s.floor4.emergency_exit,
        },
    }


def _deserialize_session(session_id: str, p: dict) -> Session:
    chars: dict[str, CharacterState] = {}
    for role in ROLE_ORDER:
        raw = p["characters"].get(role, {})
        ec = raw.get("energy_cells", 0)
        c = CharacterState(
            id=role,
            integrity=raw.get("integrity", 100),
            credits=raw.get("credits", 5),
            energy_cells=(
                {r: int(ec.get(r, 0)) for r in ROLE_ORDER}
                if isinstance(ec, dict) else {r: 0 for r in ROLE_ORDER}
            ),
            inventory=dict(raw.get("inventory", {})),
            pos=tuple(raw.get("pos", spawn_tile(role, 3))),
            eliminated=bool(raw.get("eliminated", False)),
        )
        for target, rel in raw.get("relations", {}).items():
            c.relations[target] = Relations(**{
                k: int(rel.get(k, d))
                for k, d in (("trust", 50), ("affinity", 50), ("suspicion", 0), ("hostility", 0))
            })
        chars[role] = c

    def _mem(role: str) -> AgentMemory:
        raw = p.get("memories", {}).get(role, {})
        convs = raw.get("conversations") if isinstance(raw.get("conversations"), list) else []
        return AgentMemory(
            fulfilled_by=dict(raw.get("fulfilled_by", {})),
            betrayed_by=dict(raw.get("betrayed_by", {})),
            betrayals_suffered=int(raw.get("betrayals_suffered", 0)),
            conversations=[dict(c) for c in convs if isinstance(c, dict)][-20:],
            pending_offers=dict(raw.get("pending_offers", {})),
            answered_offers=dict(raw.get("answered_offers", {})),
        )

    memories = {r: _mem(r) for r in ROLE_ORDER}
    pz = p["floor3"]["puzzle"]
    f3 = Floor3State(
        turn=p["floor3"]["turn"],
        points=dict(p["floor3"]["points"]),
        votes_by_turn={int(k): dict(v) for k, v in p["floor3"]["votes_by_turn"].items()},
        pledges=[_commitment(c) for c in p["floor3"]["pledges"]],
        finished=p["floor3"]["finished"],
        success=p["floor3"]["success"],
        eliminated_id=p["floor3"]["eliminated_id"],
        rewarded_turn=p["floor3"]["rewarded_turn"],
        puzzle=PuzzleState(
            solution=tuple(pz["solution"]),
            submission=tuple(pz["submission"]) if pz.get("submission") is not None else None,
            wrong_attempts=int(pz.get("wrong_attempts", 0)),
            door_opened=bool(pz.get("door_opened", False)),
            solver_id=pz.get("solver_id"),
            clues_received=dict(pz.get("clues_received", {})),
            deceptive_givers=set(pz.get("deceptive_givers", [])),
            known_positions=set(int(x) for x in pz.get("known_positions", [])),
            shared_clue_with=set(pz.get("shared_clue_with", [])),
            clue_conversation_topics=set(pz.get("clue_conversation_topics", [])),
            attempts_history=list(pz.get("attempts_history", [])),
            integrity_penalty_applied=bool(pz.get("integrity_penalty_applied", False)),
        ),
    )
    f4p = p["floor4"]
    f4 = Floor4State(
        turn=f4p["turn"],
        deposited=f4p["deposited"],
        stock=dict(f4p["stock"]),
        inventory={k: dict(v) for k, v in f4p.get("inventory", {}).items()},
        pledges=[_commitment(c) for c in f4p["pledges"]],
        reactor_slots={
            i: bool(f4p.get("reactor_slots", {}).get(str(i), i < f4p["deposited"]))
            for i in range(3)
        },
        deposited_by=dict(f4p.get("deposited_by", {})),
        repair_kits_used_by=dict(f4p.get("repair_kits_used_by", {})),
        documents_inspected_by={k: list(v) for k, v in f4p.get("documents_inspected_by", {}).items()},
        protected_actors=list(f4p.get("protected_actors", [])),
        required_cells=int(f4p.get("required_cells", 3)),
        finished=f4p["finished"],
        success=f4p["success"],
        emergency_exit=f4p["emergency_exit"],
    )
    return Session(
        session_id=session_id,
        player_role=p["player_role"],
        chars=chars,
        memories=memories,
        floor3=f3,
        floor4=f4,
        global_turn=int(p["global_turn"]),
        events=list(p.get("events", [])),
        public_facts=list(p.get("public_facts", [])),
        floor_history=dict(p.get("floor_history", {})),
        floor5_handoff=p.get("floor5_handoff"),
        private_notes=dict(p.get("private_notes", {})),
        llm_proposals=int(p.get("llm_proposals", 0)),
        fallback_proposals=int(p.get("fallback_proposals", 0)),
    )
