"""Pont serveur entre l'étage 2 et la tranche d'étages 3-4.

TEMPORAIRE (intégration `integration/floors-3-4`) : correspondances approuvées
pour relier la même partie, le même `game_id` et la même sauvegarde. Aucune règle
normative de `docs/DECISIONS_APPROVED.md` n'est modifiée ; les divergences sont
documentées dans `docs/floors-3-4/LOCAL-RULES.md` et dans le rapport de livraison.

Le moteur tranche toujours : le navigateur n'envoie que des intentions (`plan`),
et ne construit jamais l'état transféré.
"""

from __future__ import annotations

from typing import Any

from ..common.characters import CHARACTERS
from ..common.options import IllegalAction
from ..floor_02.state import FloorTwoState
from ..models import ROLE_ORDER
from ..service import CampaignService, InMemoryRepository

NEXT_FLOOR = "next_floor"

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


class Floors34Campaign:
    """Floors 3 and 4 inside a dev session: one id, one token, one save stream.

    Agents are strictly deterministic (`llm_adapter=None`) so `seed + actions`
    replays the exact same state after a reload or a server restart.
    """

    def __init__(
        self,
        player: str,
        previous_floor_result: dict[str, Any],
        game_id: str,
        base_version: int,
    ) -> None:
        self._game_id = game_id
        self._player = player
        self._base_version = base_version
        self._actions = 0  # chaque intention acceptée incrémente la version d'un
        self._service = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        self._service.create_session(player, previous_floor_result, session_id=game_id)

    @property
    def state(self):
        return self._service.get(self._game_id)

    @property
    def version(self) -> int:
        return self._base_version + self._actions

    @property
    def number(self) -> int:
        return 4 if self.state.floor3.finished else 3


    @property
    def finished(self) -> bool:
        return self.state.floor4.finished

    def start(self) -> list[dict[str, Any]]:
        """Les étages 3-4 n'ont pas de scène d'ouverture côté serveur."""
        return []

    @staticmethod
    def _keys(plan: dict[str, Any], allowed: frozenset[str]) -> None:
        extra = set(plan) - allowed
        if extra:
            raise IllegalAction(f"champ inattendu : {', '.join(sorted(extra))}")

    def play(self, plan: dict | str) -> list[dict[str, Any]]:
        """Execute one structured intent and return audience-filtered Arabic events."""
        if plan == NEXT_FLOOR or not isinstance(plan, dict):
            raise IllegalAction("Cet étage ne se quitte pas par « next_floor »")
        kind = plan.get("kind")
        player = self._player

        def visible(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
            return [e for e in events if player in e.get("audience", []) or not e.get("audience")]

        if kind == "floor3_turn":
            self._keys(plan, _FLOOR3_KEYS)
            choice = plan.get("choice")
            if choice not in _ALLOWED_CHOICES:
                raise IllegalAction("choix invalide")
            dest = plan.get("destination")
            if dest is not None and (
                not isinstance(dest, (list, tuple))
                or len(dest) != 2
                or not all(isinstance(v, int) for v in dest)
            ):
                raise IllegalAction("destination invalide")
            guess = plan.get("puzzle_guess")
            if guess is not None and (not isinstance(guess, list) or len(guess) != 4):
                raise IllegalAction("proposition de casse invalide")
            try:
                result = self._service.play_floor3_turn(
                    self._game_id,
                    choice,
                    human_pledges=plan.get("pledges"),
                    human_destination=dest,
                    puzzle_guess=guess,
                )
            except ValueError as error:
                raise IllegalAction(str(error)) from error
            self._actions += 1
            return visible(result["projection"]["events"])

        if kind == "floor4_turn":
            self._keys(plan, _FLOOR4_KEYS)
            actions = plan.get("actions", [])
            if not isinstance(actions, list):
                raise IllegalAction("actions invalides")
            dest = plan.get("destination")
            if dest is not None and (
                not isinstance(dest, (list, tuple))
                or len(dest) != 2
                or not all(isinstance(v, int) for v in dest)
            ):
                raise IllegalAction("destination invalide")
            try:
                result = self._service.play_floor4_turn(
                    self._game_id, human_actions=actions, human_destination=dest
                )
            except ValueError as error:
                raise IllegalAction(str(error)) from error
            self._actions += 1
            return visible(result["projection"]["events"])

        if kind == "talk":
            self._keys(plan, _TALK_KEYS)
            target = plan.get("target")
            if not isinstance(target, str) or target == player:
                raise IllegalAction("interlocuteur invalide")
            try:
                reply = self._service.talk(
                    self._game_id, target, answer=plan.get("answer"), topic=plan.get("topic")
                )
            except ValueError as error:
                raise IllegalAction(str(error)) from error
            self._actions += 1
            return [{"type": "TALK_REPLY", "reply": reply, "audience": [player]}]

        raise IllegalAction(f"intention inconnue : {kind!r}")

    def view(self) -> dict[str, Any]:
        return {
            **self._service.public_state(self.state),
            "floor": self.number,
            "version": self.version,
            "can_continue": False,
        }
