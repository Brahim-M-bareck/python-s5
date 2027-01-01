"""Ce que chaque moteur d'étage doit offrir à la campagne (docs/specs/FLOOR-CONTRACT.md §3).

La campagne ne connaît que ce protocole : elle ne lit jamais les règles d'un étage. Le passage
d'un étage au suivant est décrit dans `session/floors.py`, qui seul connaît les deux côtés.
"""

from typing import Any, Protocol

# Une action est soit l'identifiant d'une option proposée, soit une intention structurée
# (dictionnaire avec une clé `kind`), validée par l'étage lui-même.
Action = str | dict[str, Any]


class FloorGame(Protocol):
    """Un étage en cours de partie."""

    @property
    def number(self) -> int:
        """Numéro de l'étage affiché au joueur (1 à 10)."""
        ...

    @property
    def finished(self) -> bool:
        """Vrai quand il n'y a plus rien à jouer à cet étage."""
        ...

    @property
    def version(self) -> int:
        """Numéro du dernier tour accepté ; augmente d'exactement 1 par action."""
        ...

    def start(self) -> list[Any]:
        """Scène d'ouverture. Ne change aucune règle."""
        ...

    def play(self, action: Action) -> list[Any]:
        """Joue une action entière ou lève `IllegalAction` sans rien modifier."""
        ...
