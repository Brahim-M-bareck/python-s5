"""Ce que la vue et les événements de l'étage 6 ne montrent jamais (D08, D11, D17, D01)."""

import json

import pytest

from axiome.features.challenges_floors.floor_06.projection import player_view

from .helpers import CHARACTERS, game, good_faith, quiet_agents


def _played(player, **kw):
    g = game(player, **kw)
    seen = list(g.start())
    views = [player_view(g)]
    while not g.finished:
        seen += g.play(good_faith(g))
        views.append(player_view(g))
    return g, seen, views


@pytest.mark.parametrize("player", CHARACTERS)
def test_views_never_carry_numbers_or_private_objectives(player):
    g, _, views = _played(player, integrity={"adrian": 30}, tokens={"victor": 2})
    text = json.dumps(views, ensure_ascii=False)
    for secret in ("trust", "affinity", "suspicion", "hostility", "rescue", "f05.", "f06."):
        assert secret not in text
    assert views[-1]["tokens"] == g.state.tokens(player)
    for view in views:
        assert "tokens" not in json.dumps(view["characters"])  # jetons des autres : privés
        assert set(view) >= {"stock", "fund", "protections", "options"}


def test_refusals_reach_only_their_author(monkeypatch):
    quiet_agents(monkeypatch, {"victor": ["claim:victor"], "adrian": ["claim:adrian"]})
    g = game("lena", ("victor", "lena", "adrian"))
    g.state.stock = 1
    events = g.play("wait")
    assert [e.type for e in events if e.type.endswith("refused")] == []
    quiet_agents(monkeypatch, {"victor": ["claim:lena"]})
    g = game("lena", ("victor", "lena"))
    g.state.stock = 1
    events = g.play("claim:lena")  # Victor passe avant Lena au tour 1
    assert [e.type for e in events if e.type == "protection_refused"] == ["protection_refused"]


def test_emma_rescue_is_not_shown_even_to_emma(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("emma", integrity={"adrian": 30})
    seen = list(g.start())
    seen += g.play("claim:adrian")
    while not g.finished:
        seen += g.play("wait")
    assert g.state.rescues == ["adrian"]
    dumped = json.dumps([player_view(g), [vars(e) for e in seen]], default=str, ensure_ascii=False)
    assert "rescue" not in dumped.lower()
