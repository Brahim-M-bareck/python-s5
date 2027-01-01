"""Les données d'une partie de l'étage 5, sans aucune règle.

Drapeaux laissés aux étages suivants (FLOOR-CONTRACT §4, préfixe `f05.`) :

    f05.all_reached      les quatre personnages sont arrivés vivants à l'étage 5 (D01, Emma)
    f05.lies             mensonges radio découverts : [(menteur, victime), ...]
    f05.emergency_exit   l'étage s'est terminé par la sortie de secours
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..common.characters import CHARACTERS
from ..common.events import Event
from ..common.social.models import Relations, clamp
from .config import DEFAULT_CONFIG, FloorConfig

ZONES = ("A", "B")
CONSOLE_OF_ZONE = {"A": "console_a", "B": "console_b"}
ZONE_OF_CONSOLE = {console: zone for zone, console in CONSOLE_OF_ZONE.items()}
OTHER_ZONE = {"A": "B", "B": "A"}

__all__ = [
    "CHARACTERS",
    "Event",
    "FloorFiveState",
    "Heard",
    "Member",
    "Phase",
    "Radio",
    "Received",
    "new_state",
]


class Phase(Enum):
    PLAY = "play"
    FINISHED = "finished"


@dataclass
class Member:
    """Ce qu'un personnage apporte de l'étage 4 et emporte à l'étage 6."""

    integrity: int
    credits: int
    inventory: dict[str, int]
    relations: dict[str, Relations]
    eliminated: bool

    def relation_to(self, other: str) -> Relations:
        """Lecture seule : une relation absente vaut le départ D11, sans l'écrire dans l'état."""
        return self.relations.get(other) or Relations()


@dataclass
class Received:
    """Un code reçu par radio. Son auteur peut avoir menti : seul l'essai le dira."""

    code: str
    console: str
    sender: str
    turn: int
    status: str = "untested"  # untested | refused | accepted


@dataclass
class Radio:
    """Une transmission radio (canal autorisé entre zones, D11 A). Reste sur le serveur."""

    turn: int
    sender: str
    console: str
    code: str
    truthful: bool
    listeners: tuple[str, ...]


@dataclass
class Heard:
    """Un événement et son audience, figée à sa création (D17). None : public."""

    event: Event
    audience: frozenset[str] | None = None


@dataclass
class FloorFiveState:
    player: str
    seed: int
    config: FloorConfig
    members: dict[str, Member]
    zone_of: dict[str, str]
    version: int = 0
    turn: int = 1
    phase: Phase = Phase.PLAY
    known: dict[str, set[str]] = field(default_factory=dict)  # consoles lues sur un indice
    inbox: dict[str, list[Received]] = field(default_factory=dict)
    radios: list[Radio] = field(default_factory=list)
    lit: dict[str, int | None] = field(default_factory=dict)  # dernier tour d'activation
    success: bool | None = None
    emergency_exit: bool = False
    all_reached: bool = False
    lies: list[tuple[str, str]] = field(default_factory=list)  # (menteur, victime) découverts
    integrity_before: dict[str, int] = field(default_factory=dict)
    eliminated_here: list[str] = field(default_factory=list)
    arrived_after_emergency: bool = False  # l'étage 4 s'est fini par la sortie de secours

    @property
    def survivors(self) -> list[str]:
        """Personnages encore en jeu, dans l'ordre stable des rôles."""
        return [who for who in CHARACTERS if not self.members[who].eliminated]

    @property
    def solo(self) -> bool:
        return len(self.survivors) == 1

    @property
    def window(self) -> int:
        cfg = self.config
        return cfg.solo_max_turn_difference if self.solo else cfg.max_turn_difference

    def zone_mates(self, who: str) -> list[str]:
        zone = self.zone_of.get(who)
        return [o for o in self.survivors if o != who and self.zone_of.get(o) == zone]

    def in_zone(self, zone: str) -> list[str]:
        return [o for o in self.survivors if self.zone_of.get(o) == zone]


def partition(survivors: list[str]) -> dict[str, str]:
    """Répartition alternée par ordre stable : 4 -> 2/2, 3 -> 2/1, 2 -> 1/1, 1 -> A."""
    return {who: ZONES[index % 2] for index, who in enumerate(survivors)}


def new_state(
    player: str, seed: int, carry: dict[str, Any], config: FloorConfig = DEFAULT_CONFIG
) -> FloorFiveState:
    """État d'arrivée, à partir de ce que l'étage 4 a laissé (`session/floors.py`)."""
    members: dict[str, Member] = {}
    for who in CHARACTERS:
        raw = carry["characters"][who]
        members[who] = Member(
            integrity=clamp(int(raw.get("integrity", 100))),
            credits=max(0, int(raw.get("credits", 0))),
            inventory={k: int(v) for k, v in dict(raw.get("inventory", {})).items()},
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
        raise ValueError("Un joueur éliminé ne monte pas à l'étage 5")
    state = FloorFiveState(player, seed, config, members, zone_of={})
    state.zone_of = partition(state.survivors)
    state.known = {who: set() for who in CHARACTERS}
    state.inbox = {who: [] for who in CHARACTERS}
    state.lit = {console: None for console in CONSOLE_OF_ZONE.values()}
    # D01 : jalon d'Emma, enregistré à l'arrivée si les quatre sont actifs.
    state.all_reached = len(state.survivors) == len(CHARACTERS)
    state.integrity_before = {who: members[who].integrity for who in CHARACTERS}
    state.arrived_after_emergency = bool(carry.get("emergency_exit", False))
    return state
