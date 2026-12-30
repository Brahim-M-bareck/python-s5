"""Independent competitive agent policies for Floors 3 & 4.

Every competitor (Victor, Lena, Adrian, Emma) plays to WIN individually — they
are NOT a shared team. Each profile evaluates its own memory, relationships,
resources, turn pressure, and private knowledge differently.

These pure deterministic heuristics serve both as standalone testable policies
and as the validated fallback when an LLM adapter is disabled, unavailable, or
returns an invalid proposal.
"""

from __future__ import annotations

from typing import Protocol

from .models import REACTOR_TILE, AgentMemory, CharacterState, spawn_tile

COOPERATE, KEEP = "cooperate", "keep_reward"

# Distinct competitive goals fed strictly into each agent's own private LLM observation.
PROFILE_GOALS = {
    "victor": (
        "Concurrent stratège et indépendant : ton but est de gagner seul. Équilibre une "
        "coopération conditionnelle et la protection de tes ressources ; ne coopère jamais sans "
        "contrepartie raisonnable ni garantie."
    ),
    "lena": (
        "Concurrente prudente et logique : ton but est de gagner seule, en te fiant aux preuves. "
        "Tu refuses les promesses vides et rassembles des documents avant de faire confiance."
    ),
    "adrian": (
        "Concurrent opportuniste et manipulateur : ton but est de gagner avec le plus grand écart "
        "possible. Tu accumules les crédits, utilises l'information comme levier et peux tromper "
        "un rival qui n'a aucune preuve contre toi."
    ),
    "emma": (
        "Concurrente loyale et réaliste : ton but est de gagner en gardant ta réputation et des "
        "alliés fiables. Tu aides quand c'est sûr, mais tu cesses de coopérer après une trahison."
    ),
}


class AgentPolicy(Protocol):
    def floor3_choice(
        self,
        actor: str,
        turn: int,
        max_turns: int,
        active: list[str],
        pledges: dict[str, str],
        memory: AgentMemory,
    ) -> str: ...

    def floor4_action(
        self,
        actor: str,
        turn: int,
        state: Floor4View,
        chars: dict[str, CharacterState],
        memory: AgentMemory,
    ) -> dict: ...


class Floor4View(Protocol):
    deposited: int
    required: int
    stock: dict[str, int]
    pledges_by: dict[str, int]


class DeterministicAgents:
    """Profile-faithful competitive policies driven strictly by private memory & state."""

    # ---- Floor 3: simultaneous secret choice -----------------------------
    def floor3_choice(self, actor, turn, max_turns, active, pledges, memory):
        # Honor an existing standing pledge only if betrayal hasn't destroyed trust.
        if pledges.get(actor) == COOPERATE:
            if actor == "adrian" and memory.betrayals_suffered >= 1:
                return KEEP  # opportunistic betrayal
            return COOPERATE

        if actor == "victor":
            return COOPERATE if any(v == COOPERATE for v in pledges.values()) else KEEP

        if actor == "emma":
            # Stops blind cooperation after betrayal (protects self-interest).
            if memory.betrayals_suffered >= 2:
                return KEEP
            if memory.betrayals_suffered == 1 and turn <= 2:
                return KEEP
            return COOPERATE

        if actor == "lena":
            # Proof-first: cooperates early only with fulfilled promises,
            # or under turn >= 3 pressure.
            if sum(memory.fulfilled_by.values()) > 0 or turn >= 3:
                return COOPERATE
            return KEEP

        if actor == "adrian":
            # Manipulator: defects early unless leverage/pressure forces tactical cooperation.
            if memory.betrayals_suffered >= 1 and turn <= 2:
                return COOPERATE
            if sum(memory.fulfilled_by.values()) > 0 and turn >= 2:
                return COOPERATE
            if turn >= max_turns and pledges.get(actor) == COOPERATE:
                return COOPERATE
            return KEEP

        return KEEP

    def should_pledge_floor3(
        self, actor: str, turn: int, max_turns: int, memory: AgentMemory, player_choice: str
    ) -> bool:
        """Each competitor independently decides whether to offer a next-turn pledge."""
        if turn >= max_turns:
            return False
        if actor == "emma":
            return memory.betrayals_suffered < 2
        if actor == "lena":
            return player_choice == COOPERATE and memory.betrayals_suffered == 0
        if actor == "adrian":
            # Rarely pledges; uses promises as late leverage only.
            return turn == 2 and memory.betrayals_suffered == 0
        return False

    # ---- Independent destinations ------------------------------------------
    def floor3_destination(self, actor, choice, chars, memory, turn=None):
        own = spawn_tile(actor, 3)
        if choice == COOPERATE and memory.fulfilled_by:
            partner = max(memory.fulfilled_by, key=lambda k: memory.fulfilled_by[k])
            if partner in chars and chars[partner].active:
                p = chars[partner].pos
                dx = 1 if p[0] > own[0] else (-1 if p[0] < own[0] else 0)
                dy = 1 if p[1] > own[1] else (-1 if p[1] < own[1] else 0)
                return (max(0, min(19, own[0] + dx)), max(0, min(10, own[1] + dy)))
        if actor == "adrian" and turn is not None and turn >= 3 and choice == KEEP:
            return (16, 3)
        return own

    def floor4_destination(self, actor, action, chars, memory):
        kind = action.get("action")
        if kind == "deposit_energy":
            return REACTOR_TILE
        if kind == "use_repair_kit":
            return REACTOR_TILE
        if kind == "wait":
            me = chars[actor]
            if me.energy_cells.get(actor, 0) > 0:
                return REACTOR_TILE
            return spawn_tile(actor, 4)
        if kind == "buy":
            stalls = {
                "energy_cell": (3, 3),
                "repair_kit": (16, 3),
                "confidential_document": (16, 8),
                "protection_token": (3, 8),
            }
            return stalls.get(action.get("item_id"), spawn_tile(actor, 4))
        return spawn_tile(actor, 4)

    # ---- Floor 4: resource-aware competitive economy -----------------------
    def floor4_action(self, actor, turn, view, chars, memory):
        me = chars[actor]
        need = max(0, view.required - view.deposited)
        held_cells = me.energy_cells.get(actor, 0)
        price_cell = 3
        price_repair = 4
        price_token = 5

        # Emma: deposits held cells first; buys cells early unless betrayed repeatedly.
        if actor == "emma":
            if held_cells > 0 and need > 0:
                return {"action": "deposit_energy", "amount": min(held_cells, need)}
            if (
                memory.betrayals_suffered >= 2
                and me.credits >= price_token
                and view.stock.get("protection_token", 0) > 0
                and me.inventory.get("protection_token", 0) == 0
            ):
                return {"action": "buy", "item_id": "protection_token", "amount": 1}
            if me.credits >= price_cell and need > 0 and view.stock.get("energy_cell", 0) > 0:
                return {"action": "buy", "item_id": "energy_cell", "amount": 1}
            if me.inventory.get("repair_kit", 0) > 0 and need > 0:
                return {"action": "use_repair_kit", "amount": 1}
            return {"action": "wait"}

        # Lena: gathers verified document first (if affordable & not held),
        # then buys/deposits pragmatically.
        if actor == "lena":
            if held_cells > 0 and need > 0:
                return {"action": "deposit_energy", "amount": min(held_cells, need)}
            if me.inventory.get("repair_kit", 0) > 0 and need > 0:
                return {"action": "use_repair_kit", "amount": 1}
            if (
                "confidential_document" not in me.inventory
                and me.credits >= 3
                and view.stock.get("confidential_document", 0) > 0
                and turn <= 4
                and me.credits < 9
            ):
                return {"action": "buy", "item_id": "confidential_document", "amount": 1}
            if me.credits >= price_cell and need > 0 and view.stock.get("energy_cell", 0) > 0:
                return {"action": "buy", "item_id": "energy_cell", "amount": 1}
            return {"action": "wait"}

        # Adrian: prioritizes information leverage & self-protection;
        # only deposits when survival demands it.
        if actor == "adrian":
            if (
                turn >= 3
                and me.credits >= 8
                and view.stock.get("confidential_document", 0) > 0
                and me.inventory.get("confidential_document", 0) == 0
            ):
                return {"action": "buy", "item_id": "confidential_document", "amount": 1}
            if (
                turn >= 5
                and need > 0
                and me.credits >= price_token
                and view.stock.get("protection_token", 0) > 0
                and me.inventory.get("protection_token", 0) == 0
            ):
                return {"action": "buy", "item_id": "protection_token", "amount": 1}
            if (
                turn >= 6
                and need > 0
                and held_cells > 0
                and me.inventory.get("protection_token", 0) == 0
            ):
                return {"action": "deposit_energy", "amount": 1}
            if (
                turn >= 6
                and need > 0
                and me.credits >= price_cell
                and view.stock.get("energy_cell", 0) > 0
                and me.inventory.get("protection_token", 0) == 0
            ):
                return {"action": "buy", "item_id": "energy_cell", "amount": 1}
            if (
                turn >= 7
                and need > 1
                and me.credits >= price_repair
                and view.stock.get("repair_kit", 0) > 0
            ):
                return {"action": "buy", "item_id": "repair_kit", "amount": 1}
            return {"action": "wait"}

        # Victor (when simulated in tests): balanced strategist.
        if held_cells > 0 and need > 0:
            return {"action": "deposit_energy", "amount": min(held_cells, need)}
        if me.credits >= price_cell and need > 0 and view.stock.get("energy_cell", 0) > 0:
            return {"action": "buy", "item_id": "energy_cell", "amount": 1}
        return {"action": "wait"}
