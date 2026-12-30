"""F03 — floor 3 follows D03 A with the definitions ratified on 2026-12-30 (§5.2)."""

import pytest

from axiome.features.challenges_floors.common.social.models import (
    ROLE_ORDER,
    AgentMemory,
    CharacterState,
)
from axiome.features.challenges_floors.floor_03.rules import (
    ABSTAIN,
    COOPERATE,
    KEEP,
    Floor3Handler,
    Floor3State,
)

PLAYERS = {1: ROLE_ORDER[:1], 2: ROLE_ORDER[:2], 3: ROLE_ORDER[:3], 4: ROLE_ORDER}


def table(active):
    chars = {r: CharacterState(id=r, eliminated=r not in active) for r in ROLE_ORDER}
    return chars, {r: AgentMemory() for r in ROLE_ORDER}, Floor3State(), []


def play(handler, state, chars, memories, events, choices, pledges=(), turn=0):
    return handler.apply_turn(state, chars, memories, choices, list(pledges), turn, events)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_threshold_is_min_two_active_and_opens_the_door(n):
    handler = Floor3Handler()
    chars, memories, state, events = table(PLAYERS[n])
    cooperators = PLAYERS[n][: min(2, n)]
    choices = {r: COOPERATE if r in cooperators else KEEP for r in PLAYERS[n]}
    result = play(handler, state, chars, memories, events, choices)
    assert result["status"] == "success" and result["via"] == "cooperation"
    assert state.finished and state.success and state.eliminated_id is None


@pytest.mark.parametrize("n", [2, 3, 4])
def test_isolated_cooperation_never_opens_and_eliminates_nobody_before_turn_five(n):
    handler = Floor3Handler()
    chars, memories, state, events = table(PLAYERS[n])
    for turn in range(4):
        choices = {r: ABSTAIN for r in PLAYERS[n]} | {PLAYERS[n][0]: COOPERATE}
        assert play(handler, state, chars, memories, events, choices, turn=turn)["status"] == (
            "ongoing"
        )
    assert not any(chars[r].eliminated for r in PLAYERS[n])


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_expiration_eliminates_exactly_the_fewest_points(n):
    handler = Floor3Handler()
    chars, memories, state, events = table(PLAYERS[n])
    loner = PLAYERS[n][0]
    result = None
    for turn in range(5):
        # Only the first role cooperates (isolated), so it holds the most points.
        choices = {r: KEEP for r in PLAYERS[n]}
        if n > 1:
            choices[loner] = COOPERATE
        result = play(handler, state, chars, memories, events, choices, turn=turn)
    assert result["status"] == "failure_expired"
    eliminated = [r for r in PLAYERS[n] if chars[r].eliminated]
    assert eliminated == [result["eliminated_id"]]
    if n > 1:
        assert loner not in eliminated
        # Everyone else has 0 points and equal INT/CR: the LAST role in order goes.
        assert eliminated == [PLAYERS[n][-1]]
    # No collective integrity penalty (rejected with the 25-INT proposal).
    assert all(chars[r].integrity == 100 for r in PLAYERS[n])
    assert any(e["type"] == "FLOOR3_EXPIRED" for e in events)


def test_ties_break_on_integrity_then_credits_then_role_order():
    handler = Floor3Handler()
    chars, memories, state, events = table(ROLE_ORDER)
    chars["lena"].integrity = 80  # lowest INT among the tied
    chars["adrian"].credits = 1
    for turn in range(5):
        play(handler, state, chars, memories, events, {r: ABSTAIN for r in ROLE_ORDER}, turn=turn)
    assert state.eliminated_id == "lena"

    chars, memories, state, events = table(ROLE_ORDER)
    chars["adrian"].credits = 1  # equal INT: fewest credits goes
    for turn in range(5):
        play(handler, state, chars, memories, events, {r: ABSTAIN for r in ROLE_ORDER}, turn=turn)
    assert state.eliminated_id == "adrian"


def test_success_on_the_fifth_turn_wins_over_expiration():
    handler = Floor3Handler()
    chars, memories, state, events = table(ROLE_ORDER)
    for turn in range(4):
        play(handler, state, chars, memories, events, {r: ABSTAIN for r in ROLE_ORDER}, turn=turn)
    choices = {r: ABSTAIN for r in ROLE_ORDER} | {"victor": COOPERATE, "emma": COOPERATE}
    result = play(handler, state, chars, memories, events, choices, turn=4)
    assert result["status"] == "success"
    assert not any(c.eliminated for c in chars.values())


def test_pending_pledges_are_cancelled_without_penalty_when_the_floor_resolves():
    handler = Floor3Handler()
    chars, memories, state, events = table(ROLE_ORDER)
    pledge = [{"obligor": "adrian", "beneficiary": "victor"}]
    choices = {r: ABSTAIN for r in ROLE_ORDER} | {"victor": COOPERATE, "lena": COOPERATE}
    play(handler, state, chars, memories, events, choices, pledges=pledge)
    assert [c.status for c in state.pledges] == ["CANCELLED"]
    assert chars["victor"].relation_to("adrian").trust == 50  # no betrayal effect
    assert memories["victor"].betrayed_by == {}
    cancelled = [e for e in events if e["type"] == "COMMITMENT_CANCELLED"]
    assert cancelled and cancelled[0]["audience"] == ["adrian", "victor"]


def test_votes_stay_hidden_until_resolution():
    handler = Floor3Handler()
    chars, memories, state, events = table(ROLE_ORDER)
    play(handler, state, chars, memories, events, {r: ABSTAIN for r in ROLE_ORDER})
    hidden = Floor3Handler.public_projection(state, list(ROLE_ORDER), player_role="victor")
    assert hidden["votes"] == {} and not hidden["choices_revealed"]
