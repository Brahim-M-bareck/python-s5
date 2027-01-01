"""Individual clearance at the end of floor 4 and the result handed to floor 5.

Reactor success does not clear free riders: a character is cleared by contributing to the
reactor, by a verified document, or by a protection token (owner-approved local rule).
"""

from __future__ import annotations

from ..common.social.models import ROLE_ORDER
from ..common.social.table import SocialTable, visible_events
from .rules import Floor4State


def _clearance(
    state: Floor4State, contributed: bool, has_document: bool, token_held: int, token_used: bool
) -> tuple[bool, str]:
    if state.success:
        if contributed:
            return True, "reactor_contributor"
        if has_document:
            return True, "document_clearance"
        if token_held >= 1:
            return True, "token_clearance"
        return False, "not_cleared_no_contribution"
    if token_used:
        return True, "protected_emergency_exit"
    if has_document:
        return True, "document_clearance"
    return False, "emergency_exit"


def floor5_handoff(table: SocialTable, state: Floor4State, floor3_solver: str | None) -> dict:
    characters = []
    for role in ROLE_ORDER:
        c = table.chars[role]
        deposited = state.deposited_by.get(role, 0)
        repairs = state.repair_kits_used_by.get(role, 0)
        documents = c.inventory.get("confidential_document", 0)
        inspected = role in state.documents_inspected_by
        token_used = role in state.protected_actors
        token_held = c.inventory.get("protection_token", 0)
        contributed = deposited >= 1 or repairs >= 1
        has_document = documents >= 1 or inspected
        cleared, cleared_via = _clearance(state, contributed, has_document, token_held, token_used)
        characters.append(
            {
                "id": role,
                "integrity": c.integrity,
                "credits": c.credits,
                "energy_cells": dict(c.energy_cells),
                "inventory": dict(c.inventory),
                "eliminated": c.eliminated,
                "deposited_cells": deposited,
                "repair_kits_used": repairs,
                "documents_held": documents,
                "document_inspected": inspected,
                "protection_token_held": token_held,
                "protection_token_used": token_used,
                "cleared": cleared,
                "cleared_via": cleared_via,
                "clearance_evidence": {
                    "reactor_success": bool(state.success),
                    "contributed_to_reactor": contributed,
                    "deposited_cells": deposited,
                    "repair_kits_used": repairs,
                    "has_verified_document": bool(has_document),
                    "has_protection_token": bool(token_held >= 1 or token_used),
                    "floor3_solved_by_actor": floor3_solver == role,
                },
            }
        )
    return {
        "next_floor": 5,
        "emergency_exit": state.emergency_exit,
        "deposited_cells": state.deposited,
        "required_cells": state.required_cells,
        "floor3_solver": floor3_solver,
        "characters": characters,
        # Only what the player was allowed to see: private events never leak through the handoff.
        "public_events": table.public_facts + [e["type"] for e in visible_events(table)],
    }
