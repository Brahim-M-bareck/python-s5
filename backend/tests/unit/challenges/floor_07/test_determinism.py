"""Rejeu, vrais actes à l'étage 5, passages 6→7→8 et préservation des survivants."""

from copy import deepcopy

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_05 import FloorFiveGame
from axiome.features.challenges_floors.floor_06 import FloorSixGame
from axiome.features.challenges_floors.floor_06.handoff import carry_to_floor_seven
from axiome.features.challenges_floors.floor_07 import FloorSevenGame, agents
from axiome.features.challenges_floors.floor_07.handoff import carry_to_floor_eight
from axiome.features.challenges_floors.floor_07.projection import player_view
from axiome.features.challenges_floors.floor_08 import FloorEightGame
from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR, Campaign

from .helpers import CHARACTERS, carry, game


@pytest.mark.parametrize("player", CHARACTERS)
def test_live_and_replayed_events_views_state_and_handoff_match(player):
    lies = (("victor", "lena"), ("adrian", "emma"), ("lena", "emma"))
    live, replay = game(player, lies=lies), game(player, lies=tuple(reversed(lies)))
    before = deepcopy(live.state)
    assert live.start() == live.start() == replay.start()
    assert player_view(live) == player_view(live)
    assert live.state == before
    while not live.finished:
        action = agents.choose(live.state, player)
        assert live.play(action) == replay.play(action)
        assert player_view(live) == player_view(replay)
    # Les drapeaux entrants gardent leur ordre d'origine, sans effet sur les décisions.
    replay.state.flags = deepcopy(live.state.flags)
    assert live.state == replay.state
    assert carry_to_floor_eight(live.state) == carry_to_floor_eight(replay.state)


@pytest.mark.parametrize("player", CHARACTERS)
@pytest.mark.parametrize("protected", [False, True])
def test_floor_six_transition_preserves_survivors_resources_and_flags(
    monkeypatch, player, protected
):
    from axiome.features.challenges_floors.floor_06 import agents as agents6

    monkeypatch.setattr(
        agents6, "choose", lambda state, who: f"token:{who}" if protected else "wait"
    )
    campaign = Campaign(player, 17)
    campaign._floor = FloorSixGame(player, 17, carry(lies=(("victor", "lena"),)), base_version=60)
    while not campaign._floor.finished:
        campaign.play(f"token:{player}" if protected else "wait")
    before = campaign.version
    outgoing = carry_to_floor_seven(campaign._floor.state)
    assert campaign.can_continue
    assert campaign.play(NEXT_FLOOR)[0].type == "intro"
    assert isinstance(campaign._floor, FloorSevenGame)
    assert campaign.version == before + 1
    state = campaign._floor.state
    assert state.turn == 1 and state.flags == outgoing["flags"]
    for who in CHARACTERS:
        assert state.members[who].integrity == outgoing["characters"][who]["integrity"]
        assert state.members[who].inventory == outgoing["characters"][who]["inventory"]
    while not campaign._floor.finished:
        campaign.play(agents.choose(state, player))
    if campaign._floor.player_eliminated:
        assert campaign.view()["can_continue"] is False
        with pytest.raises(IllegalAction):
            campaign.play(NEXT_FLOOR)
    else:
        outgoing8 = carry_to_floor_eight(state)
        before8 = campaign.version
        assert campaign.can_continue
        campaign.play(NEXT_FLOOR)
        assert isinstance(campaign._floor, FloorEightGame)
        assert campaign.version == before8 + 1
        assert campaign._floor.state.flags == outgoing8["flags"]
        for who in CHARACTERS:
            assert campaign._floor.state.members[who].integrity == outgoing8["characters"][who][
                "integrity"
            ]


def test_eliminated_player_cannot_leave_floor_six(monkeypatch):
    from axiome.features.challenges_floors.floor_06 import agents as agents6

    monkeypatch.setattr(agents6, "choose", lambda state, who: "wait")
    campaign = Campaign("emma", 17)
    campaign._floor = FloorSixGame("emma", 17, carry(integrity=20))
    while not campaign._floor.finished:
        campaign.play("wait")
    assert not campaign.can_continue
    with pytest.raises(IllegalAction):
        campaign.play(NEXT_FLOOR)


def test_real_radio_lie_survives_unchanged_handoffs_and_can_be_presented():
    campaign = Campaign("lena", 17)
    campaign._floor = FloorFiveGame("lena", 17, carry())
    campaign.play("inspect")
    campaign.play("radio_true")
    while not campaign._floor.finished:
        ids = [o.id for o in campaign._floor.options()]
        action = next((a for a in ids if a.startswith("activate:")), "radio_true")
        campaign.play(action if action in ids else "wait")
    campaign.play(NEXT_FLOOR)
    assert isinstance(campaign._floor, FloorSixGame)
    lies = deepcopy(campaign._floor.state.flags["f05.lies"])
    assert lies and all(liar == "victor" for liar, _ in lies)
    while not campaign._floor.finished:
        ids = [o.id for o in campaign._floor.options()]
        campaign.play("token:lena" if "token:lena" in ids else "wait")
    campaign.play(NEXT_FLOOR)
    assert isinstance(campaign._floor, FloorSevenGame)
    assert campaign._floor.state.flags["f05.lies"] == lies
    present = next(
        o["id"] for o in campaign.view()["options"] if o["id"].startswith("present_evidence:")
    )
    assert any(e.type == "evidence_presented" for e in campaign.play(present))
