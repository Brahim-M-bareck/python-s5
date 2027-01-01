"""What floor 2 hands over to the social floors (3+): the campaign carry, in D11 relations.

Floors 1-2 keep their own symmetric trust level (−3…+3) as an internal rule scale; it never
leaves floor 2. At the exit, each level becomes one D11 `Relation` (`common/social/models.py`),
the only relation type from floor 3 on. Both directions get the same values, and the table is
chosen so that the qualitative impression a player saw on floor 2 is the impression floor 3
derives (ALLY/NEUTRAL/WARY/HOSTILE; tested). No number from this table reaches a view.
"""

from typing import Any

from ..common.characters import CHARACTERS
from ..common.social.models import ROLE_ORDER
from .state import FloorTwoState

# Floor-2 trust level -> D11 (trust, hostility). Affinity 50 and suspicion 0 for every pair.
LEVEL_TO_RELATION: dict[int, tuple[int, int]] = {
    -3: (10, 60),  # HOSTILE
    -2: (20, 60),  # HOSTILE (just enough: HOSTILE_HOSTILITY = 60)
    -1: (35, 0),  # WARY (WARY_MAX_TRUST = 35)
    0: (50, 0),  # NEUTRAL
    1: (65, 0),  # ALLY (ALLY_TRUST = 65)
    2: (80, 0),  # ALLY
    3: (90, 0),  # ALLY
}
START_INTEGRITY = 100  # D11


def relation(level: int) -> dict[str, int]:
    """The D11 relation for one floor-2 trust level (clamped to −3…+3)."""
    trust, hostility = LEVEL_TO_RELATION[max(-3, min(3, level))]
    return {"trust": trust, "affinity": 50, "suspicion": 0, "hostility": hostility}


def carry_to_floor_three(state: FloorTwoState) -> dict[str, Any]:
    """Final floor-2 state -> the social floors' neighbour contract (`previous_floor_result`).

    Integrity starts at 100, credits are the floor-2 points; memories, private notes, public
    events and floor history start empty. Trust exists only between surviving pairs, so a pair
    with an eliminated character is NEUTRAL.
    """
    survivors = [r for r in CHARACTERS if r in state.survivors and r != state.eliminated]

    def level(role: str, target: str) -> int:
        both_alive = role in survivors and target in survivors
        return state.trust_between(role, target) if both_alive else 0

    return {
        "characters": [
            {
                "id": role,
                "integrity": START_INTEGRITY,
                "credits": max(0, int(state.points.get(role, 0))),
                "energy_cells": {r: 0 for r in ROLE_ORDER},
                "inventory": {},
                "eliminated": role not in survivors,
                "relations": {
                    target: relation(level(role, target)) for target in ROLE_ORDER if target != role
                },
            }
            for role in ROLE_ORDER
        ],
        "memories": {},
        "public_events": [],
        "floor_history": {},
        "private_notes": {},
    }
