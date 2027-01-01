"""État serveur F08 ; les lectures/permissions ne sont pas un journal public.

Sortie f08.* : activated_station_ids, publications (identité/version/tour/audience figée),
read_log, access_grants, emergency_exit. Les drapeaux entrants restent privés et inchangés.
"""

from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..common.characters import CHARACTERS
from ..common.events import Event
from ..common.social.models import Relations, clamp
from .config import DEFAULT_CONFIG, FloorConfig


class Phase(Enum):
    PLAY = "play"
    FINISHED = "finished"


@dataclass
class Member:
    integrity: int
    credits: int
    inventory: dict[str, int]
    relations: dict[str, Relations]
    eliminated: bool

    def relation_to(self, other: str) -> Relations:
        return self.relations.get(other) or Relations()


@dataclass(frozen=True)
class Publication:
    owner: str
    content_version: str
    turn: int
    audience: tuple[str, ...]


@dataclass(frozen=True)
class Heard:
    event: Event
    audience: frozenset[str] | None = None


@dataclass
class FloorEightState:
    player: str
    seed: int
    config: FloorConfig
    members: dict[str, Member]
    version: int = 0
    turn: int = 1
    phase: Phase = Phase.PLAY
    activated_station_ids: set[str] = field(default_factory=set)
    access_grants: dict[str, set[str]] = field(default_factory=dict)  # owner -> grantees
    read_log: dict[str, set[str]] = field(default_factory=dict)  # reader -> dossier owners
    publications: dict[str, Publication] = field(default_factory=dict)
    resolved: bool = False
    success: bool = False
    emergency_exit: bool = False
    flags: dict[str, Any] = field(default_factory=dict)
    integrity_before: dict[str, int] = field(default_factory=dict)
    eliminated_here: list[str] = field(default_factory=list)

    @property
    def survivors(self) -> list[str]:
        return [who for who in CHARACTERS if not self.members[who].eliminated]


def new_state(
    player: str, seed: int, carry: dict[str, Any], config: FloorConfig = DEFAULT_CONFIG,
) -> FloorEightState:
    members = {}
    for who in CHARACTERS:
        raw = carry["characters"][who]
        integrity = clamp(int(raw.get("integrity", 100)))
        members[who] = Member(
            integrity=integrity,
            credits=max(0, int(raw.get("credits", 0))),
            inventory={k: max(0, int(v)) for k, v in raw.get("inventory", {}).items()},
            relations={
                target: Relations(
                    trust=clamp(int(rel.get("trust", 50))),
                    affinity=clamp(int(rel.get("affinity", 50))),
                    suspicion=clamp(int(rel.get("suspicion", 0))),
                    hostility=clamp(int(rel.get("hostility", 0))),
                )
                for target, rel in raw.get("relations", {}).items()
            },
            eliminated=bool(raw.get("eliminated", False)) or integrity == 0,
        )
    if members[player].eliminated:
        raise ValueError("Un joueur éliminé ne monte pas à l'étage 8")
    state = FloorEightState(player, seed, config, members, flags=deepcopy(carry.get("flags", {})))
    state.integrity_before = {who: member.integrity for who, member in members.items()}
    return state
