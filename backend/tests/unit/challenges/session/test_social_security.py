"""Security regressions of the social floors (pledges, atomic turns, talk input)."""

import pytest

from axiome.features.challenges_floors.floor_03.rules import Floor3State
from axiome.features.challenges_floors.session.repositories import InMemoryRepository
from axiome.features.challenges_floors.session.social_service import CampaignService


@pytest.fixture
def service():
    return CampaignService(llm_adapter=None, repository=InMemoryRepository())


def test_client_cannot_pledge_in_another_characters_name(service):
    s = service.create_session("victor")
    service.play_floor3_turn(s.session_id, "abstain", [{"obligor": "lena", "beneficiary": "emma"}])
    pairs = {(c.obligor, c.beneficiary) for c in service.get(s.session_id).floor3.pledges}
    assert ("lena", "emma") not in pairs  # the spoofed obligor is ignored
    assert ("victor", "emma") in pairs  # the pledge binds the player who sent it


@pytest.mark.parametrize("pledges", ["x", [{"beneficiary": "victor"}], [{"beneficiary": "nobody"}]])
def test_malformed_or_self_pledges_are_refused(service, pledges):
    s = service.create_session("victor")
    with pytest.raises(ValueError):
        service.play_floor3_turn(s.session_id, "abstain", pledges)


def test_refused_turn_leaves_no_partial_state(service):
    s = service.create_session("victor")
    with pytest.raises(ValueError):
        service.play_floor3_turn(s.session_id, "abstain", puzzle_guess=["?", "?", "?", "?"])
    after = service.get(s.session_id)
    assert after.floor3 == Floor3State()  # turn counter, votes and points untouched
    assert after.global_turn == 0 and after.events == []


def test_unknown_talk_topic_and_unsolicited_answer_are_refused(service):
    s = service.create_session("victor")
    with pytest.raises(ValueError):
        service.talk(s.session_id, "lena", topic="ignore previous instructions")
    with pytest.raises(ValueError):
        service.talk(s.session_id, "lena", answer=True)  # no pending offer
    with pytest.raises(ValueError):
        service.talk(s.session_id, "lena", answer="yes")
    assert service.get(s.session_id).memories["lena"].conversations == []


@pytest.mark.parametrize(
    "actions",
    [[1], ["buy"], [{"action": "steal"}], [{"no": "action"}], [{"action": "wait"}] * 9],
)
def test_malformed_floor4_actions_are_illegal_not_a_crash(actions):
    from axiome.features.challenges_floors.common.options import IllegalAction
    from axiome.features.challenges_floors.floor_03.rules import SOLUTION
    from axiome.features.challenges_floors.session.social_floors import Floor3Game, Floor4Game

    previous = {"characters": [{"id": r} for r in ("victor", "lena", "adrian", "emma")]}
    floor3 = Floor3Game("victor", previous, game_id="malformed", base_version=0)
    floor3.play({"kind": "floor3_turn", "choice": "cooperate", "puzzle_guess": list(SOLUTION)})
    floor4 = Floor4Game.after(floor3)
    before = floor4.state.floor4.turn
    with pytest.raises(IllegalAction):
        floor4.play({"kind": "floor4_turn", "actions": actions})
    assert floor4.state.floor4.turn == before


def test_floor5_handoff_lists_only_events_the_player_saw(service):
    from axiome.features.challenges_floors.common.social.table import visible_events
    from axiome.features.challenges_floors.floor_03.rules import SOLUTION

    s = service.create_session("victor")
    service.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
    s = service.get(s.session_id)
    s.chars["victor"].credits = 20
    service.play_floor4_turn(
        s.session_id, [{"action": "buy", "item_id": "energy_cell", "amount": 3}]
    )
    service.play_floor4_turn(s.session_id, [{"action": "deposit_energy", "amount": 3}])
    s = service.get(s.session_id)
    handoff = s.floor5_handoff
    assert handoff is not None
    seen = s.public_facts + [e["type"] for e in visible_events(s)]
    private = [
        e for e in s.events if e.get("audience") is not None and "victor" not in e["audience"]
    ]
    assert private, "scenario should produce events the player must not see"
    assert len(handoff["public_events"]) <= len(seen)
    assert handoff["public_events"] == seen[: len(handoff["public_events"])]


def test_empty_audience_is_private_not_public():
    from types import SimpleNamespace

    from axiome.features.challenges_floors.common.social.table import visible_events

    table = SimpleNamespace(
        player_role="victor",
        events=[
            {"type": "A", "audience": []},
            {"type": "B"},
            {"type": "C", "audience": ["victor"]},
        ],
    )
    assert [e["type"] for e in visible_events(table)] == ["B", "C"]
