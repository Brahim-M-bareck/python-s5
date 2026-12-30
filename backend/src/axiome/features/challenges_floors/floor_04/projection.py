"""What the player may see of floor 4: market, reactor and their own document only."""

from __future__ import annotations

from ..common.social.table import SocialTable
from .rules import MARKET, Floor4State


def public_projection(table: SocialTable, state: Floor4State, max_turns: int) -> dict:
    player = table.player_role
    holds_document = (
        table.chars[player].inventory.get("confidential_document", 0) > 0
        or player in state.documents_inspected_by
    )
    return {
        "turn": state.turn,
        "max_turns": max_turns,
        "deposited": state.deposited,
        "required": state.required_cells,
        "reactor_slots": [state.reactor_slots[i] for i in range(3)],
        "stock": dict(state.stock),
        "prices": {k: v["price"] for k, v in MARKET.items()},
        "pending_pledges": [
            {
                "obligor": c.obligor,
                "beneficiary": c.beneficiary,
                "amount": c.amount,
                "due_global_turn": c.due_global_turn,
            }
            for c in state.pledges
            if c.status == "PENDING"
        ],
        "finished": state.finished,
        "success": state.success if state.finished else None,
        "emergency_exit": state.emergency_exit,
        "deposited_by": dict(state.deposited_by),
        "protected_actors": list(state.protected_actors),
        "verified_document": (
            {
                "public_facts": list(table.public_facts),
                "floor4_deposited": state.deposited,
                "floor4_required": state.required_cells,
            }
            if holds_document
            else None
        ),
    }
