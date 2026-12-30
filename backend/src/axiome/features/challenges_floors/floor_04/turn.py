"""One floor-4 turn: every agent picks an action, everyone moves, then the market rules.

`decide` turns deterministic agent actions into final ones (possibly LLM proposals that passed
`validate_action`). The first turn places everyone on the market seats.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from ..common.social.agents import DeterministicAgents
from ..common.social.models import spawn_tile
from ..common.social.movement import apply_movement
from ..common.social.table import SocialTable, active_roles
from .rules import MARKET, Floor4Handler, Floor4State

LLM_INSTRUCTION = (
    "Tu es un concurrent indépendant au quatrième étage. Propose une seule action, en JSON "
    "uniquement, parmi : "
    '{"action":"buy","item_id":'
    '"energy_cell|repair_kit|confidential_document|protection_token","amount":1}, '
    '{"action":"deposit_energy","amount":1}, {"action":"use_repair_kit","amount":1}, '
    '{"action":"pledge_deposit","amount":1,"beneficiary":"<role>"}, {"action":"wait"}.'
)
WAIT = {"action": "wait"}

Decide = Callable[[dict[str, dict]], dict[str, dict]]


@dataclass(frozen=True)
class MarketView:
    """Public market facts an agent policy may read."""

    deposited: int
    required: int
    stock: dict[str, int]
    pledges_by: dict[str, int] = field(default_factory=dict)


def llm_context(state: Floor4State, max_turns: int) -> dict:
    return {
        "etage": 4,
        "tour": state.turn + 1,
        "max_tours": max_turns,
        "depose": state.deposited,
        "requis": state.required_cells,
        "stock": dict(state.stock),
        "prix": {k: v["price"] for k, v in MARKET.items()},
    }


def validate_action(table: SocialTable, state: Floor4State, actor: str, parsed) -> dict | None:
    """Accept a proposed action only if it is legal for `actor` right now."""
    if not isinstance(parsed, dict):
        return None
    kind = parsed.get("action")
    me = table.chars[actor]
    if kind == "wait":
        return dict(WAIT)
    if kind == "buy" and parsed.get("item_id") in MARKET:
        item_id = parsed["item_id"]
        amount = parsed.get("amount", 1)
        price = MARKET[item_id]["price"]
        if (
            isinstance(amount, int)
            and 1 <= amount <= 3
            and state.stock.get(item_id, 0) >= amount
            and me.credits >= price * amount
        ):
            return {"action": "buy", "item_id": item_id, "amount": amount}
    if kind == "deposit_energy":
        amount = parsed.get("amount", 0)
        if isinstance(amount, int) and 1 <= amount <= me.energy_cells.get(actor, 0):
            return {"action": "deposit_energy", "amount": amount}
    if kind == "use_repair_kit" and me.inventory.get("repair_kit", 0) >= 1:
        return {"action": "use_repair_kit", "amount": 1}
    if kind == "pledge_deposit":
        beneficiary = parsed.get("beneficiary")
        amount = parsed.get("amount", 0)
        if (
            beneficiary in table.chars
            and beneficiary != actor
            and isinstance(amount, int)
            and amount >= 1
        ):
            return {"action": "pledge_deposit", "amount": amount, "beneficiary": beneficiary}
    return None


def play_turn(
    table: SocialTable,
    state: Floor4State,
    handler: Floor4Handler,
    agents: DeterministicAgents,
    decide: Decide,
    *,
    human_actions: list[dict] | None = None,
    human_destination=None,
) -> dict:
    if state.finished:
        raise ValueError("floor 4 already finished")
    player = table.player_role
    active = active_roles(table)
    view = MarketView(
        deposited=state.deposited,
        required=state.required_cells,
        stock=dict(state.stock),
        pledges_by={c.obligor: c.amount for c in state.pledges if c.status == "PENDING"},
    )
    deterministic = {
        role: agents.floor4_action(role, state.turn + 1, view, table.chars, table.memories[role])
        for role in active
        if role != player
    }
    actions: dict[str, list[dict]] = {player: list(human_actions or [dict(WAIT)])}
    actions.update({role: [action] for role, action in decide(deterministic).items()})

    if state.turn == 0:
        for role in active:
            table.chars[role].pos = spawn_tile(role, 4)
        table.events.append({"type": "FLOOR4_ENTRY", "audience": sorted(active)})

    for role in active:
        if role == player:
            destination = human_destination
        else:
            action = actions[role][0] if actions.get(role) else dict(WAIT)
            destination = agents.floor4_destination(role, action, table.chars, table.memories[role])
        apply_movement(table.chars, role, destination, table.events, active)

    result = handler.apply_turn(
        state,
        table.chars,
        table.memories,
        actions,
        table.public_facts,
        table.global_turn,
        table.events,
    )
    table.global_turn += 1
    return result
