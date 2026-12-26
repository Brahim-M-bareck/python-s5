"""Une partie complète. Elle ne contient pour l'instant que l'étage 1.

Tous les moteurs d'étage offriront les mêmes méthodes (`start`, `play`, `finished`). La
campagne n'aura donc besoin de connaître aucune de leurs règles.
"""

from typing import Any

from ..common.events import Event
from ..floor_01.engine import FloorOneGame
from ..floor_01.projection import player_view as view_floor_one


class Campaign:
    """Enchaîne les étages pour un même joueur et une même graine."""

    def __init__(self, player: str, seed: int) -> None:
        self._floor = FloorOneGame(player, seed)

    @property
    def version(self) -> int:
        """Numéro du dernier tour joué."""
        return self._floor.state.version

    @property
    def can_continue(self) -> bool:
        """Faux tant que l'étage suivant n'existe pas."""
        return False

    def start(self) -> list[Event]:
        """Scène d'ouverture de l'étage."""
        return self._floor.start()

    def play(self, action: str) -> list[Event]:
        """Joue une action choisie par le joueur."""
        return self._floor.play(action)

    def view(self) -> dict[str, Any]:
        """Ce que le joueur a le droit de voir."""
        return {"floor": 1, **view_floor_one(self._floor), "can_continue": self.can_continue}
