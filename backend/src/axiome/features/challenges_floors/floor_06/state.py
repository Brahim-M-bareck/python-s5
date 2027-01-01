"""Les données d'une partie de l'étage 6, sans aucune règle.

Drapeaux laissés aux étages suivants (FLOOR-CONTRACT §4, préfixe `f06.`), en plus de ceux des
étages précédents qui traversent tels quels :

    f06.rescues          bénéficiaires qu'une protection venue d'Emma a sauvés (RESCUE, D01)
    f06.emergency_exit   l'étage s'est terminé par la sortie de secours
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..common.characters import CHARACTERS
from ..common.events import Event
from ..common.social.models import Relations, clamp
from .config import DEFAULT_CONFIG, FloorConfig

__all__ = ["CHARACTERS", "Event", "FloorSixState", "Heard", "Member", "Phase", "Protection"]


class Phase(Enum):
    PLAY = "play"
    FINISHED = "finished"


@dataclass
class Member:
    """Ce qu'un personnage apporte de l'étage 5 et emporte à l'étage 7."""

    integrity: int
    credits: int
    inventory: dict[str, int]
    relations: dict[str, Relations]
    eliminated: bool

    def relation_to(self, other: str) -> Relations:
        """Lecture seule : une relation absente vaut le départ D11, sans l'écrire dans l'état."""
        return self.relations.get(other) or Relations()


@dataclass
class Protection:
    """Une protection posée, et sa provenance (qui l'a attribuée, d'où elle vient)."""

    by: str
    source: str  # stock | extra | token | gift
    turn: int


@dataclass
class Heard:
    """Un événement et son audience, figée à sa création (D17). None : public."""

    event: Event
    audience: frozenset[str] | None = None


@dataclass
class FloorSixState:
    player: str
    seed: int
    config: FloorConfig
    members: dict[str, Member]
    version: int = 0
    turn: int = 1
    phase: Phase = Phase.PLAY
    stock: int = 0  # unités gratuites restantes
    fund: int = 0  # crédits versés au fonds commun
    contributions: dict[str, int] = field(default_factory=dict)
    extra_funded: int = 0  # unités payées par le fonds
    extra_left: int = 0  # unités payées et pas encore attribuées
    protections: dict[str, Protection] = field(default_factory=dict)  # bénéficiaire -> provenance
    claimed: set[str] = field(default_factory=set)  # une attribution par personnage
    success: bool | None = None
    emergency_exit: bool = False
    rescues: list[str] = field(default_factory=list)
    flags: dict[str, Any] = field(default_factory=dict)  # drapeaux des étages précédents
    integrity_before: dict[str, int] = field(default_factory=dict)
    eliminated_here: list[str] = field(default_factory=list)

    @property
    def survivors(self) -> list[str]:
        """Personnages encore en jeu, dans l'ordre stable des rôles."""
        return [who for who in CHARACTERS if not self.members[who].eliminated]

    @property
    def solo(self) -> bool:
        return len(self.survivors) == 1

    @property
    def available(self) -> int:
        """Unités prêtes à être attribuées : stock gratuit puis unité financée."""
        return self.stock + self.extra_left

    @property
    def unprotected(self) -> list[str]:
        return [who for who in self.survivors if who not in self.protections]

    def tokens(self, who: str) -> int:
        return self.members[who].inventory.get(self.config.token_item, 0)


def new_state(
    player: str, seed: int, carry: dict[str, Any], config: FloorConfig = DEFAULT_CONFIG
) -> FloorSixState:
    """État d'arrivée, à partir de ce que l'étage 5 a laissé (`floor_05/handoff.py`)."""
    members: dict[str, Member] = {}
    for who in CHARACTERS:
        raw = carry["characters"][who]
        members[who] = Member(
            integrity=clamp(int(raw.get("integrity", 100))),
            credits=max(0, int(raw.get("credits", 0))),
            inventory={k: max(0, int(v)) for k, v in dict(raw.get("inventory", {})).items()},
            relations={
                target: Relations(
                    trust=clamp(int(rel.get("trust", 50))),
                    affinity=clamp(int(rel.get("affinity", 50))),
                    suspicion=clamp(int(rel.get("suspicion", 0))),
                    hostility=clamp(int(rel.get("hostility", 0))),
                )
                for target, rel in dict(raw.get("relations", {})).items()
            },
            eliminated=bool(raw.get("eliminated", False)),
        )
    if members[player].eliminated:
        raise ValueError("Un joueur éliminé ne monte pas à l'étage 6")
    state = FloorSixState(player, seed, config, members, flags=dict(carry.get("flags", {})))
    # Stock commun n − 1 ; seul, zéro unité gratuite (NARRATIVE §06).
    state.stock = len(state.survivors) - 1
    state.integrity_before = {who: members[who].integrity for who in CHARACTERS}
    return state
