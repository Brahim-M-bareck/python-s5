"""Points et confiance, communs à tous les étages.

`Bonds` est une classe de base sans données : l'état de chaque étage en hérite et apporte
ses propres champs. Les règles ne modifient jamais les dictionnaires directement, elles
passent par ces méthodes, qui font respecter les bornes.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from random import Random
from typing import Any, Protocol

from .events import Event


class TrustLimits(Protocol):
    """Ce que la configuration d'un étage doit au moins contenir."""

    @property
    def trust_min(self) -> int:
        """Confiance la plus basse."""

    @property
    def trust_max(self) -> int:
        """Confiance la plus haute."""


@dataclass(frozen=True)
class PointChange:
    """Une ligne du compte de points, relue dans le bilan."""

    who: str
    delta: int
    reason: str  # clé du dictionnaire `POINT_REASONS` de l'étage


class Bonds:
    """Outils sur les points et la confiance. L'état de l'étage fournit les champs."""

    config: TrustLimits
    rng: Random
    points: dict[str, int]
    ledger: list[PointChange]  # chaque gain et chaque perte, dans l'ordre
    trust: dict[frozenset[str], int]  # une seule valeur par paire, dans les deux sens

    def trust_between(self, a: str, b: str) -> int:
        """Confiance entre deux personnages (la même dans les deux sens)."""
        return self.trust[frozenset((a, b))]

    def change_trust(self, a: str, b: str, delta: int) -> None:
        """Modifie la confiance d'une paire sans sortir des limites de `config`."""
        pair = frozenset((a, b))
        value = self.trust[pair] + delta
        self.trust[pair] = max(self.config.trust_min, min(self.config.trust_max, value))

    def total_trust(self, who: str) -> int:
        """Somme des confiances d'un personnage : sert à départager les égalités."""
        return sum(value for pair, value in self.trust.items() if who in pair)

    def change_points(self, who: str, delta: int, reason: str) -> Event:
        """Modifie les points (jamais sous zéro) et retourne l'événement à afficher.

        `data.delta` contient la variation réelle : avec 0 point, on ne perd plus rien.
        Une vraie variation est aussi notée dans le compte relu au bilan.
        """
        before = self.points[who]
        self.points[who] = max(0, before + delta)
        change = self.points[who] - before
        if change:
            self.ledger.append(PointChange(who, change, reason))
        data = {"delta": change, "total": self.points[who], "reason": reason}
        return Event("points", who, data=data)

    def points_account(self, who: str, before: int, reasons: Mapping[str, str]) -> dict[str, Any]:
        """Compte du bilan : points au départ, à l'arrivée, et chaque variation expliquée.

        `reasons` traduit la clé d'une variation en français ; chaque étage a les siennes.
        """
        changes = [
            {"delta": change.delta, "reason": reasons[change.reason]}
            for change in self.ledger
            if change.who == who
        ]
        return {"before": before, "after": self.points[who], "changes": changes}

    def pick_lowest(self, candidates: Iterable[str], *keys: Callable[[str], int]) -> str:
        """Choisit le plus petit selon chaque critère, puis tire au sort les ex æquo."""
        remaining = list(candidates)
        for key in keys:
            lowest = min(key(c) for c in remaining)
            remaining = [c for c in remaining if key(c) == lowest]
        return self.rng.choice(remaining)


def impression(trust: int) -> str:
    """Traduit une confiance chiffrée en impression, seule information affichée."""
    if trust >= 1:
        return "ALLY"
    if trust <= -2:
        return "HOSTILE"
    return "WARY" if trust < 0 else "NEUTRAL"
