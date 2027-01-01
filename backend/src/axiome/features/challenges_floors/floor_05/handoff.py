"""Ce que l'étage 5 laisse à l'étage 6 (FLOOR-CONTRACT §4).

Les relations passent en D11 (nombres côté serveur seulement). L'étage 6 (`P3-F06`) n'existe pas
encore : `session/floors.py` branchera cette fonction quand il arrivera.
"""

from typing import Any

from .state import CHARACTERS, FloorFiveState


def carry_to_floor_six(state: FloorFiveState) -> dict[str, Any]:
    return {
        "characters": {
            who: {
                "integrity": m.integrity,
                "credits": m.credits,
                "inventory": dict(m.inventory),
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
            "f05.all_reached": state.all_reached,
            "f05.lies": [list(pair) for pair in state.lies],
            "f05.emergency_exit": state.emergency_exit,
        },
    }
