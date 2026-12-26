"""Caractère des quatre personnages : un test par comportement décrit dans le scénario."""

import pytest

from axiome.features.challenges_floors.floor_01 import agents
from axiome.features.challenges_floors.floor_01.config import DEFAULT_CONFIG
from axiome.features.challenges_floors.floor_01.state import (
    CHARACTERS,
    Code,
    FloorState,
    Fragment,
    Phase,
    new_state,
)


@pytest.fixture
def lockers() -> FloorState:
    """Début du défi 1."""
    return new_state("emma", seed=3, config=DEFAULT_CONFIG)


@pytest.fixture
def door() -> FloorState:
    """Défi 2, porte prête, tout le monde encore dehors et sans fragment."""
    state = new_state("emma", seed=3, config=DEFAULT_CONFIG)
    state.phase, state.turn = Phase.DOOR, 4
    state.open_lockers = set(CHARACTERS)
    state.fragments = dict.fromkeys(CHARACTERS, None)
    state.inserted, state.door_ready_turn = 3, 4
    return state


def left_alone(state: FloorState, holder: str, phase: Phase) -> FloorState:
    """`holder` tient le levier, les trois autres sont à l'abri."""
    state.holder, state.outside, state.phase = holder, [holder], phase
    state.door_open = True
    return state


# ---------------------------------------------------------------- Le poignet


def test_victor_lies_late_if_his_locker_is_still_closed(lockers: FloorState) -> None:
    assert agents.choose_wrist_action(lockers, "victor") == "wait"
    lockers.turn = 3
    assert agents.choose_wrist_action(lockers, "victor") == "whisper_false"


def test_victor_tells_the_truth_once_served(lockers: FloorState) -> None:
    lockers.open_lockers.add("victor")
    assert agents.choose_wrist_action(lockers, "victor") == "whisper_true"


def test_lena_refuses_a_whisper_from_a_known_liar(lockers: FloorState) -> None:
    lockers.received["lena"] = Code("1234", "victor", is_true=True, is_public=False)
    assert agents.choose_wrist_action(lockers, "lena") == "try_code"
    lockers.lies.add(("victor", "emma"))
    assert agents.choose_wrist_action(lockers, "lena") != "try_code"


def test_lena_believes_what_she_sees_even_from_a_liar(lockers: FloorState) -> None:
    lockers.lies.add(("victor", "emma"))
    lockers.received["lena"] = Code("1234", "victor", is_true=True, is_public=True)
    assert agents.choose_wrist_action(lockers, "lena") == "try_code"


def test_adrian_breaks_his_locker_rather_than_owe_anything(lockers: FloorState) -> None:
    lockers.received["adrian"] = Code("1234", "emma", is_true=True, is_public=True)
    assert agents.choose_wrist_action(lockers, "adrian") == "force"


def test_emma_shows_her_wrist_at_once(lockers: FloorState) -> None:
    assert agents.choose_wrist_action(lockers, "emma") == "show"


# ---------------------------------------------------------------- La porte


def test_victor_hides_n_until_the_last_moment(door: FloorState) -> None:
    door.fragments["victor"], door.turn = Fragment.N, 1
    assert agents.choose_door_action(door, "victor") == "inspect"
    door.known_fragments.add("victor")
    assert agents.choose_door_action(door, "victor") == "wait"
    door.turn = 3
    assert agents.choose_door_action(door, "victor") == "insert"


def test_emma_takes_the_lever_after_one_empty_turn(door: FloorState) -> None:
    assert agents.choose_door_action(door, "emma") == "pass_promise"
    door.idle_turns = 1
    assert agents.choose_door_action(door, "emma") == "hold"


def test_the_poorest_takes_the_lever_after_two_empty_turns(door: FloorState) -> None:
    door.outside.remove("emma")
    door.idle_turns, door.points["adrian"] = 2, 1
    assert agents.choose_door_action(door, "adrian") == "hold"
    assert agents.choose_door_action(door, "victor") == "pass_promise"


def test_victor_promises_and_never_comes_back(door: FloorState) -> None:
    door.holder = "emma"
    assert agents.choose_door_action(door, "victor") == "pass_promise"
    door.change_trust("victor", "emma", +1)  # le maximum possible à cet étage
    for phase in (Phase.DARK, Phase.DOOR, Phase.LAST_CALL):
        left_alone(door, "emma", phase)
        assert agents.choose_door_action(door, "victor") != "return"


def test_adrian_leaves_in_silence(door: FloorState) -> None:
    door.holder = "emma"
    assert agents.choose_door_action(door, "adrian") == "pass_silent"


def test_adrian_returns_only_in_the_dark_for_who_showed_him_their_wrist(door: FloorState) -> None:
    left_alone(door, "emma", Phase.DARK)
    assert agents.choose_door_action(door, "adrian") == "stay"
    door.showed.add(("emma", "adrian"))
    assert agents.choose_door_action(door, "adrian") == "return"
    door.phase = Phase.LAST_CALL
    assert agents.choose_door_action(door, "adrian") == "stay"


def test_adrian_returns_for_who_held_when_everyone_shied_away(door: FloorState) -> None:
    left_alone(door, "emma", Phase.DARK)
    door.idle_before_hold = 3
    assert agents.choose_door_action(door, "adrian") == "return"


def test_lena_returns_in_the_light_if_three_conditions_hold(door: FloorState) -> None:
    """Confiance, assez de points, et aucun mensonge : il manque une condition, elle reste."""
    left_alone(door, "emma", Phase.DOOR)
    door.points["lena"] = 7
    door.change_trust("lena", "emma", +1)
    assert agents.choose_door_action(door, "lena") == "return"

    door.phase = Phase.DARK
    assert agents.choose_door_action(door, "lena") == "stay", "elle a besoin de voir"
    door.phase = Phase.LAST_CALL
    door.points["lena"] = 6
    assert agents.choose_door_action(door, "lena") == "stay", "trop pauvre"
    door.points["lena"] = 7
    door.lies.add(("emma", "lena"))
    assert agents.choose_door_action(door, "lena") == "stay", "on lui a menti"


def test_lena_promises_only_what_she_will_do(door: FloorState) -> None:
    door.holder = "emma"
    assert agents.choose_door_action(door, "lena") == "pass_silent"
    door.points["lena"] = 7
    door.change_trust("lena", "emma", +1)
    assert agents.choose_door_action(door, "lena") == "pass_promise"


def test_emma_keeps_her_word_for_someone_she_trusts(door: FloorState) -> None:
    left_alone(door, "adrian", Phase.DARK)
    assert agents.choose_door_action(door, "emma") == "stay"
    door.change_trust("emma", "adrian", +1)
    assert agents.choose_door_action(door, "emma") == "return"


def test_a_holder_lets_go_only_after_a_believable_promise(door: FloorState) -> None:
    left_alone(door, "adrian", Phase.DARK)
    door.promises = {"victor": False, "lena": False, "emma": False}
    assert agents.choose_door_action(door, "adrian") == "keep_holding"
    door.promises["emma"] = True
    assert agents.choose_door_action(door, "adrian") == "release"
    door.change_trust("adrian", "emma", -1)
    assert agents.choose_door_action(door, "adrian") == "keep_holding"
