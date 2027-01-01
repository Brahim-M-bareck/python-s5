"""Floor 4 — The Market: Resource Economy, Usable Items, Reactor Challenge & Clearance.

Coherent competitive rules:
- Market items (server-authoritative prices and finite shared stock):
  * energy_cell (3 CR, stock 5): required to charge reactor slots via `deposit_energy`.
  * repair_kit (4 CR, stock 4): `use_repair_kit` reduces required cells by 1 (min 1)
    and immediately completes the reactor if deposited >= required.
  * confidential_document (2 CR, stock 2): contains ONLY already-published verified
    facts (D08 — zero private leaks!) + public reactor market briefing. Usable via
    `inspect_document` (also readable in player inventory).
  * protection_token (5 CR, stock 4): automatically consumed on timeout failure to
    block the -20 INT emergency-exit penalty for the holder.
- Single source of truth: purchased items live on BOTH `char.inventory` and
  `state.inventory` so the public projection and UI always stay accurate.
- Formal `DEPOSIT_PLEDGE` commitments resolve via `apply_commitment_outcome` (D06):
  kept -> +15 trust & fulfilled_by; broken -> -35 trust / +25 hostility / betrayed_by.
- Victory: `deposited >= required_cells` before or on turn 8.
- Failure (turn 8 expiry with `deposited < required_cells`): -20 INT to active
  survivors without a `protection_token`, then emergency exit to Floor 5.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..common.social.models import (
    ROLE_ORDER,
    AgentMemory,
    CharacterState,
    Commitment,
    apply_commitment_outcome,
    clamp,
)

# Canonical market catalogue (immutable default template; session copies stock).
MARKET: dict[str, dict] = {
    "energy_cell": {"price": 3, "stock": 5, "type": "resource"},
    "repair_kit": {"price": 4, "stock": 4, "type": "resource"},
    "confidential_document": {"price": 2, "stock": 2, "type": "document"},
    "protection_token": {"price": 5, "stock": 4, "type": "token"},
}

REACTOR_SLOTS = 3
MAX_TURNS = 8
INTEGRITY_LOSS_ON_FAILURE = 20


@dataclass
class Floor4Config:
    max_turns: int = MAX_TURNS
    required_cells: int = 3
    integrity_loss_on_failure: int = INTEGRITY_LOSS_ON_FAILURE


@dataclass
class Floor4State:
    turn: int = 0
    deposited: int = 0
    stock: dict[str, int] = field(
        default_factory=lambda: {k: v["stock"] for k, v in MARKET.items()}
    )
    inventory: dict[str, dict[str, int]] = field(default_factory=dict)
    pledges: list[Commitment] = field(default_factory=list)
    reactor_slots: dict[int, bool] = field(
        default_factory=lambda: {i: False for i in range(REACTOR_SLOTS)}
    )
    deposited_by: dict[str, int] = field(default_factory=dict)
    repair_kits_used_by: dict[str, int] = field(default_factory=dict)
    documents_inspected_by: dict[str, list[str]] = field(default_factory=dict)
    protected_actors: list[str] = field(default_factory=list)
    required_cells: int = 3
    finished: bool = False
    success: bool = False
    emergency_exit: bool = False


class Floor4Handler:
    """Manages market purchases, usable items, deposits, pledges, and clearance."""

    def __init__(self):
        self.config = type(
            "Cfg",
            (),
            {
                "max_turns": MAX_TURNS,
                "required_cells": 3,
                "integrity_loss_on_failure": INTEGRITY_LOSS_ON_FAILURE,
            },
        )()

    @staticmethod
    def public_projection(
        state: Floor4State,
        active: list[str],
        chars: dict[str, CharacterState] | None = None,
    ) -> dict:
        resources = {}
        for r in active:
            c = (chars or {}).get(r)
            resources[r] = {
                "credits": c.credits if c else 0,
                "energy_cells": c.energy_cells.get(r, 0) if c else 0,
                "inventory": dict(c.inventory) if c else {},
            }
        return {
            "floor": 4,
            "turn": state.turn,
            "max_turns": MAX_TURNS,
            "deposited": state.deposited,
            "required": state.required_cells,
            "emergency_exit": state.emergency_exit,
            "finished": state.finished,
            "success": state.success if state.finished else None,
            "resources": resources,
        }

    def apply_turn(
        self,
        state: Floor4State,
        chars: dict[str, CharacterState],
        memories: dict[str, AgentMemory],
        actions: dict[str, list[dict]],
        public_facts: list[str],
        global_turn: int,
        events: list[dict],
    ) -> dict:
        if state.finished:
            raise ValueError("floor 4 already finished")
        active = [r for r in ROLE_ORDER if r in chars and chars[r].active]
        state.turn += 1
        turn = state.turn

        # 1. Process each active actor's actions.
        for actor in active:
            for act in actions.get(actor, []):
                kind = act.get("action")
                if kind == "buy":
                    self._buy(state, chars[actor], act, actor, events, public_facts)
                elif kind == "deposit_energy":
                    self._deposit_energy(state, chars[actor], act, actor, events)
                elif kind == "use_repair_kit":
                    self._use_repair_kit(state, chars[actor], act, actor, events)
                elif kind == "inspect_document":
                    self._inspect_document(state, chars[actor], actor, events, public_facts)
                elif kind == "pledge_deposit":
                    self._pledge_deposit(state, act, actor, global_turn, events)
                elif kind == "wait":
                    continue
                else:
                    raise ValueError(f"{actor}: unknown floor-4 action {kind!r}")

        # 2. Resolve deposit pledges whose window expired (D05/D06 real consequences!).
        for c in list(state.pledges):
            if c.status == "PENDING" and c.due_global_turn <= global_turn:
                total_deposited_by_obligor = state.deposited_by.get(c.obligor, 0)
                fulfilled = total_deposited_by_obligor >= c.amount
                apply_commitment_outcome(
                    chars,
                    memories,
                    c,
                    fulfilled,
                    events,
                    "DEPOSIT_PLEDGE_KEPT" if fulfilled else "DEPOSIT_PLEDGE_BROKEN",
                )
        state.pledges = [c for c in state.pledges if c.status == "PENDING"]

        # 3. Check reactor completion (also catches repair_kit reducing required <= deposited!).
        if state.deposited >= state.required_cells and not state.finished:
            state.finished = True
            state.success = True
            events.append(
                {
                    "type": "FLOOR4_REACTOR_FULL",
                    "turn": turn,
                    "deposited": state.deposited,
                    "required": state.required_cells,
                    "audience": sorted(active),
                }
            )
            return {"status": "success", "next_floor": 5, "turn": turn}

        # 4. Check turn limit expiry -> protection token blocks -20 INT for its holder!
        if turn >= MAX_TURNS:
            state.finished = True
            state.success = False
            state.emergency_exit = True
            for a in active:
                if chars[a].inventory.get("protection_token", 0) >= 1:
                    chars[a].inventory["protection_token"] -= 1
                    if chars[a].inventory["protection_token"] == 0:
                        del chars[a].inventory["protection_token"]
                    if a in state.inventory and "protection_token" in state.inventory[a]:
                        state.inventory[a]["protection_token"] = max(
                            0, state.inventory[a]["protection_token"] - 1
                        )
                        if state.inventory[a]["protection_token"] == 0:
                            del state.inventory[a]["protection_token"]
                    state.protected_actors.append(a)
                    events.append(
                        {
                            "type": "PROTECTION_TOKEN_USED",
                            "actor": a,
                            "turn": turn,
                            "audience": sorted(active),
                        }
                    )
                else:
                    chars[a].integrity = clamp(
                        chars[a].integrity - Floor4Config.integrity_loss_on_failure
                    )
            for i in range(REACTOR_SLOTS):
                state.reactor_slots[i] = False
            events.append(
                {
                    "type": "FLOOR4_EMERGENCY_EXIT",
                    "turn": turn,
                    "integrity_loss": Floor4Config.integrity_loss_on_failure,
                    "protected_actors": list(state.protected_actors),
                    "audience": sorted(active),
                }
            )
            return {
                "status": "failure_rescue",
                "next_floor": 5,
                "emergency_exit": True,
                "turn": turn,
            }

        return {"status": "ongoing", "turn": turn, "deposited": state.deposited}

    def _buy(
        self,
        state: Floor4State,
        char: CharacterState,
        act: dict,
        actor: str,
        events: list[dict],
        public_facts: list[str],
    ) -> None:
        item = act.get("item_id")
        amount = act.get("amount", 1)
        if item not in MARKET:
            raise ValueError(f"{actor}: unknown market item {item!r}")
        if not isinstance(amount, int) or amount <= 0:
            raise ValueError(f"{actor}: buy amount must be positive")
        if state.stock.get(item, 0) < amount:
            raise ValueError(f"{actor}: insufficient stock for {item}")
        price = MARKET[item]["price"] * amount
        if char.credits < price:
            raise ValueError(f"{actor}: insufficient credits for {item} (needs {price})")
        char.credits -= price
        state.stock[item] -= amount

        # Sync BOTH char.inventory (source of truth for public_state!) and state.inventory.
        char.inventory[item] = char.inventory.get(item, 0) + amount
        state.inventory.setdefault(actor, {})
        state.inventory[actor][item] = state.inventory[actor].get(item, 0) + amount

        if item == "energy_cell":
            char.energy_cells[actor] = char.energy_cells.get(actor, 0) + amount

        event = {
            "type": "ITEM_BOUGHT",
            "actor": actor,
            "item_id": item,
            "amount": amount,
            "price": price,
            "audience": [actor],
        }
        if item == "confidential_document":
            event["public_facts"] = list(public_facts)
        events.append(event)

    def _deposit_energy(
        self,
        state: Floor4State,
        char: CharacterState,
        act: dict,
        actor: str,
        events: list[dict],
    ) -> None:
        amount = act.get("amount", 1)
        held = char.energy_cells.get(actor, 0)
        if not isinstance(amount, int) or amount <= 0 or amount > held:
            raise ValueError(f"{actor}: cannot deposit {amount} cells (has {held})")
        char.energy_cells[actor] = held - amount
        # Keep inventory["energy_cell"] aligned with cells in hand.
        if char.inventory.get("energy_cell", 0) > 0:
            left = max(0, char.inventory["energy_cell"] - amount)
            if left == 0:
                char.inventory.pop("energy_cell", None)
            else:
                char.inventory["energy_cell"] = left
        if actor in state.inventory and state.inventory[actor].get("energy_cell", 0) > 0:
            left_s = max(0, state.inventory[actor]["energy_cell"] - amount)
            if left_s == 0:
                state.inventory[actor].pop("energy_cell", None)
            else:
                state.inventory[actor]["energy_cell"] = left_s

        state.deposited += amount
        state.deposited_by[actor] = state.deposited_by.get(actor, 0) + amount
        filled = min(state.deposited, REACTOR_SLOTS)
        for i in range(REACTOR_SLOTS):
            state.reactor_slots[i] = i < filled
        events.append(
            {
                "type": "ENERGY_DEPOSITED",
                "actor": actor,
                "amount": amount,
                "total_deposited": state.deposited,
                "reactor_slots": [state.reactor_slots[i] for i in range(REACTOR_SLOTS)],
                "audience": sorted(ROLE_ORDER),
            }
        )

    def _use_repair_kit(
        self,
        state: Floor4State,
        char: CharacterState,
        act: dict,
        actor: str,
        events: list[dict],
    ) -> None:
        have = char.inventory.get("repair_kit", 0)
        if have < 1:
            have = state.inventory.get(actor, {}).get("repair_kit", 0)
        if have < 1:
            raise ValueError(f"{actor}: no repair kits in inventory")
        if char.inventory.get("repair_kit", 0) > 0:
            char.inventory["repair_kit"] -= 1
            if char.inventory["repair_kit"] == 0:
                del char.inventory["repair_kit"]
        if state.inventory.get(actor, {}).get("repair_kit", 0) > 0:
            state.inventory[actor]["repair_kit"] -= 1
            if state.inventory[actor]["repair_kit"] == 0:
                del state.inventory[actor]["repair_kit"]

        state.repair_kits_used_by[actor] = state.repair_kits_used_by.get(actor, 0) + 1
        state.required_cells = max(1, state.required_cells - 1)
        events.append(
            {
                "type": "REPAIR_KIT_USED",
                "actor": actor,
                "effective_required": state.required_cells,
                "audience": sorted(ROLE_ORDER),
            }
        )

    def _inspect_document(
        self,
        state: Floor4State,
        char: CharacterState,
        actor: str,
        events: list[dict],
        public_facts: list[str],
    ) -> None:
        if char.inventory.get("confidential_document", 0) < 1:
            raise ValueError(f"{actor}: no confidential document in inventory")
        facts = list(public_facts)
        state.documents_inspected_by[actor] = facts
        events.append(
            {
                "type": "DOCUMENT_INSPECTED",
                "actor": actor,
                "public_facts": facts,
                "audience": [actor],
            }
        )

    def _pledge_deposit(
        self,
        state: Floor4State,
        act: dict,
        actor: str,
        global_turn: int,
        events: list[dict],
    ) -> None:
        self.record_pledge(
            state, actor, act.get("beneficiary"), act.get("amount", 1), global_turn, events
        )

    @staticmethod
    def record_pledge(
        state: Floor4State,
        actor: str,
        beneficiary: Any,
        amount: Any,
        global_turn: int,
        events: list[dict],
    ) -> None:
        """Register a deposit pledge once: the same pledge sent again this turn is ignored."""
        if beneficiary not in ROLE_ORDER or beneficiary == actor:
            raise ValueError(f"{actor}: invalid pledge beneficiary {beneficiary!r}")
        if not isinstance(amount, int) or isinstance(amount, bool) or amount < 1:
            raise ValueError(f"{actor}: pledge amount must be positive")
        commitment_id = f"f4-pledge-{actor}-{beneficiary}-t{global_turn}"
        if any(c.commitment_id == commitment_id for c in state.pledges):
            return
        c = Commitment(
            commitment_id=commitment_id,
            kind="DEPOSIT_PLEDGE",
            obligor=actor,
            beneficiary=beneficiary,
            due_global_turn=global_turn + 2,
            amount=amount,
            status="PENDING",
        )
        state.pledges.append(c)
        events.append(
            {
                "type": "DEPOSIT_PLEDGE_ACCEPTED",
                "actor": actor,
                "amount": amount,
                "beneficiary": beneficiary,
                "audience": sorted({actor, beneficiary}),
            }
        )
