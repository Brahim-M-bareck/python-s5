"""Moteur pur : validation atomique, décisions simultanées, événements filtrés."""

from typing import Any

from ..common.floor import Action
from ..common.options import IllegalAction, Option
from . import actions, agents, narrative, rules
from .config import DEFAULT_CONFIG, FloorConfig
from .state import Event, Heard, Phase, new_state


class FloorSevenGame:
    number = 7

    def __init__(
        self,
        player: str,
        seed: int,
        carry: dict[str, Any],
        base_version: int = 0,
        config: FloorConfig = DEFAULT_CONFIG,
    ) -> None:
        self.state = new_state(player, seed, carry, config)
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
        return narrative.opening(self.state)

    def options(self) -> list[Option]:
        options = []
        for action in rules.legal_actions(self.state, self.state.player):
            label, hint = narrative.option_text(self.state, action)
            # Le scrutin ne provoque aucun déplacement vers la personne accusée.
            place = "terminal" if action.startswith(actions.PRESENT + ":") else "none"
            options.append(Option(action, label, hint, place))
        return options

    def play(self, action: Action) -> list[Event]:
        state = self.state
        if not isinstance(action, str) or action not in rules.legal_actions(state, state.player):
            # Même refus pour une preuve inconnue et inexistante : pas d'oracle d'existence.
            raise IllegalAction("Action impossible maintenant")
        fallback = actions.ABSTAIN if state.ballot else actions.WAIT
        choices = {}
        for who in state.survivors:
            choice = action if who == state.player else agents.choose(state, who)
            choices[who] = choice if choice in rules.legal_actions(state, who) else fallback
        state.version += 1
        heard = rules.resolve_turn(state, choices)
        heard += rules.end_of_turn(state)
        if self.finished:
            heard.append(Heard(Event("floor_finished", data={"success": True})))
        return [h.event for h in heard if h.audience is None or state.player in h.audience]
