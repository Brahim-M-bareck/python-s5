"""Les actions vues par le joueur."""

from dataclasses import dataclass


class IllegalAction(ValueError):
    """Action refusée : elle n'est pas permise dans la situation actuelle."""


@dataclass(frozen=True)
class Option:
    """Une action proposée au joueur, prête à être affichée."""

    id: str
    label: str
    hint: str
    place: str  # endroit de la pièce où le personnage doit se rendre
    target: str | None = None
    document: str | None = None  # carte concernée, au bureau de l'étage 2 seulement
    automatic: bool = False  # seule action possible et sans enjeu : la page la joue elle-même
