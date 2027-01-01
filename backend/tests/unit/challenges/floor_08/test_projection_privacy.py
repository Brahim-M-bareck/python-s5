"""Non-interférence, audiences figées, sérialisation et contenus privés exclus des assets."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_08 import agents, rules
from axiome.features.challenges_floors.floor_08.content import DOSSIERS
from axiome.features.challenges_floors.floor_08.handoff import carry_to_floor_nine
from axiome.features.challenges_floors.floor_08.projection import player_view
from axiome.features.challenges_floors.session.router import _events_to_json, _view_to_json
from axiome.features.challenges_floors.translations.floor_08 import DOSSIER_TRANSLATIONS

from .helpers import CHARACTERS, game, quiet_agents


@pytest.mark.parametrize("player", CHARACTERS)
def test_private_body_and_title_only_appear_in_authorized_read_projection(monkeypatch, player):
    quiet_agents(monkeypatch)
    g = game(player)
    assert player_view(g)["files"] == []
    events = g.start() + g.play(f"read_file:{player}")
    view = _view_to_json(player_view(g))
    assert [f["owner"] for f in view["files"]] == [player]
    assert set(view["files"][0]["title"]) == {"fr", "en", "ar"}
    encoded_events = json.dumps(_events_to_json(events, player), ensure_ascii=False)
    for dossier, translations in zip(DOSSIERS, DOSSIER_TRANSLATIONS, strict=True):
        sources = (dossier.title, *dossier.paragraphs)
        for source, (en, ar) in zip(sources, translations, strict=True):
            localized = _view_to_json({"player": player, "text": source})["text"]
            for text in (*localized.values(), en, ar):
                assert text not in encoded_events
                if dossier.owner != player:
                    assert text not in json.dumps(view, ensure_ascii=False)
    assert g.state.publications == {}


def test_others_read_log_and_grants_do_not_affect_view_opening_or_agent_decision():
    a, b = game(), game()
    b.state.access_grants = {"lena": {"adrian"}}
    b.state.read_log = {"lena": {"lena"}, "adrian": {"lena"}}
    assert player_view(a) == player_view(b)
    assert a.start() == b.start()
    for turn in range(1, 5):
        a.state.turn = b.state.turn = turn
        assert agents.choose(a.state, "emma") == agents.choose(b.state, "emma")
    for g in (a, b):
        with pytest.raises(IllegalAction, match="^Action impossible maintenant$"):
            g.play("read_file:lena")


def test_audiences_are_frozen_and_private_read_is_not_broadcast():
    g = game()
    events = rules.resolve_turn(g.state, {
        "victor": "read_file:victor", "lena": "grant_file_access:adrian",
        "adrian": "activate_station:station_lena", "emma": "wait",
    })
    by_type = {h.event.type: h for h in events}
    assert by_type["file_read"].audience == frozenset({"victor"})
    assert by_type["file_access_granted"].audience == frozenset({"lena", "adrian"})
    assert by_type["station_activated"].audience is None
    def snapshot():
        return [(h.audience, _events_to_json([h.event], "emma")) for h in events]

    before = snapshot()
    g.state.members["lena"].eliminated = True
    g.state.access_grants["lena"].add("emma")
    assert snapshot() == before


def test_grant_reaches_owner_and_grantee_only_without_body(monkeypatch):
    for player in CHARACTERS:
        quiet_agents(monkeypatch, {(1, "victor"): "grant_file_access:lena"})
        g = game(player)
        events = g.play("grant_file_access:lena" if player == "victor" else "wait")
        assert any(e.type == "file_access_granted" for e in events) is (
            player in ("victor", "lena")
        )
        assert bool(player_view(g)["grants"]) is (player in ("victor", "lena"))
        assert player_view(g)["files"] == []


def test_publication_is_new_public_notice_and_never_rewrites_earlier_view(monkeypatch):
    quiet_agents(monkeypatch, {
        (1, "victor"): "read_file:victor", (2, "victor"): "publish_file:victor",
    })
    g = game()
    initial = _view_to_json(player_view(g))
    first = g.play("wait")
    assert not any(e.type == "file_read" for e in first)
    second = g.play("wait")
    assert initial["files"] == []
    assert any(e.type == "file_published" for e in second)
    assert [f["owner"] for f in player_view(g)["files"]] == ["victor"]
    record = deepcopy(g.state.publications["victor"])
    g.state.members["victor"].eliminated = True
    assert player_view(g)["files"][0]["public"]
    assert g.state.publications["victor"] == record
    publication = carry_to_floor_nine(g.state)["flags"]["f08.publications"][0]
    assert publication["audience"] == list(CHARACTERS)


def test_projection_and_events_never_export_carry_or_internal_numbers(monkeypatch):
    quiet_agents(monkeypatch)
    g = game()
    g.state.flags["private_marker"] = "UNPUBLISHABLE_CAMPAIGN_SECRET"
    views, events = [], g.start()
    while not g.finished:
        views.append(player_view(g))
        events += g.play("wait")
    views.append(player_view(g))
    payload = json.dumps([views, _events_to_json(events, "emma")], default=str)
    for forbidden in ("UNPUBLISHABLE", '"flags"', '"seed"', '"trust"', '"affinity"',
                      '"hostility"', '"suspicion"', "f05.", "f06.", "f07.", '"read_log"'):
        assert forbidden not in payload


def test_no_dossier_source_or_translation_is_in_frontend_or_public_assets():
    root = Path(__file__).resolve().parents[5]
    markers = [text for d in DOSSIERS for text in (d.title, *d.paragraphs)]
    markers += [text for dossier in DOSSIER_TRANSLATIONS for pair in dossier for text in pair]
    for folder in (root / "frontend/src", root / "assets/public/maps/floor_08"):
        assert folder.is_dir()
        for file in folder.rglob("*"):
            if file.is_file():
                blob = file.read_bytes()
                assert not any(marker.encode() in blob for marker in markers), str(file)
