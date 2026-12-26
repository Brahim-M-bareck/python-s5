"""Une partie complète : l'étage en cours et le passage au suivant.

Tous les moteurs d'étage offrent les mêmes méthodes (`start`, `play`, `finished`). La
campagne n'a donc besoin de connaître aucune de leurs règles.
"""

from typing import Any

from ..common.events import Event
from ..common.options import IllegalAction
from ..floor_01.engine import FloorOneGame
from ..floor_01.projection import player_view as view_floor_one
from ..floor_02.engine import FloorTwoGame
from ..floor_02.projection import player_view as view_floor_two
from ..floor_02.state import CarryOver

NEXT_FLOOR = "next_floor"


class Campaign:
    """Enchaîne les étages pour un même joueur et une même graine."""

    def __init__(self, player: str, seed: int) -> None:
        self._player = player
        self._seed = seed
        self._floor: FloorOneGame | FloorTwoGame = FloorOneGame(player, seed)

    @property
    def version(self) -> int:
        """Numéro du dernier tour joué. Il continue d'augmenter d'un étage à l'autre."""
        return self._floor.state.version

    @property
    def can_continue(self) -> bool:
        """Vrai si l'étage 1 est terminé et que le joueur a survécu."""
        floor = self._floor
        return (
            isinstance(floor, FloorOneGame)
            and floor.finished
            and floor.state.eliminated != self._player
        )

    def start(self) -> list[Event]:
        """Scène d'ouverture de l'étage en cours."""
        return self._floor.start()

    def play(self, action: str) -> list[Event]:
        """Joue une action, ou monte à l'étage suivant."""
        if action == NEXT_FLOOR:
            return self._climb()
        return self._floor.play(action)

    def _climb(self) -> list[Event]:
        """Transmet points, confiance, mensonges et abandons à l'étage 2."""
        floor = self._floor
        if not self.can_continue or not isinstance(floor, FloorOneGame):
            raise IllegalAction("L'étage suivant n'est pas accessible")
        carry = CarryOver.from_floor_one(floor.state)
        self._floor = FloorTwoGame(self._player, self._seed, carry)
        self._floor.state.version = floor.state.version + 1
        return self._floor.start()

    def view(self) -> dict[str, Any]:
        """Ce que le joueur a le droit de voir."""
        if isinstance(self._floor, FloorOneGame):
            view = {"floor": 1, **view_floor_one(self._floor)}
        else:
            view = view_floor_two(self._floor)
        return {**view, "can_continue": self.can_continue}
