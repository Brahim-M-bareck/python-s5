"""Floors 3 and 4 as campaign floors (`FloorGame`), on top of the social session service.

Both floors share one `Session` (one id, one token, one save stream): `Floor3Game` plays until the
floor-3 door resolves, then the campaign moves on by itself to `Floor4Game` (no `next_floor`
action, D13 normal transition). Agents are deterministic unless the server configured an LLM;
its proposals are recorded per action (`session/decision_log.py`), so `seed + actions +
decisions` replays the same state after a reload without calling the model (FLOOR-CONTRACT §6).

What floor 2 hands over (D11 relations, credits, survivors) is built by floor 2 itself:
`floor_02/handoff.py` (R-05).
"""

from __future__ import annotations

from typing import Any

from ..common.options import IllegalAction
from .decision_log import DecisionLog
from .repositories import InMemoryRepository
from .social_service import CampaignService, Session

_ALLOWED_CHOICES = frozenset({"cooperate", "keep_reward", "abstain"})
_FLOOR3_KEYS = frozenset({"kind", "choice", "pledges", "destination", "puzzle_guess"})
_FLOOR4_KEYS = frozenset({"kind", "actions", "destination"})
_TALK_KEYS = frozenset({"kind", "target", "answer", "topic"})
_FLOOR4_ACTIONS = frozenset(
    {"buy", "deposit_energy", "use_repair_kit", "inspect_document", "pledge_deposit", "wait"}
)
_MAX_FLOOR4_ACTIONS = 8


class SocialTable:
    """The service, the session id and the action counter shared by floors 3 and 4."""

    def __init__(
        self,
        player: str,
        previous: dict[str, Any],
        game_id: str,
        base_version: int,
        llm: Any = None,
        decisions: DecisionLog | None = None,
    ):
        self.player = player
        self.game_id = game_id
        self.base_version = base_version
        self.actions = 0  # each accepted intent adds exactly one to the version
        # Agents ask the LLM only when the server configured one; every proposal is recorded
        # in `decisions` so a reload replays it without calling the model (R-08b).
        self.service = CampaignService(
            llm_adapter=llm, repository=InMemoryRepository(), decisions=decisions
        )
        self.service.create_session(player, previous, session_id=game_id)

    @property
    def session(self) -> Session:
        return self.service.get(self.game_id)

    def visible(self, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        player = self.player
        return [e for e in events if e.get("audience") is None or player in e["audience"]]

    def talk(self, plan: dict[str, Any]) -> list[dict[str, Any]]:
        _check_keys(plan, _TALK_KEYS)
        target = plan.get("target")
        if not isinstance(target, str) or target == self.player:
            raise IllegalAction("interlocuteur invalide")
        try:
            reply = self.service.talk(
                self.game_id, target, answer=plan.get("answer"), topic=plan.get("topic")
            )
        except ValueError as error:
            raise IllegalAction(str(error)) from error
        self.actions += 1
        return [{"type": "TALK_REPLY", "reply": reply, "audience": [self.player]}]


def _check_keys(plan: dict[str, Any], allowed: frozenset[str]) -> None:
    extra = set(plan) - allowed
    if extra:
        raise IllegalAction(f"champ inattendu : {', '.join(sorted(extra))}")


def _check_destination(destination: Any) -> None:
    if destination is not None and (
        not isinstance(destination, list | tuple)
        or len(destination) != 2
        or not all(isinstance(v, int) for v in destination)
    ):
        raise IllegalAction("destination invalide")


class _SocialFloor:
    """What floors 3 and 4 share as campaign floors."""

    number: int

    def __init__(self, table: SocialTable) -> None:
        self.table = table

    @property
    def state(self) -> Session:
        return self.table.session

    @property
    def version(self) -> int:
        return self.table.base_version + self.table.actions

    def start(self) -> list[dict[str, Any]]:
        """The social floors have no server-side opening scene."""
        return []

    def view(self) -> dict[str, Any]:
        return {
            **self.table.service.public_state(self.state),
            "floor": self.number,
            "version": self.version,
            "can_continue": False,
        }

    def play(self, plan: dict[str, Any] | str) -> list[dict[str, Any]]:
        if not isinstance(plan, dict):
            raise IllegalAction("Cet étage attend une intention structurée")
        kind = plan.get("kind")
        if kind == "talk":
            return self.table.talk(plan)
        if kind == self.turn_kind:
            return self._turn(plan)
        raise IllegalAction(f"intention inconnue à l'étage {self.number} : {kind!r}")

    turn_kind: str

    def _turn(self, plan: dict[str, Any]) -> list[dict[str, Any]]:
        raise NotImplementedError

    def _run(self, call) -> list[dict[str, Any]]:
        try:
            result = call()
        except ValueError as error:
            raise IllegalAction(str(error)) from error
        self.table.actions += 1
        return self.table.visible(result["projection"]["events"])


class Floor3Game(_SocialFloor):
    """Floor 3 — Le Dilemme."""

    number = 3
    turn_kind = "floor3_turn"

    def __init__(
        self,
        player: str,
        previous: dict[str, Any],
        game_id: str,
        base_version: int,
        llm: Any = None,
        decisions: DecisionLog | None = None,
    ) -> None:
        super().__init__(SocialTable(player, previous, game_id, base_version, llm, decisions))

    @property
    def finished(self) -> bool:
        return self.state.floor3.finished

    @property
    def player_eliminated(self) -> bool:
        return self.state.chars[self.table.player].eliminated

    def _turn(self, plan: dict[str, Any]) -> list[dict[str, Any]]:
        _check_keys(plan, _FLOOR3_KEYS)
        choice = plan.get("choice")
        if not isinstance(choice, str) or choice not in _ALLOWED_CHOICES:
            raise IllegalAction("choix invalide")
        destination = plan.get("destination")
        _check_destination(destination)
        guess = plan.get("puzzle_guess")
        if guess is not None and (not isinstance(guess, list) or len(guess) != 4):
            raise IllegalAction("proposition de casse invalide")
        return self._run(
            lambda: self.table.service.play_floor3_turn(
                self.table.game_id,
                choice,
                human_pledges=plan.get("pledges"),
                human_destination=destination,
                puzzle_guess=guess,
            )
        )


class Floor4Game(_SocialFloor):
    """Floor 4 — Le Marché. Entered automatically once floor 3 resolves."""

    number = 4
    turn_kind = "floor4_turn"

    def __init__(self, table: SocialTable) -> None:
        super().__init__(table)

    @classmethod
    def after(cls, floor3: Floor3Game) -> Floor4Game:
        return cls(floor3.table)

    @property
    def finished(self) -> bool:
        return self.state.floor4.finished

    def _turn(self, plan: dict[str, Any]) -> list[dict[str, Any]]:
        _check_keys(plan, _FLOOR4_KEYS)
        actions = plan.get("actions", [])
        if not isinstance(actions, list) or len(actions) > _MAX_FLOOR4_ACTIONS:
            raise IllegalAction("actions invalides")
        for act in actions:
            if (
                not isinstance(act, dict)
                or not isinstance(act.get("action"), str)
                or act.get("action") not in _FLOOR4_ACTIONS
            ):
                raise IllegalAction("action invalide")
        destination = plan.get("destination")
        _check_destination(destination)
        return self._run(
            lambda: self.table.service.play_floor4_turn(
                self.table.game_id, human_actions=actions, human_destination=destination
            )
        )
