"""Moteur de l'étage 6 : propose les actions, vérifie, joue le tour.

    game = FloorSixGame("emma", seed=42, carry=..., base_version=31)
    game.start()
    while not game.finished:
        events = game.play(game.options()[0].id)

Les agents choisissent AVANT que l'action du joueur soit appliquée (résolution simultanée).
Chaque événement naît avec son audience (D17) ; `play` ne rend que ceux que le joueur a vus.
"""

from typing import Any

from ..common.floor import Action
from ..common.options import IllegalAction, Option
from . import actions, agents, narrative, rules
from .config import DEFAULT_CONFIG, FloorConfig
from .state import CHARACTERS, Event, FloorSixState, Heard, Phase, new_state

# Endroit de la pièce où se joue chaque sorte d'action ; « wait » se fait sur place.
PLACES = {
    actions.CLAIM: "locker",
    actions.GIVE: "person",
    actions.TOKEN: "person",
    actions.FUND: "terminal",
}


class FloorSixGame:
    """Une partie de l'étage 6, de l'arrivée au vestiaire jusqu'au sas."""

    number = 6

    def __init__(
        self,
        player: str,
        seed: int,
        carry: dict[str, Any],
        base_version: int = 0,
        config: FloorConfig = DEFAULT_CONFIG,
    ) -> None:
        self.state: FloorSixState = new_state(player, seed, carry, config)
        self.state.version = base_version

    @property
    def finished(self) -> bool:
        return self.state.phase is Phase.FINISHED

    @property
    def version(self) -> int:
        return self.state.version

    @property
    def player_eliminated(self) -> bool:
        return self.state.members[self.state.player].eliminated

    def start(self) -> list[Event]:
        """Scène d'ouverture. Ne modifie rien."""
        return narrative.opening(self.state)

    def options(self) -> list[Option]:
        state = self.state
        return [self._describe(a) for a in rules.legal_actions(state, state.player)]

    def play(self, action: Action) -> list[Event]:
        """Joue le tour entier ou lève `IllegalAction` sans rien modifier."""
        state = self.state
        if not isinstance(action, str) or action not in rules.legal_actions(state, state.player):
            raise IllegalAction(f"Action impossible maintenant : {action}")
        choices = {}
        for who in state.survivors:
            choice = action if who == state.player else agents.choose(state, who)
            # GDD, résolution : un choix d'agent invalide est remplacé par une attente.
            choices[who] = choice if choice in rules.legal_actions(state, who) else actions.WAIT
        state.version += 1
        heard = rules.resolve_turn(state, choices)
        heard += rules.end_of_turn(state)
        if self.finished:
            heard.append(Heard(Event("floor_finished", data={"success": bool(state.success)})))
        return [h.event for h in heard if h.audience is None or state.player in h.audience]

    def _describe(self, action: str) -> Option:
        label, hint = narrative.option_text(self.state, action)
        parsed = actions.parse(action)
        if parsed is None:
            return Option(action, label, hint, "none")
        kind, value = parsed
        target = value if kind in (actions.CLAIM, actions.GIVE, actions.TOKEN) else None
        place = PLACES[kind]
        if place == "person":
            place = f"person:{value}"
        return Option(action, label, hint, place, target)


__all__ = ["CHARACTERS", "FloorSixGame"]
