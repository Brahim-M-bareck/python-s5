"""Floors 3 and 4 as campaign floors (`FloorGame`), on top of the social session service.

Both floors share one `Session` (one id, one token, one save stream): `Floor3Game` plays until the
floor-3 door resolves, then the campaign moves on by itself to `Floor4Game` (no `next_floor`
action, D13 normal transition). Agents are strictly deterministic here (`llm_adapter=None`) so
`seed + actions` replays the same state after a reload (FLOOR-CONTRACT §6).

The floor-2 carry-over still maps symmetric trust (−3…+3) onto D11 directional metrics with the
owner-approved temporary table below; task R-05 removes this bridge.
"""

from __future__ import annotations

from typing import Any

from ..common.characters import CHARACTERS
from ..common.options import IllegalAction
from ..common.social.models import ROLE_ORDER
from ..floor_02.state import FloorTwoState
from .repositories import InMemoryRepository
from .social_service import CampaignService, Session

# Temporary mapping: floor 2 symmetric trust [-3, 3] -> floors 3-4 directional metrics.
# Both directions receive the same values; hostility only for HOSTILE impressions.
TRUST_TO_RELATIONS: dict[int, tuple[int, int]] = {
    -3: (10, 60),  # HOSTILE
    -2: (20, 60),  # HOSTILE (just enough: HOSTILE_HOSTILITY = 60)
    -1: (35, 0),  # WARY (WARY_MAX_TRUST = 35)
    0: (50, 0),  # NEUTRAL
    1: (65, 0),  # ALLIED (ALLY_TRUST = 65)
    2: (80, 0),  # ALLIED
    3: (90, 0),  # ALLIED
}

_ALLOWED_CHOICES = frozenset({"cooperate", "keep_reward", "abstain"})
_FLOOR3_KEYS = frozenset({"kind", "choice", "pledges", "destination", "puzzle_guess"})
_FLOOR4_KEYS = frozenset({"kind", "actions", "destination"})
_TALK_KEYS = frozenset({"kind", "target", "answer", "topic"})


def previous_floor_result_from_floor_two(state: FloorTwoState) -> dict[str, Any]:
    """Translate final floor-2 state into the floors 3-4 neighbour contract.

    Temporary approved values: integrity = 100, credits = floor-2 points,
    trust = TRUST_TO_RELATIONS[trust_between], affinity = 50, suspicion = 0;
    memories, private_notes, public_events and floor_history start empty.
    """
    survivors = [r for r in CHARACTERS if r in state.survivors and r != state.eliminated]
    chars = []
    for role in ROLE_ORDER:
        eliminated = role not in survivors
        relations = {}
        for target in ROLE_ORDER:
            if target == role:
                continue
            # Floor 2 stores trust only between surviving pairs (CarryOver contract).
            value = (
                state.trust_between(role, target)
                if role in survivors and target in survivors
                else 0
            )
            trust, hostility = TRUST_TO_RELATIONS.get(max(-3, min(3, value)), (50, 0))
            relations[target] = {
                "trust": trust,
                "affinity": 50,
                "suspicion": 0,
                "hostility": hostility,
            }
        chars.append(
            {
                "id": role,
                "integrity": 100,
                "credits": max(0, int(state.points.get(role, 0))),
                "energy_cells": {r: 0 for r in ROLE_ORDER},
                "inventory": {},
                "eliminated": eliminated,
                "relations": relations,
            }
        )
    return {
        "characters": chars,
        "memories": {},
        "public_events": [],
        "floor_history": {},
        "private_notes": {},
    }


class SocialTable:
    """The service, the session id and the action counter shared by floors 3 and 4."""

    def __init__(self, player: str, previous: dict[str, Any], game_id: str, base_version: int):
        self.player = player
        self.game_id = game_id
        self.base_version = base_version
        self.actions = 0  # each accepted intent adds exactly one to the version
        self.service = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        self.service.create_session(player, previous, session_id=game_id)

    @property
    def session(self) -> Session:
        return self.service.get(self.game_id)

    def visible(self, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        player = self.player
        return [e for e in events if player in e.get("audience", []) or not e.get("audience")]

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
        self, player: str, previous: dict[str, Any], game_id: str, base_version: int
    ) -> None:
        super().__init__(SocialTable(player, previous, game_id, base_version))

    @property
    def finished(self) -> bool:
        return self.state.floor3.finished

    @property
    def player_eliminated(self) -> bool:
        return self.state.chars[self.table.player].eliminated

    def _turn(self, plan: dict[str, Any]) -> list[dict[str, Any]]:
        _check_keys(plan, _FLOOR3_KEYS)
        choice = plan.get("choice")
        if choice not in _ALLOWED_CHOICES:
            raise IllegalAction("choix invalide")
        destination = plan.get("destination")
        _check_destination(destination)
        guess = plan.get("puzzle_guess")
        if guess is not None and (not isinstance(guess, list) or len(guess) != 4):
            raise IllegalAction("proposition de casse invalide")
        return self._run(lambda: self.table.service.play_floor3_turn(
            self.table.game_id,
            choice,
            human_pledges=plan.get("pledges"),
            human_destination=destination,
            puzzle_guess=guess,
        ))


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
        if not isinstance(actions, list):
            raise IllegalAction("actions invalides")
        destination = plan.get("destination")
        _check_destination(destination)
        return self._run(lambda: self.table.service.play_floor4_turn(
            self.table.game_id, human_actions=actions, human_destination=destination
        ))
