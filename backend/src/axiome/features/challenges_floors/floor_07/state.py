"""État serveur du Tribunal. Aucun vote ni objectif ne traverse la projection.

Drapeaux de sortie : `f07.verdict` (convicted | no_verdict), `f07.convicted` (rôle | None).
Les drapeaux précédents sont conservés ; seul `f05.lies` produit des preuves.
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
class Evidence:
    id: str
    target: str
    victim: str
    knowers: frozenset[str]


@dataclass(frozen=True)
class Heard:
    """Audience figée à la création ; None signifie public (D17)."""

    event: Event
    audience: frozenset[str] | None = None


@dataclass
class FloorSevenState:
    player: str
    seed: int
    config: FloorConfig
    members: dict[str, Member]
    version: int = 0
    turn: int = 1
    phase: Phase = Phase.PLAY
    evidence: dict[str, Evidence] = field(default_factory=dict)
    public_evidence_ids: set[str] = field(default_factory=set)
    votes: dict[str, dict[str, str]] = field(default_factory=dict)
    resolved: bool = False
    convicted: str | None = None
    flags: dict[str, Any] = field(default_factory=dict)
    integrity_before: dict[str, int] = field(default_factory=dict)
    eliminated_here: list[str] = field(default_factory=list)

    @property
    def survivors(self) -> list[str]:
        return [who for who in CHARACTERS if not self.members[who].eliminated]

    @property
    def solo(self) -> bool:
        return len(self.survivors) == 1

    @property
    def ballot(self) -> bool:
        return self.turn == self.config.max_turns


def evidence_id(liar: str, victim: str) -> str:
    """Identité par paire, indépendante du nombre et de l'ordre des preuves cachées."""
    return f"f5{liar[0]}{victim[0]}"


def new_state(
    player: str, seed: int, carry: dict[str, Any], config: FloorConfig = DEFAULT_CONFIG
) -> FloorSevenState:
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
        raise ValueError("Un joueur éliminé ne monte pas à l'étage 7")
    state = FloorSevenState(player, seed, config, members, flags=deepcopy(carry.get("flags", {})))
    state.integrity_before = {who: m.integrity for who, m in members.items()}
    pairs = state.flags.get("f05.lies", [])
    # Parcours canonique : ni l'ordre reçu ni les doublons ne changent les identifiants.
    for liar in state.survivors:
        for victim in CHARACTERS:
            if liar == victim or not any(list(pair) == [liar, victim] for pair in pairs):
                continue
            key = evidence_id(liar, victim)
            knowers = frozenset(w for w in (liar, victim) if w in state.survivors)
            state.evidence[key] = Evidence(key, liar, victim, knowers)
    return state
