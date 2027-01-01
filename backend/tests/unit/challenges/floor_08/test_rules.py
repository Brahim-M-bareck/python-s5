"""F08 × toutes les combinaisons de 1–4 survivants ; permissions et clôture atomique."""

from copy import deepcopy

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_08 import agents, rules
from axiome.features.challenges_floors.floor_08.content import BY_OWNER, DOSSIERS
from axiome.features.challenges_floors.floor_08.projection import player_view
from axiome.features.challenges_floors.session.router import PlayTurn

from .helpers import CHARACTERS, SURVIVOR_SETS, game, quiet_agents


@pytest.mark.parametrize("n", [1, 2, 3, 4])
@pytest.mark.parametrize("last_turn", [False, True])
def test_three_distinct_stations_alone_or_together_and_last_turn(monkeypatch, n, last_turn):
    quiet_agents(monkeypatch)
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            g = game(player, survivors, credits=0)
            before = deepcopy(g.state.members)
            for _ in range(5 if last_turn else 0):
                g.play("wait")
            for index, dossier in enumerate(DOSSIERS[:3]):
                g.play(f"activate_station:{dossier.station_id}")
                assert g.finished is (index == 2)
            assert g.state.success and not g.state.emergency_exit
            assert g.state.members == before
            assert g.state.turn == (8 if last_turn else 3)
            assert len(g.state.activated_station_ids) == 3


@pytest.mark.parametrize("n", [1, 2, 3, 4])
@pytest.mark.parametrize("integrity", [20, 21, 100])
def test_timeout_hits_survivors_once_and_eliminates_at_zero(monkeypatch, n, integrity):
    quiet_agents(monkeypatch)
    for survivors in SURVIVOR_SETS[n]:
        g = game(survivors[0], survivors, integrity=integrity, credits=0)
        for _ in range(8):
            events = g.play("wait")
        assert g.finished and g.state.emergency_exit and not g.state.success
        assert g.player_eliminated is (integrity == 20)
        assert player_view(g)["summary"]["game_over"] is g.player_eliminated
        assert sum(e.type == "integrity_lost" for e in events) == n
        for who in CHARACTERS:
            assert g.state.members[who].integrity == (
                max(0, integrity - 20) if who in survivors else integrity
            )
        before = deepcopy(g.state)
        assert rules.end_of_turn(g.state) == []
        with pytest.raises(IllegalAction):
            g.play("wait")
        assert before == g.state


def test_simultaneous_duplicates_count_once_and_all_actions_finish_before_close(monkeypatch):
    quiet_agents(monkeypatch, {
        (1, "victor"): "activate_station:station_victor",
        (1, "lena"): "activate_station:station_victor",
        (2, "victor"): "activate_station:station_lena",
        (3, "victor"): "activate_station:station_adrian",
        (3, "lena"): "activate_station:station_emma",
    })
    g = game()
    events = g.play("activate_station:station_victor")
    assert sum(e.type == "station_activated" for e in events) == 1
    assert len(g.state.activated_station_ids) == 1
    with pytest.raises(IllegalAction):
        g.play("activate_station:station_victor")
    g.play("read_file:emma")
    events = g.play("publish_file:emma")
    assert g.finished and g.state.success
    assert len(g.state.activated_station_ids) == 4
    assert "emma" in g.state.publications
    assert sum(e.type == "file_published" for e in events) == 1


def test_only_owner_can_publish_after_reading_without_activation(monkeypatch):
    quiet_agents(monkeypatch)
    g = game()
    with pytest.raises(IllegalAction):
        g.play("publish_file:emma")
    g.play("read_file:emma")
    assert g.state.activated_station_ids == set()
    assert g.state.publications == {}
    g.play("publish_file:emma")
    assert list(g.state.publications) == ["emma"]
    assert player_view(g)["files"][0]["public"]
    with pytest.raises(IllegalAction):
        g.play("publish_file:emma")


def test_grants_are_direct_permanent_nontransferable_and_do_not_read(monkeypatch):
    quiet_agents(monkeypatch, {(1, "victor"): "grant_file_access:emma"})
    g = game()
    g.play("wait")
    assert g.state.access_grants == {"victor": {"emma"}}
    assert g.state.read_log == {} and g.state.publications == {}
    assert player_view(g)["files"] == []
    g.play("read_file:victor")
    with pytest.raises(IllegalAction):
        g.play("publish_file:victor")
    g.play("grant_file_access:lena")  # Toujours le dossier d'Emma, pas celui de Victor.
    assert not rules.can_read(g.state, "lena", "victor")
    assert rules.can_read(g.state, "lena", "emma")
    g.play("wait")
    assert rules.can_read(g.state, "emma", "victor")
    assert "grant_file_access:emma" not in rules.legal_actions(g.state, "victor")
    assert not any("revoke" in a for a in rules.legal_actions(g.state, "victor"))


def test_start_of_turn_validation_for_grants_and_publication(monkeypatch):
    quiet_agents(monkeypatch, {(1, "victor"): "grant_file_access:emma"})
    g = game()
    before = deepcopy(g.state)
    with pytest.raises(IllegalAction):
        g.play("read_file:victor")
    assert before == g.state
    g.play("wait")
    g.play("read_file:victor")
    assert "victor" in g.state.read_log["emma"]
    # Emma accorde à Victor pendant que l'agent tente une lecture non encore autorisée.
    quiet_agents(monkeypatch, {(3, "victor"): "read_file:emma"})
    g.play("grant_file_access:victor")
    assert "emma" not in g.state.read_log.get("victor", set())
    assert rules.can_read(g.state, "victor", "emma")
    # Une tentative d'agent de publier sans lecture est remplacée par WAIT.
    quiet_agents(monkeypatch, {(4, "victor"): "publish_file:victor"})
    g.play("wait")
    assert g.state.publications == {}


@pytest.mark.parametrize("published", [False, True])
def test_eliminated_dossier_sealed_even_after_grant_and_read_unless_published(
    monkeypatch, published,
):
    choices = {(1, "victor"): "grant_file_access:emma", (2, "victor"): "read_file:victor"}
    if published:
        choices[3, "victor"] = "publish_file:victor"
    quiet_agents(monkeypatch, choices)
    g = game()
    g.state.members["victor"].integrity = 20
    g.play("wait")
    g.play("read_file:victor")
    assert [f["owner"] for f in player_view(g)["files"]] == ["victor"]
    while not g.finished:
        g.play("wait")
    assert g.state.members["victor"].eliminated
    assert rules.can_read(g.state, "emma", "victor") is published
    assert bool(player_view(g)["files"]) is published
    assert rules.legal_actions(g.state, "victor") == []
    assert g.state.read_log["emma"] == {"victor"}


def test_eliminated_owner_station_is_available_but_file_is_sealed(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("emma", ("emma",))
    assert not rules.can_read(g.state, "emma", "victor")
    g.play("activate_station:station_victor")
    assert not rules.can_read(g.state, "emma", "victor")
    with pytest.raises(ValueError):
        game("victor", ("emma",))


@pytest.mark.parametrize("bad", [None, {}, [], 3, "", "read_file:absent", "read_file:lena",
                                "publish_file:lena", "grant_file_access:emma", "wait:extra"])
def test_invalid_actions_are_atomic_and_rejection_does_not_disclose(bad, monkeypatch):
    quiet_agents(monkeypatch)
    g = game()
    before = deepcopy(g.state)
    with pytest.raises(IllegalAction, match="^Action impossible maintenant$"):
        g.play(bad)
    assert before == g.state


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_real_agents_leave_time_to_read_and_all_options_fit_http(n):
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            g = game(player, survivors)
            for _ in range(3):
                g.play("wait")
                assert not g.finished and not g.state.activated_station_ids
            while not g.finished:
                for who in survivors:
                    assert agents.choose(g.state, who) in rules.legal_actions(g.state, who)
                    for option in rules.legal_actions(g.state, who):
                        PlayTurn(action=option, expected_state_version=g.version)
                g.play("wait")
            assert g.state.turn <= 8
            assert g.state.success is (n > 1)


def test_mapping_matches_approved_characters_and_yaml_fragments():
    assert tuple(BY_OWNER) == CHARACTERS
    assert [d.station_id for d in DOSSIERS] == [f"station_{who}" for who in CHARACTERS]
    assert [d.fragment for d in DOSSIERS] == [
        "But : prédire les choix sociaux.", "Les promesses sont journalisées.",
        "Consentement initial limité.", "Le système compare comportements et principes.",
    ]
