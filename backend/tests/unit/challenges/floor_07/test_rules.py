"""F07 × n=1..4 : périodes, preuves, votes, majorité et sanctions."""

from copy import deepcopy

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_07 import agents, rules
from axiome.features.challenges_floors.floor_07.actions import accuse, present
from axiome.features.challenges_floors.floor_07.projection import player_view
from axiome.features.challenges_floors.floor_07.state import evidence_id
from axiome.features.challenges_floors.session.router import PlayTurn

from .helpers import CHARACTERS, SURVIVOR_SETS, game, quiet_agents, to_ballot


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_without_evidence_all_survivor_combinations_end_without_penalty(n):
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            g = game(player, survivors)
            before = deepcopy(g.state.members)
            for turn in range(1, 7):
                assert g.state.turn == turn and not g.finished
                action = "abstain" if turn == 6 else "wait"
                assert [o.id for o in g.options()] == [action]
                g.play(action)
            assert g.finished and g.state.resolved and g.state.convicted is None
            assert g.state.members == before and g.version == 76


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_majority_with_public_evidence_last_turn_counts(monkeypatch, n):
    for survivors in SURVIVOR_SETS[n]:
        liar = survivors[0]
        victim = next(w for w in CHARACTERS if w != liar)
        key = evidence_id(liar, victim)
        quiet_agents(monkeypatch, votes={w: accuse(liar, key) for w in survivors if w != liar})
        g = game(liar, survivors, lies=((liar, victim),))
        # Le menteur connaît son propre acte et peut publier contre lui-même.
        g.play(present(key))
        to_ballot(g)
        assert g.state.convicted is None and not g.finished
        g.play("abstain")
        convicted = n >= 3  # n−1 voix ; deux survivants ne peuvent pas réunir deux voix contre un.
        assert g.state.convicted == (liar if convicted else None)
        assert g.state.members[liar].integrity == (70 if convicted else 100)
        assert g.state.members[liar].credits == (2 if convicted else 5)
        assert sum(m.integrity < 100 for m in g.state.members.values()) == int(convicted)


def test_two_against_two_is_not_an_absolute_majority(monkeypatch):
    quiet_agents(
        monkeypatch,
        votes={
            "victor": "accuse:lena:f5lv",
            "lena": "accuse:victor:f5vl",
            "adrian": "accuse:victor:f5vl",
        },
        presents={(1, "victor"): "present_evidence:f5vl", (1, "lena"): "present_evidence:f5lv"},
    )
    g = game(lies=(("victor", "lena"), ("lena", "victor")))
    to_ballot(g)
    g.play("accuse:lena:f5lv")
    assert g.state.convicted is None
    assert all(m.integrity == 100 and m.credits == 5 for m in g.state.members.values())


@pytest.mark.parametrize("credits", [0, 1, 2, 3, 8])
@pytest.mark.parametrize("integrity", [20, 30, 31])
def test_conviction_penalties_elimination_and_relations(monkeypatch, credits, integrity):
    quiet_agents(monkeypatch, votes={w: "accuse:emma:f5el" for w in ("victor", "lena", "adrian")})
    g = game(lies=(("emma", "lena"),), integrity=integrity, credits=credits)
    before = deepcopy(g.state.members)
    g.play("present_evidence:f5el")
    to_ballot(g)
    events = g.play("abstain")
    assert g.state.convicted == "emma"
    assert g.state.members["emma"].integrity == max(0, integrity - 30)
    assert g.state.members["emma"].credits == max(0, credits - 3)
    assert g.player_eliminated is (integrity <= 30)
    assert player_view(g)["summary"]["game_over"] is (integrity <= 30)
    assert [e.actor for e in events if e.type == "eliminated"] == (
        ["emma"] if integrity <= 30 else []
    )
    assert all(g.state.members[w].relations == before[w].relations for w in CHARACTERS)
    assert all(g.state.members[w] == before[w] for w in CHARACTERS if w != "emma")
    with pytest.raises(IllegalAction):
        g.play("abstain")


def test_evidence_is_deduplicated_known_and_requires_publication(monkeypatch):
    quiet_agents(monkeypatch)
    g = game(lies=(("victor", "emma"), ("victor", "emma"), ("lena", "adrian")))
    assert len(g.state.evidence) == 2
    assert [o.id for o in g.options()] == ["wait", "present_evidence:f5ve"]
    for bad in (
        "present_evidence:f5la",
        "present_evidence:absent",
        "accuse:victor:f5ve",
        "abstain",
    ):
        before = deepcopy(g.state)
        with pytest.raises(IllegalAction):
            g.play(bad)
        assert g.state == before
    # Attendre jusqu'au dernier tour de délibération, puis publier.
    for _ in range(4):
        g.play("wait")
    g.play("present_evidence:f5ve")
    assert g.state.ballot
    assert [o.id for o in g.options()] == ["abstain", "accuse:victor:f5ve"]
    for bad in (
        "wait",
        "present_evidence:f5la",
        "accuse:emma:f5ve",
        "accuse:lena:f5ve",
        "accuse:lena:f5la",
        "accuse:victor:absent",
        "accuse:victor:f5ve:extra",
    ):
        before = deepcopy(g.state)
        with pytest.raises(IllegalAction):
            g.play(bad)
        assert g.state == before
    g.play("accuse:victor:f5ve")
    assert g.state.convicted is None  # une voix n'est pas une majorité


def test_eliminated_liars_are_excluded_and_eliminated_victims_are_not_knowers():
    g = game("emma", ("victor", "emma"), lies=(("lena", "emma"), ("victor", "adrian")))
    assert set(g.state.evidence) == {"f5va"}
    assert g.state.evidence["f5va"].knowers == frozenset({"victor"})
    assert rules.legal_actions(g.state, "adrian") == []
    with pytest.raises(ValueError):
        game("lena", ("victor", "emma"))


def test_simultaneous_duplicate_publication_is_one_event(monkeypatch):
    quiet_agents(monkeypatch, presents={(1, "victor"): "present_evidence:f5ve"})
    g = game(lies=(("victor", "emma"),))
    events = g.play("present_evidence:f5ve")
    assert sum(e.type == "evidence_presented" for e in events) == 1
    assert [o.id for o in g.options()] == ["wait"]


def test_invalid_input_is_atomic_and_invalid_agents_use_phase_fallback(monkeypatch):
    g = game(lies=(("victor", "emma"),))
    before = deepcopy(g.state)
    for bad in (None, 7, [], {}, "", "present_evidence:f5ve;present_evidence:f5va"):
        with pytest.raises(IllegalAction):
            g.play(bad)
        assert g.state == before
    monkeypatch.setattr(agents, "choose", lambda state, who: "accuse:emma:fake")
    to_ballot(g)
    g.play("abstain")
    assert g.state.convicted is None
    assert all(v == {"option_id": "abstain"} for v in g.state.votes.values())


def test_every_action_fits_the_http_contract(monkeypatch):
    quiet_agents(monkeypatch)
    lies = tuple((a, b) for a in CHARACTERS for b in CHARACTERS if a != b)
    for player in CHARACTERS:
        g = game(player, lies=lies)
        for ballot in (False, True):
            if ballot:
                g.state.public_evidence_ids.update(g.state.evidence)
                to_ballot(g)
            for who in CHARACTERS:
                for action in rules.legal_actions(g.state, who):
                    assert len(action) <= 40
                    PlayTurn(action=action, expected_state_version=g.version)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_real_agents_are_legal_and_all_games_terminate(n):
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            lies = tuple((a, b) for a in CHARACTERS for b in CHARACTERS if a != b)
            g = game(player, survivors, lies=lies)
            turns = 0
            while not g.finished:
                for who in survivors:
                    assert agents.choose(g.state, who) in rules.legal_actions(g.state, who)
                g.play(agents.choose(g.state, player))
                turns += 1
            assert turns == 6
