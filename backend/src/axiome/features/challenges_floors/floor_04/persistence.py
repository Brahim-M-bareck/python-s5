"""Floor 4 state <-> JSON snapshot (payload_version 2)."""

from __future__ import annotations

from ..common.social.models import commitment_from_dict, commitment_to_dict
from .rules import Floor4State


def dump(state: Floor4State) -> dict:
    return {
        "turn": state.turn,
        "deposited": state.deposited,
        "stock": dict(state.stock),
        "inventory": {k: dict(v) for k, v in state.inventory.items()},
        "pledges": [commitment_to_dict(c) for c in state.pledges],
        "reactor_slots": {str(k): bool(v) for k, v in state.reactor_slots.items()},
        "deposited_by": dict(state.deposited_by),
        "repair_kits_used_by": dict(state.repair_kits_used_by),
        "documents_inspected_by": {k: list(v) for k, v in state.documents_inspected_by.items()},
        "protected_actors": list(state.protected_actors),
        "required_cells": state.required_cells,
        "finished": state.finished,
        "success": state.success,
        "emergency_exit": state.emergency_exit,
    }


def load(data: dict) -> Floor4State:
    return Floor4State(
        turn=data["turn"],
        deposited=data["deposited"],
        stock=dict(data["stock"]),
        inventory={k: dict(v) for k, v in data.get("inventory", {}).items()},
        pledges=[commitment_from_dict(c) for c in data["pledges"]],
        reactor_slots={
            i: bool(data.get("reactor_slots", {}).get(str(i), i < data["deposited"]))
            for i in range(3)
        },
        deposited_by=dict(data.get("deposited_by", {})),
        repair_kits_used_by=dict(data.get("repair_kits_used_by", {})),
        documents_inspected_by={
            k: list(v) for k, v in data.get("documents_inspected_by", {}).items()
        },
        protected_actors=list(data.get("protected_actors", [])),
        required_cells=int(data.get("required_cells", 3)),
        finished=data["finished"],
        success=data["success"],
        emergency_exit=data["emergency_exit"],
    )
