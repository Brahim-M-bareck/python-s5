"""Moteur pur de La Vérité ; filtrage des audiences avant sérialisation."""

from typing import Any

from ..common.floor import Action
from ..common.options import IllegalAction, Option
from . import actions, agents, narrative, rules
from .config import DEFAULT_CONFIG, FloorConfig
from .content import BY_OWNER
from .state import Event, Heard, Phase, new_state


class FloorEightGame:
    number = 8

    def __init__(
        self, player: str, seed: int, carry: dict[str, Any], base_version: int = 0,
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
            label, hint = narrative.option_text(action)
            place = "none"
            if action != actions.WAIT:
                kind, key = action.split(":")
                if kind == actions.ACTIVATE:
                    place = key
                elif kind in (actions.READ, actions.PUBLISH):
                    place = BY_OWNER[key].station_id
            options.append(Option(action, label, hint, place))
        return options

    def play(self, action: Action) -> list[Event]:
        state = self.state
        if not isinstance(action, str) or action not in rules.legal_actions(state, state.player):
            raise IllegalAction("Action impossible maintenant")
        choices = {who: action if who == state.player else agents.choose(state, who)
                   for who in state.survivors}
        heard = rules.resolve_turn(state, choices)
        state.version += 1
        heard += rules.end_of_turn(state)
        if self.finished:
            heard.append(Heard(Event("floor_finished", data={"success": state.success})))
        return [h.event for h in heard if h.audience is None or state.player in h.audience]
