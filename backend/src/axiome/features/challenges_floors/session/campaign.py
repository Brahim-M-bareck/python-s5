"""Une partie complète : l'étage en cours et le passage au suivant.

La campagne ne connaît que le protocole `FloorGame` et le registre de `session/floors.py`.
Elle ne contient aucune règle et aucun nom d'étage : ajouter un étage ne la modifie pas.
"""

from typing import Any

from ..common.floor import Action, FloorGame
from ..common.options import IllegalAction
from .floors import CampaignContext, entry_for, first_floor

NEXT_FLOOR = "next_floor"


class Campaign:
    """Enchaîne les étages pour un même joueur et une même graine."""

    def __init__(self, player: str, seed: int, game_id: str | None = None, llm: Any = None) -> None:
        self._context = CampaignContext(player, seed, game_id, llm)
        self._floor: FloorGame = first_floor(self._context)

    @property
    def floor_number(self) -> int:
        return self._floor.number

    @property
    def version(self) -> int:
        """Numéro du dernier tour joué. Il continue d'augmenter d'un étage à l'autre."""
        return self._floor.version

    @property
    def can_continue(self) -> bool:
        """Vrai si le joueur peut demander l'étage suivant (`next_floor`).

        Toujours faux pour un étage à passage automatique : il n'y a pas de bouton à presser.
        """
        entry = entry_for(self._floor)
        return not entry.auto_advance and entry.can_leave(self._floor, self._context)

    def start(self) -> list[Any]:
        """Scène d'ouverture de l'étage en cours."""
        return self._floor.start()

    def play(self, action: Action) -> list[Any]:
        """Joue une action, une intention structurée, ou monte à l'étage suivant."""
        if action == NEXT_FLOOR:
            return self._climb()
        entry = entry_for(self._floor)
        if isinstance(action, dict) and not entry.accepts_intents:
            raise IllegalAction("Les intentions structurées commencent à l'étage 3")
        events = self._floor.play(action)
        if (
            entry.auto_advance
            and entry.enter_next is not None
            and entry.can_leave(self._floor, self._context)
        ):
            self._floor = entry.enter_next(self._floor, self._context)
        return events

    def _climb(self) -> list[Any]:
        """Entre à l'étage suivant avec ce que l'étage en cours lui laisse."""
        enter_next = entry_for(self._floor).enter_next
        if enter_next is None or not self.can_continue:
            raise IllegalAction("L'étage suivant n'est pas accessible")
        self._floor = enter_next(self._floor, self._context)
        return self._floor.start()

    def view(self) -> dict[str, Any]:
        """Ce que le joueur a le droit de voir."""
        return {**entry_for(self._floor).view(self._floor), "can_continue": self.can_continue}

    def replay_decisions(self, record: dict[str, Any] | None) -> None:
        """Avant de rejouer une action : les propositions LLM enregistrées pour elle (R-08b)."""
        self._context.decisions.feed(record)

    def take_decisions(self) -> dict[str, Any] | None:
        """Après une action jouée : les propositions LLM à sauvegarder avec elle (ou None)."""
        llm = self._context.llm
        return self._context.decisions.take(
            getattr(llm, "provider_label", None), getattr(llm, "model", None)
        )
