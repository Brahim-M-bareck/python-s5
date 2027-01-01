"""Ce que l'étage 6 laisse à l'étage 7 (FLOOR-CONTRACT §4).

La protection ne traverse pas les étages (NARRATIVE §06) ; les jetons restants, si. Les drapeaux
des étages précédents passent tels quels. L'étage 7 (`P3-F07`) n'existe pas encore.
"""

from typing import Any

from .state import CHARACTERS, FloorSixState


def carry_to_floor_seven(state: FloorSixState) -> dict[str, Any]:
    return {
        "characters": {
            who: {
                "integrity": m.integrity,
                "credits": m.credits,
                "inventory": {k: v for k, v in m.inventory.items() if v > 0},
                "eliminated": m.eliminated,
                "relations": {
                    target: {
                        "trust": rel.trust,
                        "affinity": rel.affinity,
                        "suspicion": rel.suspicion,
                        "hostility": rel.hostility,
                    }
                    for target, rel in m.relations.items()
                },
            }
            for who, m in ((w, state.members[w]) for w in CHARACTERS)
        },
        "flags": {
            **state.flags,
            "f06.rescues": list(state.rescues),
            "f06.emergency_exit": state.emergency_exit,
        },
    }
