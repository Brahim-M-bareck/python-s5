"""Ce qui ne sort jamais du serveur à l'étage 5 (D08/D11/D17)."""

import json

import pytest

from axiome.features.challenges_floors.floor_05.projection import player_view
from axiome.features.challenges_floors.session.router import _events_to_json, _view_to_json

from .helpers import cooperative_action, game

FORBIDDEN_KEYS = {
    "seed",
    "trust",
    "affinity",
    "suspicion",
    "hostility",
    "all_reached",
    "truthful_of",
}


def _keys(value) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


@pytest.mark.parametrize("player", ["victor", "lena", "adrian", "emma"])
def test_view_never_shows_an_unknown_code_or_a_relation_number(player):
    g = game(player, relations={player: {"victor": {"trust": 83}}})
    view = player_view(g)
    text = json.dumps(_view_to_json(view), ensure_ascii=False)
    assert "ALPHA-7" not in text and "BETA-4" not in text  # rien lu, rien reçu
    assert "83" not in text
    assert not FORBIDDEN_KEYS & _keys(view)
    assert all(
        c["impression"] in (None, "ALLY", "NEUTRAL", "WARY", "HOSTILE") for c in view["characters"]
    )


def test_a_received_code_is_not_marked_true_or_false_before_it_is_tried():
    g = game("lena")
    g.play("inspect")
    g.play("radio_true")
    received = player_view(g)["received"]
    assert received and {r["status"] for r in received} == {"untested"}
    assert all(set(r) == {"code", "console", "sender", "turn", "status"} for r in received)


def test_sent_list_shows_only_the_players_own_radios():
    g = game("lena")
    while not g.finished:
        g.play(cooperative_action(g))
    view = player_view(g)
    assert len(view["sent"]) == sum(1 for r in g.state.radios if r.sender == "lena")


def test_player_does_not_hear_radio_sent_to_their_own_zone_by_others_nor_other_zone_clues():
    g = game("victor")  # zone A
    events = g.play("inspect")  # Lena et Emma lisent en zone B
    assert [e.type for e in events if e.type == "clue"] == ["clue"]
    assert all(e.actor == "victor" for e in events if e.type == "clue")
    events = g.play("wait")  # Adrian (zone A) transmet vers B : Victor ne l'entend pas
    radios = [e for e in events if e.type == "line" and e.data.get("radio")]
    assert all(e.actor in ("lena", "emma") for e in radios)  # ce qu'on lui envoie, oui


def test_lies_of_others_stay_private_in_the_summary():
    g = game("adrian")  # zone A avec Victor : Victor ment à la zone B, pas à Adrian
    while not g.finished:
        g.play(cooperative_action(g))
    assert g.state.lies and all(victim != "adrian" for _, victim in g.state.lies)
    facts = json.dumps(player_view(g)["summary"]["facts"], ensure_ascii=False)
    assert "faux" not in facts


def test_events_sent_through_the_router_are_translated_and_carry_no_audience():
    g = game("emma")
    for _ in range(3):
        events = g.play(cooperative_action(g))
        for event in _events_to_json(events, "emma"):
            assert "audience" not in event
            text = event["text"]
            assert text is None or set(text) == {"fr", "en", "ar"}
