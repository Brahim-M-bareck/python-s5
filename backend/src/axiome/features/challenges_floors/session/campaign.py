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
from .floors34_adapter import Floors34Campaign, previous_floor_result_from_floor_two

NEXT_FLOOR = "next_floor"


class Campaign:
    """Enchaîne les étages pour un même joueur et une même graine."""

    def __init__(self, player: str, seed: int, game_id: str | None = None) -> None:
        self._player = player
        self._seed = seed
        self._game_id = game_id
        self._floor: FloorOneGame | FloorTwoGame | Floors34Campaign = FloorOneGame(player, seed)

    @property
    def floor_number(self) -> int:
        if isinstance(self._floor, Floors34Campaign):
            return self._floor.floor_number
        return 1 if isinstance(self._floor, FloorOneGame) else 2

    @property
    def version(self) -> int:
        """Numéro du dernier tour joué. Il continue d'augmenter d'un étage à l'autre."""
        if isinstance(self._floor, Floors34Campaign):
            return self._floor.version
        return self._floor.state.version

    @property
    def can_continue(self) -> bool:
        """Vrai si l'étage en cours est terminé et que le joueur a survécu."""
        floor = self._floor
        if isinstance(floor, FloorOneGame):
            return floor.finished and floor.state.eliminated != self._player
        if isinstance(floor, FloorTwoGame):
            return floor.finished and floor.state.eliminated != self._player
        return False  # les étages 3 et 4 s'enchaînent dans la même session

    def start(self) -> list[Event]:
        """Scène d'ouverture de l'étage en cours."""
        if isinstance(self._floor, Floors34Campaign):
            return []
        return self._floor.start()

    def play(self, action: str | dict[str, Any]) -> list[Event] | list[dict[str, Any]]:
        """Joue une action, une intention structurée, ou monte à l'étage suivant."""
        if action == NEXT_FLOOR:
            return self._climb()
        if isinstance(action, dict) and not isinstance(self._floor, Floors34Campaign):
            raise IllegalAction("Les intentions structurées commencent à l'étage 3")
        return self._floor.play(action)

    def _climb(self) -> list[Event] | list[dict[str, Any]]:
        """Transmet l'état de fin d'étage au suivant (adaptateur serveur)."""
        floor = self._floor
        if not self.can_continue:
            raise IllegalAction("L'étage suivant n'est pas accessible")
        if isinstance(floor, FloorOneGame):
            carry = CarryOver.from_floor_one(floor.state)
            self._floor = FloorTwoGame(self._player, self._seed, carry)
            self._floor.state.version = floor.state.version + 1
            return self._floor.start()
        if isinstance(floor, FloorTwoGame):
            previous = previous_floor_result_from_floor_two(floor.state)
            from uuid import uuid4
            game_id = self._game_id or uuid4().hex
            self._game_id = game_id
            self._floor = Floors34Campaign(
                self._player, previous, game_id=game_id, base_version=floor.state.version + 1
            )
            return []
        raise IllegalAction("L'étage suivant n'est pas accessible")

    def view(self) -> dict[str, Any]:
        """Ce que le joueur a le droit de voir."""
        if isinstance(self._floor, Floors34Campaign):
            return self._floor.view()
        if isinstance(self._floor, FloorOneGame):
            view = {"floor": 1, **view_floor_one(self._floor)}
        else:
            view = view_floor_two(self._floor)
        return {**view, "can_continue": self.can_continue}
