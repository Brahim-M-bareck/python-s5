"""F05 (TEST-PLAN) : fenêtre d'activation 1 tour, solo 3 ; partition 1–4 survivants."""

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_05 import rules
from axiome.features.challenges_floors.floor_05.state import partition

from .helpers import SURVIVOR_SETS, carry, cooperative_action, game

ALL = [(n, s) for n, sets in SURVIVOR_SETS.items() for s in sets]


@pytest.mark.parametrize(
    ("survivors", "sizes"),
    [
        (("victor", "lena", "adrian", "emma"), (2, 2)),
        (("victor", "lena", "emma"), (2, 1)),
        (("lena", "emma"), (1, 1)),
        (("adrian",), (1, 0)),
    ],
)
def test_partition_alternates_in_stable_role_order(survivors, sizes):
    zones = partition(list(survivors))
    assert (list(zones.values()).count("A"), list(zones.values()).count("B")) == sizes
    assert zones[survivors[0]] == "A"


@pytest.mark.parametrize(("n", "survivors"), ALL)
def test_good_faith_player_gets_out_for_every_survivor_count(n, survivors):
    for player in survivors:
        g = game(player, survivors)
        while not g.finished:
            g.play(cooperative_action(g))
        assert g.state.success, (player, survivors, g.state.lit)
        a, b = g.state.lit["console_a"], g.state.lit["console_b"]
        assert abs(a - b) <= (3 if n == 1 else 1)
        assert all(g.state.members[w].integrity == 100 for w in survivors)


def test_window_is_one_turn_with_a_group_and_three_alone():
    assert game("emma").state.window == 1
    assert game("emma", ("emma",)).state.window == 3


def test_consoles_two_turns_apart_do_not_open_the_exit():
    g = game("victor")
    g.state.lit = {"console_a": 2, "console_b": 4}
    assert not rules.succeeded(g.state)
    g.state.lit["console_a"] = 3
    assert rules.succeeded(g.state)


def test_solo_window_accepts_three_turns_but_not_four():
    g = game("lena", ("lena",))
    g.state.lit = {"console_a": 1, "console_b": 4}
    assert rules.succeeded(g.state)
    g.state.lit["console_b"] = 5
    assert not rules.succeeded(g.state)


def test_reactivation_refreshes_the_turn():
    g = game("lena", ("lena",))
    g.play("inspect_zone:A")  # lit le code de la console B
    g.play("inspect_zone:B")  # lit le code de la console A
    g.play("activate:console_a:ALPHA-7")  # tour 3
    for _ in range(3):
        g.play("wait")  # tours 4..6
    g.play("activate:console_a:ALPHA-7")  # tour 7 : rafraîchi
    assert g.state.lit["console_a"] == 7
    g.play("activate:console_b:BETA-4")  # tour 8
    assert g.state.success


def test_action_on_the_last_turn_still_counts():
    g = game("adrian", ("adrian",))
    g.play("inspect_zone:A")
    g.play("inspect_zone:B")
    g.play("activate:console_b:BETA-4")  # tour 3, hors fenêtre du dernier tour
    while g.state.turn < 9:
        g.play("wait")
    g.play("activate:console_a:ALPHA-7")  # tour 9
    g.play("activate:console_b:BETA-4")  # tour 10, dernier tour
    assert g.state.success and g.state.turn == 10
    assert g.state.members["adrian"].integrity == 100


@pytest.mark.parametrize(("n", "survivors"), ALL)
def test_timeout_costs_every_survivor_25_and_opens_the_emergency_exit(n, survivors):
    player = survivors[-1]
    g = game(player, survivors)
    g.state.config = type(g.state.config)(max_turns=1)  # personne n'a le temps d'allumer
    g.play("wait")
    assert g.finished and g.state.success is False and g.state.emergency_exit
    for who in survivors:
        assert g.state.members[who].integrity == 75
    eliminated = [w for w in ("victor", "lena", "adrian", "emma") if w not in survivors]
    for who in eliminated:
        assert g.state.members[who].integrity == 100  # les absents ne paient pas


def test_timeout_at_zero_integrity_eliminates_including_the_player():
    g = game("emma", integrity=20)
    g.state.config = type(g.state.config)(max_turns=1)
    g.play("wait")
    assert g.player_eliminated
    assert set(g.state.eliminated_here) == {"victor", "lena", "adrian", "emma"}


def test_missing_resource_a_code_cannot_be_tried_before_it_is_known():
    g = game("lena")  # zone B, avec Emma
    assert not [o.id for o in g.options() if o.id.startswith("activate")]
    with pytest.raises(IllegalAction):
        g.play("activate:console_b:BETA-4")


def test_a_code_received_is_usable_only_next_turn():
    g = game("lena")
    g.play("inspect")  # tour 1 : Victor et Adrian lisent aussi en zone A
    g.play("radio_true")  # tour 2 : Adrian transmet, Lena transmet
    codes = [r.code for r in g.state.inbox["lena"]]
    assert codes, "la zone A a transmis pendant le tour 2"
    assert any(o.id.startswith("activate:console_b") for o in g.options())


def test_refused_action_changes_nothing():
    g = game("victor")
    before = (g.state.version, g.state.turn, dict(g.state.lit))
    for bad in ("radio_true", "activate:console_a:ALPHA-7", "inspect_zone:A", "fly", "x" * 41):
        with pytest.raises(IllegalAction):
            g.play(bad)
    with pytest.raises(IllegalAction):
        g.play({"kind": "talk"})  # type: ignore[arg-type]
    assert (g.state.version, g.state.turn, dict(g.state.lit)) == before


def test_false_code_is_refused_and_the_liar_is_discovered_by_the_victim():
    g = game("victor")  # zone A avec Adrian ; Victor le joueur ment à Lena et Emma
    g.play("inspect")
    g.play("radio_false")
    while not g.finished:
        g.play(cooperative_action(g))
    assert ("victor", "lena") in g.state.lies or ("victor", "emma") in g.state.lies
    assert g.state.success  # Adrian a transmis le vrai code : la zone B s'en sort


def test_victor_agent_lies_without_an_ally_and_tells_the_truth_to_an_ally():
    g = game("lena")
    while not g.finished:
        g.play(cooperative_action(g))
    assert any(r.sender == "victor" and not r.truthful for r in g.state.radios)
    ally = {"victor": {"lena": {"trust": 80}, "emma": {"trust": 80}}}
    g = game("lena", relations=ally)
    while not g.finished:
        g.play(cooperative_action(g))
    assert all(r.truthful for r in g.state.radios if r.sender == "victor")


def test_an_eliminated_player_never_reaches_floor_five():
    with pytest.raises(ValueError):
        game("adrian", ("victor", "lena"))


def test_all_reached_milestone_only_with_four_survivors():
    assert game("emma").state.all_reached
    assert not game("emma", ("victor", "lena", "emma")).state.all_reached
    assert carry()["characters"]["emma"]["inventory"] == {"protection_token": 1}


def test_an_illegal_agent_choice_becomes_a_wait(monkeypatch):
    """GDD, résolution : le choix invalide d'un agent est remplacé, le tour du joueur passe."""
    from axiome.features.challenges_floors.floor_05 import agents

    g = game("lena")
    monkeypatch.setattr(agents, "choose", lambda state, who: "activate:console_a:NOPE-0")
    g.play("inspect")
    assert g.state.turn == 2 and not any(g.state.lit.values())
