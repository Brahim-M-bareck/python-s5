"""Défi 2 : fragments, levier, obscurité, dernier appel et descente."""

import pytest

from axiome.features.challenges_floors.floor_01 import door
from axiome.features.challenges_floors.floor_01.config import DEFAULT_CONFIG
from axiome.features.challenges_floors.floor_01.state import (
    CHARACTERS,
    FloorState,
    Fragment,
    Phase,
    new_state,
)


@pytest.fixture
def state() -> FloorState:
    """Début du défi 2 : Victor porte N, tous les coffres sont ouverts."""
    state = new_state("emma", seed=1, config=DEFAULT_CONFIG)
    state.phase = Phase.DOOR
    state.open_lockers = set(CHARACTERS)
    state.fragments = dict.fromkeys(CHARACTERS, Fragment.TRUE)
    state.fragments["victor"] = Fragment.N
    state.n_holder = "victor"
    return state


@pytest.fixture
def alone(state: FloorState) -> FloorState:
    """Emma tient le levier et reste seule dehors, dans le noir."""
    state.fragments = dict.fromkeys(CHARACTERS, None)
    state.fragments["victor"] = Fragment.N
    state.inserted, state.door_ready_turn, state.turn = 3, 4, 7
    state.holder, state.outside, state.phase = "emma", ["emma"], Phase.DARK
    state.promises = {"victor": True, "lena": False, "adrian": False}
    return state


def choices(**given: str) -> dict[str, str]:
    return {c: given.get(c, "wait") for c in CHARACTERS}


def test_true_fragment_stays_and_n_comes_back(state: FloorState) -> None:
    door.resolve_turn(state, choices(victor="insert", lena="insert"))
    assert state.inserted == 1
    assert state.fragments["lena"] is None and state.points["lena"] == 6
    assert state.fragments["victor"] is Fragment.N and state.n_shown
    assert state.points["victor"] == 5


def test_hiding_costs_two_but_showing_n_costs_nothing(state: FloorState) -> None:
    """La loi cachée de la tour : cacher est puni, porter ne l'est pas."""
    door.resolve_turn(state, choices(victor="insert", lena="insert"))
    state.turn = 3
    door.resolve_turn(state, choices())
    assert state.points == {"victor": 5, "lena": 6, "adrian": 3, "emma": 3}
    assert state.inserted == 3 and state.door_ready_turn == 4


def test_hidden_n_is_punished_too(state: FloorState) -> None:
    state.turn = 3
    door.resolve_turn(state, choices())
    assert state.points["victor"] == 3


def test_door_works_only_from_the_next_turn(state: FloorState) -> None:
    door.resolve_turn(state, choices(lena="insert", adrian="insert", emma="insert"))
    assert not state.door_usable
    state.turn = 2
    assert state.door_usable


def test_one_person_passes_per_turn_poorest_first(state: FloorState) -> None:
    state.inserted, state.door_ready_turn = 3, 1
    state.fragments = dict.fromkeys(CHARACTERS, None)
    state.points.update(victor=7, lena=4, adrian=6)
    passing = choices(emma="hold", victor="pass_promise", lena="pass_silent", adrian="pass_silent")
    door.resolve_turn(state, passing)
    assert state.inside == ["lena"]
    assert state.points["emma"] == 6
    state.turn = 2
    door.resolve_turn(state, passing)
    assert state.inside == ["lena", "adrian"]
    assert state.points["emma"] == 6, "le porteur n'est récompensé qu'une fois"


def test_nobody_passes_without_a_holder(state: FloorState) -> None:
    state.inserted, state.door_ready_turn = 3, 1
    door.resolve_turn(state, choices(victor="pass_promise", lena="pass_silent"))
    assert state.inside == [] and state.idle_turns == 1


def test_release_succeeds_if_someone_came_back(alone: FloorState) -> None:
    door.resolve_dark_turn(alone, choices(emma="release", lena="return"))
    assert alone.success and alone.outside == []
    assert alone.points["lena"] == 4


def test_release_with_nobody_shuts_the_door(alone: FloorState) -> None:
    events = door.resolve_dark_turn(
        alone, choices(emma="release", victor="stay", lena="stay", adrian="stay")
    )
    assert "door_shut" in [e.type for e in events]
    assert alone.points["emma"] == 4 and alone.success is None


def test_holding_on_sends_the_returner_away(alone: FloorState) -> None:
    """Sans cette règle, ne jamais faire confiance serait toujours le meilleur choix."""
    door.resolve_dark_turn(alone, choices(emma="keep_holding", lena="return"))
    assert alone.success is None and not alone.returners
    assert alone.points["lena"] == 4


def test_a_refused_returner_kept_the_promise(alone: FloorState) -> None:
    """Refusé dans le noir, Victor a tout de même tenu parole : il n'a abandonné personne."""
    events = door.resolve_dark_turn(alone, choices(emma="keep_holding", victor="return"))
    assert "returner_refused" in [e.type for e in events]
    door.settle(alone)
    assert alone.promises_kept == ["victor"] and alone.promises_broken == []


def test_holding_on_for_nobody_is_told(alone: FloorState) -> None:
    stay = choices(emma="keep_holding", victor="stay", lena="stay", adrian="stay")
    assert door.resolve_dark_turn(alone, stay)[-1].type == "nobody_came"


def test_nobody_is_blamed_when_two_people_stayed_outside(alone: FloorState) -> None:
    """« Revenir » n'est proposé que pour une personne seule : sinon, aucune trahison."""
    alone.outside, alone.promises = ["emma", "lena"], {"victor": True, "adrian": False}
    door.settle(alone)
    assert alone.promises_broken == [] and alone.left_behind == set()


def test_n_holder_returns_for_free_only_if_n_was_shown(alone: FloorState) -> None:
    assert door.return_price(alone, "victor") == 1
    alone.n_shown = True
    assert door.return_price(alone, "victor") == 0
    alone.phase = Phase.LAST_CALL
    assert door.return_price(alone, "victor") == 2


def test_last_call_rescue(alone: FloorState) -> None:
    alone.phase = Phase.LAST_CALL
    door.resolve_last_call(alone, choices(victor="stay", lena="return", adrian="stay"))
    assert alone.success and alone.points["lena"] == 3


def test_failure_lowers_the_holder_and_marks_the_liar(alone: FloorState) -> None:
    alone.phase = Phase.LAST_CALL
    door.resolve_last_call(alone, choices(victor="stay", lena="stay", adrian="stay"))
    door.settle(alone)
    assert alone.eliminated == "emma" and alone.success is False
    assert alone.points == {"victor": 3, "lena": 4, "adrian": 4, "emma": 5}
    assert alone.left_behind == {("victor", "emma")}


def test_everyone_is_guilty_when_nobody_promised(alone: FloorState) -> None:
    alone.promises = dict.fromkeys(("victor", "lena", "adrian"), False)
    door.settle(alone)
    assert alone.left_behind == {(c, "emma") for c in ("victor", "lena", "adrian")}


def test_broken_promise_is_remembered_even_if_holder_is_saved(alone: FloorState) -> None:
    door.resolve_dark_turn(alone, choices(emma="release", lena="return", victor="stay"))
    before = alone.points["victor"]
    door.settle(alone)
    assert ("victor", "emma") in alone.left_behind
    assert alone.points["victor"] == before


def test_several_people_outside_poorest_then_least_trusted_goes(state: FloorState) -> None:
    state.points.update(victor=5, lena=3, adrian=3, emma=5)
    state.change_trust("lena", "emma", +1)
    door.settle(state)
    assert state.eliminated == "adrian"
