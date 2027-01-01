"""Chaque texte est traduit, y compris preuves, verdict et accords féminins arabes."""

import re

import pytest

from axiome.features.challenges_floors.floor_07 import agents, narrative
from axiome.features.challenges_floors.floor_07.projection import player_view
from axiome.features.challenges_floors.session.router import (
    _events_to_json,
    _view_to_json,
    translator,
)

from .helpers import CHARACTERS, SURVIVOR_SETS, game, quiet_agents, to_ballot


def assert_translated(value):
    if isinstance(value, dict):
        if set(value) == {"fr", "en", "ar"}:
            assert all(value.values())
            assert not re.search(r"[{}\[\]|]", "".join(value.values()))
        else:
            for v in value.values():
                assert_translated(v)
    elif isinstance(value, list):
        for v in value:
            assert_translated(v)
    elif isinstance(value, str):
        assert " " not in value, value


def test_all_templates_are_registered():
    for name, value in vars(narrative).items():
        if name.isupper() and isinstance(value, str):
            assert translator.knows(value), name


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_real_games_and_options_are_translated(n):
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            for lies in ((), tuple((a, b) for a in CHARACTERS for b in CHARACTERS if a != b)):
                g = game(player, survivors, lies=lies)
                events = g.start()
                while True:
                    assert_translated(
                        [_view_to_json(player_view(g)), _events_to_json(events, player)]
                    )
                    if g.finished:
                        break
                    events = g.play(agents.choose(g.state, player))


@pytest.mark.parametrize("player", ["lena", "emma"])
def test_feminine_evidence_verdict_and_elimination_are_correct(monkeypatch, player):
    key = f"f5{player[0]}v"
    quiet_agents(
        monkeypatch, votes={w: f"accuse:{player}:{key}" for w in CHARACTERS if w != player}
    )
    g = game(player, lies=((player, "victor"),), integrity=30)
    view = _view_to_json(player_view(g))
    assert "أرسلت" in view["known_evidence"][0]["description"]["ar"]
    g.play(f"present_evidence:{key}")
    to_ballot(g)
    events = _events_to_json(g.play("abstain"), player)
    assert_translated(events)
    assert "مُدانة" in next(e["text"]["ar"] for e in events if e["type"] == "verdict")
    assert "تم إقصاؤها" in next(e["text"]["ar"] for e in events if e["type"] == "eliminated")
