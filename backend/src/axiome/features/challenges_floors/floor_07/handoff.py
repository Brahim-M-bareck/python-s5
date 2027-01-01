"""Contrat pour l'étage 8 futur : personnages, drapeaux précédents et verdict seulement."""

from copy import deepcopy
from typing import Any

from .state import CHARACTERS, FloorSevenState


def carry_to_floor_eight(state: FloorSevenState) -> dict[str, Any]:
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
            **deepcopy(state.flags),
            "f07.verdict": "convicted" if state.convicted else "no_verdict",
            "f07.convicted": state.convicted,
        },
    }
