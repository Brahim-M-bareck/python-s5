"""One floor-3 turn: every agent chooses, agents may pledge, everyone moves, then the rules.

`decide` turns the deterministic agent choices into final ones. The session passes a function
that may ask an LLM and validate its answer; the rules never see where a choice came from.
"""

from __future__ import annotations

from collections.abc import Callable

from ..common.social.agents import DeterministicAgents
from ..common.social.movement import apply_movement
from ..common.social.table import SocialTable, active_roles
from .rules import ABSTAIN, COOPERATE, KEEP, Floor3Handler, Floor3State

CHOICES = [COOPERATE, KEEP, ABSTAIN]
LLM_INSTRUCTION = (
    "Tu es un concurrent indépendant qui joue pour gagner seul, pas le membre d'une équipe. "
    "Évalue ta mémoire, tes ressources et les trahisons des autres avant de choisir "
    "cooperate, keep_reward ou abstain."
)

Decide = Callable[[dict[str, str]], dict[str, str]]


def llm_context(state: Floor3State, max_turns: int) -> dict:
    """Floor facts added to an agent's private observation."""
    return {
        "etage": 3,
        "tours_restants": max(0, max_turns - state.turn),
        "engagements_publics": [
            {"de": c.obligor, "pour": c.beneficiary}
            for c in state.pledges
            if c.status == "PENDING"
        ],
    }


def player_pledges(raw, player: str, active: list[str]) -> list[dict]:
    """Keep only well-formed pledges by the player toward another active character."""
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError("pledges must be a list")
    pledges = []
    for item in raw:
        beneficiary = item.get("beneficiary") if isinstance(item, dict) else None
        if beneficiary not in active or beneficiary == player:
            raise ValueError(f"invalid pledge beneficiary {beneficiary!r}")
        pledges.append({"obligor": player, "beneficiary": beneficiary})
    return pledges


def play_turn(
    table: SocialTable,
    state: Floor3State,
    handler: Floor3Handler,
    agents: DeterministicAgents,
    decide: Decide,
    *,
    human_choice: str,
    human_pledges: list[dict] | None = None,
    human_destination=None,
    puzzle_guess=None,
) -> dict:
    if state.finished:
        raise ValueError("floor 3 already finished; use its result to enter floor 4")
    player = table.player_role
    active = active_roles(table)
    max_turns = handler.config.max_turns
    pledged = {p.obligor: COOPERATE for p in state.pledges if p.status == "PENDING"}

    deterministic = {
        role: agents.floor3_choice(
            role, state.turn + 1, max_turns, active, pledged, table.memories[role]
        )
        for role in active
        if role != player
    }
    choices = {player: human_choice, **decide(deterministic)}

    # The player may only commit themselves (an obligor sent by the client is never trusted);
    # agents pledge only when their own strategy approves it.
    pledges = player_pledges(human_pledges, player, active)
    for role in active:
        if role != player and agents.should_pledge_floor3(
            role, state.turn + 1, max_turns, table.memories[role], human_choice
        ):
            pledges.append({"obligor": role, "beneficiary": player})

    for role in active:
        destination = (
            human_destination
            if role == player
            else agents.floor3_destination(
                role, choices[role], table.chars, table.memories[role], state.turn + 1
            )
        )
        apply_movement(table.chars, role, destination, table.events, active)

    result = handler.apply_turn(
        state,
        table.chars,
        table.memories,
        choices,
        pledges,
        table.global_turn,
        table.events,
        guess=puzzle_guess,
        solver_actor=player,
        player_actor=player,
    )
    table.global_turn += 1
    return result
