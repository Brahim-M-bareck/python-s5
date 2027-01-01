"""Chaque source FR (dossier inclus) devient FR/EN/AR seulement après autorisation."""

import re

import pytest

from axiome.features.challenges_floors.floor_08 import narrative
from axiome.features.challenges_floors.floor_08.content import DOSSIERS
from axiome.features.challenges_floors.floor_08.projection import player_view
from axiome.features.challenges_floors.session.router import (
    _events_to_json,
    _view_to_json,
    translator,
)

from .helpers import CHARACTERS, game, quiet_agents


def assert_translated(value):
    if isinstance(value, dict):
        if set(value) == {"fr", "en", "ar"}:
            assert all(value.values())
            assert not re.search(r"[{}\[\]|]", "".join(value.values()))
        else:
            for item in value.values():
                assert_translated(item)
    elif isinstance(value, list):
        for item in value:
            assert_translated(item)
    elif isinstance(value, str):
        assert " " not in value, value


def test_every_source_template_and_approved_dossier_is_registered():
    for key, value in vars(narrative).items():
        if key.isupper() and isinstance(value, str):
            assert translator.knows(value), key
    for d in DOSSIERS:
        for text in (d.title, d.fragment, *d.paragraphs):
            assert translator.knows(text)
            assert_translated(translator.localize_all(text))


@pytest.mark.parametrize("player", CHARACTERS)
@pytest.mark.parametrize("success", [False, True])
def test_all_options_events_and_summaries_are_translated(monkeypatch, player, success):
    quiet_agents(monkeypatch)
    g = game(player, integrity=20)
    events = g.start()
    actions = [f"read_file:{player}", f"publish_file:{player}"]
    if success:
        actions += [f"activate_station:{d.station_id}" for d in DOSSIERS[:3]]
    while not g.finished:
        assert_translated(_view_to_json(player_view(g)))
        assert_translated(_events_to_json(events, player))
        events = g.play(actions.pop(0) if actions else "wait")
    assert_translated(_view_to_json(player_view(g)))
    assert_translated(_events_to_json(events, player))
