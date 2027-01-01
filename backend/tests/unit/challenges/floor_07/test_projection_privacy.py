"""Non-interférence : aucune trace, aucun nombre de preuves privées d'autrui."""

import json

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_07 import rules
from axiome.features.challenges_floors.floor_07.projection import player_view
from axiome.features.challenges_floors.session.router import _events_to_json, _view_to_json

from .helpers import CHARACTERS, game, quiet_agents, to_ballot


@pytest.mark.parametrize("player", CHARACTERS)
def test_player_sees_only_personally_known_unpublished_records(player):
    lies = tuple((a, b) for a in CHARACTERS for b in CHARACTERS if a != b)
    g = game(player, lies=lies)
    view = player_view(g)
    expected = {e.id for e in g.state.evidence.values() if player in e.knowers}
    assert {e["id"] for e in view["known_evidence"]} == expected
    assert {o["id"].split(":")[-1] for o in view["options"] if o["id"] != "wait"} == expected
    assert view["public_evidence"] == []
    assert all(set(e) == {"id", "description"} for e in view["known_evidence"])
    serialized = json.dumps(_view_to_json(view), ensure_ascii=False)
    for e in g.state.evidence.values():
        assert (e.id in serialized) is (e.id in expected)


def test_other_evidence_existence_count_and_order_do_not_change_view_or_opening():
    own = (("victor", "emma"),)
    a = game(lies=own)
    b = game(lies=(("lena", "adrian"), *own, ("adrian", "victor"), *own))
    assert player_view(a) == player_view(b)
    assert a.start() == b.start()
    assert _view_to_json(player_view(a)) == _view_to_json(player_view(b))
    # Le refus ne confirme pas l'existence d'un identifiant deviné.
    errors = []
    for g in (a, b):
        with pytest.raises(IllegalAction) as error:
            g.play("present_evidence:f5la")
        errors.append(str(error.value))
    assert errors[0] == errors[1]


def test_publication_creates_public_event_without_rewriting_previous_payloads(monkeypatch):
    quiet_agents(monkeypatch, presents={(1, "lena"): "present_evidence:f5la"})
    g = game(lies=(("lena", "adrian"),))
    initial = _view_to_json(player_view(g))
    opening = _events_to_json(g.start(), "emma")
    events = g.play("wait")
    assert initial["known_evidence"] == initial["public_evidence"] == []
    assert "f5la" not in str(opening)
    assert [e["id"] for e in player_view(g)["public_evidence"]] == ["f5la"]
    publication = next(e for e in events if e.type == "evidence_presented")
    assert publication.actor == "lena" and publication.target == "lena"
    assert publication.data == {"evidence_id": "f5la"}
    # L'audience est figée au moment de la publication, avant toute autre évolution.
    other = game(lies=(("lena", "adrian"),))
    heard = rules.resolve_turn(
        other.state, {w: "present_evidence:f5la" if w == "lena" else "wait" for w in CHARACTERS}
    )
    assert heard[0].audience is None
    other.state.members["lena"].eliminated = True
    assert heard[0].audience is None


def test_different_secret_ballots_with_same_verdict_have_identical_public_outputs(monkeypatch):
    payloads = []
    for votes in ({}, {"victor": "accuse:lena:f5lv"}, {"adrian": "accuse:lena:f5lv"}):
        quiet_agents(monkeypatch, votes=votes, presents={(1, "lena"): "present_evidence:f5lv"})
        g = game(lies=(("lena", "victor"),))
        to_ballot(g)
        events = g.play("abstain")
        payloads.append([_view_to_json(player_view(g)), _events_to_json(events, "emma")])
    assert payloads[0] == payloads[1] == payloads[2]
    text = json.dumps(payloads, ensure_ascii=False)
    for secret in (
        '"votes"',
        '"tally"',
        '"knowers"',
        '"seed"',
        '"flags"',
        '"trust"',
        '"affinity"',
        '"suspicion"',
        '"hostility"',
        "f05.",
        "f06.",
        "f07.",
    ):
        assert secret not in text


def test_unpresented_evidence_stays_hidden_even_in_final_summary(monkeypatch):
    quiet_agents(monkeypatch)
    a = game()
    b = game(lies=(("lena", "adrian"),))
    for g in (a, b):
        to_ballot(g)
        g.play("abstain")
    assert player_view(a) == player_view(b)
