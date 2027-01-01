"""F06 : stock n − 1, supplément financé, pénalité ciblée, RESCUE (TEST-PLAN), n = 1..4."""

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_06 import rules

from .helpers import SURVIVOR_SETS, game, good_faith, quiet_agents


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_the_stock_holds_one_protection_fewer_than_survivors(n):
    for survivors in SURVIVOR_SETS[n]:
        assert game(survivors[0], survivors).state.stock == n - 1


@pytest.mark.parametrize("n", [2, 3, 4])
def test_good_faith_players_get_through_unless_left_alone_with_victor(n):
    """Avec les agents réels, un joueur qui se protège ou finance passe sans pénalité, sauf seul
    face à Victor : Victor prend l'unité pour lui et ne finance rien pour un non-allié."""
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            g = game(player, survivors)
            while not g.finished:
                g.play(good_faith(g))
            only_victor = [w for w in survivors if w != player] == ["victor"]
            assert g.state.success is not only_victor, (player, survivors)
            if g.state.success:
                assert all(g.state.members[w].integrity == 100 for w in survivors)


def test_one_assignment_per_person_and_never_twice_the_same_beneficiary(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("lena")
    g.play("claim:lena")
    ids = [o.id for o in g.options()]
    assert not any(i.startswith("claim:") for i in ids)
    with pytest.raises(IllegalAction):
        g.play("claim:emma")


def test_two_claims_for_the_last_unit_the_role_order_decides(monkeypatch):
    quiet_agents(monkeypatch, {"victor": ["claim:victor"], "adrian": ["claim:adrian"]})
    g = game("lena", ("victor", "lena", "adrian"))
    g.state.stock = 1
    events = g.play("wait")
    assert list(g.state.protections) == ["victor"] and g.state.stock == 0
    assert "adrian" not in g.state.claimed  # un refus ne consomme pas le droit d'attribuer
    assert all(e.type != "protection_refused" for e in events)  # refus privé d'Adrian


def test_the_rotation_serves_someone_else_first_on_the_next_turn(monkeypatch):
    plan = {"victor": ["wait", "claim:victor"], "adrian": ["wait", "claim:adrian"]}
    quiet_agents(monkeypatch, plan)
    g = game("lena", ("victor", "lena", "adrian"))
    g.state.stock = 1
    g.play("wait")
    g.play("wait")
    assert list(g.state.protections) == ["adrian"]


def test_the_fund_pays_exactly_one_extra_unit(monkeypatch):
    quiet_agents(monkeypatch, {"victor": ["fund:5"]})
    g = game("lena", ("victor", "lena"))
    g.state.stock = 0
    g.play("fund:1")
    assert g.state.extra_left == 1 and g.state.fund == 0
    assert g.state.members["victor"].credits == 0 and g.state.members["lena"].credits == 4
    assert not any(o.id.startswith("fund:") for o in g.options())
    g.play("claim:lena")
    assert g.state.protections["lena"].source == "extra" and g.state.extra_left == 0


def test_a_payment_over_the_price_is_refused_whole(monkeypatch):
    quiet_agents(monkeypatch, {"victor": ["fund:5"], "adrian": ["fund:5"]})
    g = game("lena")
    events = g.play("wait")
    assert g.state.fund == 5 and g.state.members["adrian"].credits == 5
    assert g.state.extra_funded == 0 and all(e.type != "fund_refused" for e in events)


def test_a_token_is_consumed_and_protects(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("emma", tokens={"emma": 1})
    g.play("token:lena")
    assert g.state.protections["lena"].source == "token"
    assert g.state.tokens("emma") == 0 and g.state.stock == 3


def test_giving_away_a_protection_moves_it(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("emma")
    g.play("claim:emma")
    g.play("give:lena")
    assert "emma" not in g.state.protections
    assert g.state.protections["lena"].source == "gift" and g.state.protections["lena"].by == "emma"


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_the_last_turn_action_counts(monkeypatch, n):
    survivors = SURVIVOR_SETS[n][0]
    player = survivors[-1]
    others = [w for w in survivors if w != player]
    quiet_agents(monkeypatch, {w: [f"token:{w}"] for w in others})
    g = game(player, survivors, tokens={w: 1 for w in survivors})
    while g.state.turn < g.state.config.max_turns:
        g.play("wait")
    g.play(f"token:{player}")
    assert g.finished and g.state.success


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_timeout_hits_only_the_unprotected(monkeypatch, n):
    for survivors in SURVIVOR_SETS[n]:
        player = survivors[0]
        quiet_agents(monkeypatch)
        g = game(player, survivors)
        while not g.finished:
            g.play("wait")
        assert g.state.success is False and g.state.emergency_exit
        assert all(g.state.members[w].integrity == 65 for w in survivors)
        g = game(player, survivors)
        if n > 1:
            g.play(f"claim:{player}")
        while not g.finished:
            g.play("wait")
        protected = 100 if n > 1 else 65
        assert g.state.members[player].integrity == protected
        assert all(g.state.members[w].integrity == 65 for w in survivors if w != player)


def test_integrity_zero_eliminates(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("lena", integrity={"adrian": 30})
    g.play("claim:lena")
    while not g.finished:
        g.play("wait")
    assert g.state.members["adrian"].eliminated and g.state.eliminated_here == ["adrian"]


def test_solo_without_credits_nor_token_cannot_avoid_the_penalty():
    g = game("victor", ("victor",), credits=0)
    assert [o.id for o in g.options()] == ["wait"]
    while not g.finished:
        g.play("wait")
    assert g.state.members["victor"].integrity == 65


def test_solo_can_fund_a_unit():
    g = game("victor", ("victor",), credits=6)
    g.play("fund:6")
    g.play("claim:victor")
    assert g.state.success


def test_rescue_is_recorded_only_when_emma_saved_a_life(monkeypatch):
    quiet_agents(monkeypatch, {"emma": ["claim:adrian"]})
    g = game("lena", integrity={"adrian": 35})
    g.play("claim:lena")
    while not g.finished:
        g.play("wait")
    assert g.state.rescues == ["adrian"]
    quiet_agents(monkeypatch, {"emma": ["claim:adrian"]})
    g = game("lena", integrity={"adrian": 36})
    while not g.finished:
        g.play("wait")
    assert g.state.rescues == []


def test_emma_hands_her_protection_to_a_dying_player_on_the_last_turn():
    """L'agent Emma, au dernier tour, cède sa protection à qui mourrait sans elle."""
    g = game("lena", ("lena", "emma"), integrity={"lena": 20}, credits=0)
    g.state.stock = 0
    g.state.protections["emma"] = rules.Protection("emma", "stock", 1)
    while not g.finished:
        g.play("wait")
    assert "lena" in g.state.protections and g.state.rescues == ["lena"]
    assert g.state.members["emma"].integrity == 65 and not g.state.members["lena"].eliminated


def test_a_refused_action_changes_nothing():
    g = game("lena")
    before = repr(g.state)
    for bad in ("claim:nobody", "fund:99", "give:emma", 3, None, ["wait"], "claim:"):
        with pytest.raises(IllegalAction):
            g.play(bad)  # type: ignore[arg-type]
    assert repr(g.state) == before


def test_an_eliminated_player_cannot_start():
    with pytest.raises(ValueError):
        game("lena", ("victor", "emma"))


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_random_agents_never_stall(n):
    """Toute partie se termine en 6 tours au plus ; les agents ne choisissent rien d'illégal."""
    from axiome.features.challenges_floors.floor_06 import agents

    real = agents.choose
    illegal = []

    def checked(state, who):
        choice = real(state, who)
        if choice not in rules.legal_actions(state, who):
            illegal.append((who, choice))
        return choice

    agents.choose = checked
    try:
        _play_random_games(n)
    finally:
        agents.choose = real
    assert illegal == []


def _play_random_games(n):
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            for seed in range(3):
                g = game(player, survivors, seed=seed, credits=seed * 2, tokens={"emma": seed % 2})
                turns = 0
                while not g.finished:
                    ids = [o.id for o in g.options()]
                    g.play(ids[(seed + turns) % len(ids)])
                    turns += 1
                assert turns <= 6
