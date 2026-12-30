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
    service.play_floor3_turn(
        s.session_id, "abstain", [{"obligor": "lena", "beneficiary": "emma"}]
    )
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
