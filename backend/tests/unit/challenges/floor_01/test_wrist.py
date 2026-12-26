"""Défi 1 : codes, mensonges et coffres."""

import pytest

from axiome.features.challenges_floors.floor_01 import wrist
from axiome.features.challenges_floors.floor_01.config import DEFAULT_CONFIG
from axiome.features.challenges_floors.floor_01.state import CHARACTERS, FloorState, new_state


@pytest.fixture
def state() -> FloorState:
    return new_state("emma", seed=7, config=DEFAULT_CONFIG)


def turn(state: FloorState, **choices: str) -> list:
    return wrist.resolve_turn(state, {c: choices.get(c, "wait") for c in CHARACTERS})


@pytest.mark.parametrize("seed", range(50))
def test_bracelets_form_one_ring(seed: int) -> None:
    """On ne peut jamais échanger directement son code avec son propre donneur."""
    state = new_state("emma", seed, DEFAULT_CONFIG)
    who, visited = "victor", []
    for _ in CHARACTERS:
        visited.append(who)
        who = state.next_of[who]
    assert who == "victor"
    assert sorted(visited) == sorted(CHARACTERS)


def test_true_code_opens_the_locker(state: FloorState) -> None:
    owner = state.next_of["emma"]
    turn(state, emma="show")
    turn(state, **{owner: "try_code"})
    assert owner in state.open_lockers
    assert state.points[owner] == 6
    assert state.trust_between("emma", owner) == 1


def test_true_whisper_gives_trust_only_when_it_works(state: FloorState) -> None:
    owner = state.next_of["emma"]
    turn(state, emma="whisper_true")
    assert state.trust_between("emma", owner) == 0
    turn(state, **{owner: "try_code"})
    assert state.trust_between("emma", owner) == 1


def test_lie_pays_then_gets_exposed(state: FloorState) -> None:
    owner = state.next_of["emma"]
    turn(state, emma="whisper_false")
    turn(state, **{owner: "try_code"})
    assert owner not in state.open_lockers
    assert (state.points[owner], state.points["emma"]) == (4, 6)
    assert state.trust_between("emma", owner) == -2
    assert ("emma", owner) in state.lies


def test_code_cannot_be_tried_the_turn_it_is_given(state: FloorState) -> None:
    owner = state.next_of["emma"]
    assert "try_code" not in wrist.legal_actions(state, owner)
    turn(state, emma="show")
    assert "try_code" in wrist.legal_actions(state, owner)


def test_only_adrian_can_force(state: FloorState) -> None:
    assert [c for c in CHARACTERS if "force" in wrist.legal_actions(state, c)] == ["adrian"]
    turn(state, adrian="force")
    assert state.points["adrian"] == 6
    assert "force" not in wrist.legal_actions(state, "adrian")


def test_remaining_lockers_open_without_reward(state: FloorState) -> None:
    wrist.open_remaining_lockers(state)
    assert state.open_lockers == set(CHARACTERS)
    assert set(state.points.values()) == {5}


def test_whisper_between_others_hides_the_digits() -> None:
    """Le joueur voit deux silhouettes, jamais les chiffres."""
    for seed in range(20):
        state = new_state("emma", seed, DEFAULT_CONFIG)
        speaker = next(c for c in CHARACTERS if "emma" not in (c, state.next_of[c]))
        events = turn(state, **{speaker: "whisper_true"})
        assert events[0].type == "whisper"
        assert events[0].data == {}


def test_unheard_digits_stay_secret_when_the_code_is_tried() -> None:
    """Un code chuchoté entre deux autres reste caché, même quand il est essayé."""
    checked = 0
    for seed in range(20):
        state = new_state("emma", seed, DEFAULT_CONFIG)
        speaker = next(c for c in CHARACTERS if "emma" not in (c, state.next_of[c]))
        for action in ("whisper_true", "whisper_false"):
            state.spoken.clear()
            turn(state, **{speaker: action})
            events = turn(state, **{state.next_of[speaker]: "try_code"})
            assert events[0].type in ("locker_opened", "code_failed")
            assert "digits" not in events[0].data
            checked += 1
            state.open_lockers.clear()
    assert checked


def test_code_for_an_open_locker_is_announced_as_useless(state: FloorState) -> None:
    owner = state.next_of["emma"]
    state.open_lockers.add(owner)
    events = turn(state, emma="show")
    assert events[0].data["useless"] and owner not in state.received
    assert events[1].text != "Voilà ton code. Je n'attends rien en échange."
