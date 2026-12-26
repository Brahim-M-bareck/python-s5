"""Un événement : le seul moyen, pour les règles, de raconter ce qui s'est passé."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    """Un fait à raconter au joueur, dans l'ordre où il se produit.

    Le navigateur se contente de jouer ces événements comme une petite scène.
    """

    type: str
    actor: str | None = None
    target: str | None = None
    text: str | None = None
    data: dict[str, Any] = field(default_factory=dict)
