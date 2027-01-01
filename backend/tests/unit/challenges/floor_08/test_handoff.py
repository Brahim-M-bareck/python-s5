"""F07→F08, sortie F08→contrat F09 sans faux étage, conservation de toutes les ressources."""

import json
from copy import deepcopy
from dataclasses import asdict

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.floor_07 import FloorSevenGame
from axiome.features.challenges_floors.floor_07.handoff import carry_to_floor_eight
from axiome.features.challenges_floors.floor_08 import FloorEightGame
from axiome.features.challenges_floors.floor_08.handoff import carry_to_floor_nine
from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR, Campaign

from .helpers import CHARACTERS, SURVIVOR_SETS, carry, game, quiet_agents


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_registry_transition_preserves_full_carry_and_version(n):
    for survivors in SURVIVOR_SETS[n]:
        player = survivors[-1]
        campaign = Campaign(player, 17)
        previous = FloorSevenGame(player, 17, carry(survivors), base_version=70)
        campaign._floor = previous
        with pytest.raises(IllegalAction):
            campaign.play(NEXT_FLOOR)
        for _ in range(5):
            campaign.play("wait")
        campaign.play("abstain")
        if previous.player_eliminated:
            assert not campaign.can_continue
            continue
        outgoing = carry_to_floor_eight(previous.state)
        version = campaign.version
        campaign.play(NEXT_FLOOR)
        assert isinstance(campaign._floor, FloorEightGame)
        assert campaign.version == version + 1
        assert campaign._floor.state.turn == 1
        assert campaign._floor.state.flags == outgoing["flags"]
        assert {who: asdict(m) for who, m in campaign._floor.state.members.items()} == outgoing[
            "characters"
        ]
        assert campaign._floor.state.read_log == {}
        assert campaign._floor.state.publications == {}


def test_convicted_eliminated_player_cannot_enter_eight(monkeypatch):
    from axiome.features.challenges_floors.floor_07 import agents

    incoming = carry(integrity=30)
    incoming["flags"]["f05.lies"] = [["emma", "victor"]]
    campaign = Campaign("emma", 17)
    campaign._floor = FloorSevenGame("emma", 17, incoming)
    monkeypatch.setattr(agents, "choose", lambda state, who: (
        "accuse:emma:f5ev" if state.ballot else "wait"
    ))
    campaign.play("present_evidence:f5ev")
    for _ in range(4):
        campaign.play("wait")
    campaign.play("abstain")
    assert campaign._floor.player_eliminated and not campaign.can_continue
    with pytest.raises(IllegalAction):
        campaign.play(NEXT_FLOOR)


@pytest.mark.parametrize("success", [False, True])
def test_outgoing_carry_keeps_only_real_publications_with_frozen_audience(monkeypatch, success):
    quiet_agents(monkeypatch, {(1, "victor"): "grant_file_access:emma"})
    g = game(integrity=100)
    incoming_flags = deepcopy(g.state.flags)
    g.play("read_file:emma")
    g.play("read_file:victor")
    g.play("publish_file:emma")
    if success:
        for who in CHARACTERS[:3]:
            g.play(f"activate_station:station_{who}")
    else:
        while not g.finished:
            g.play("wait")
    result = carry_to_floor_nine(g.state)
    assert result["characters"] == {who: asdict(m) for who, m in g.state.members.items()}
    assert all(result["flags"][key] == value for key, value in incoming_flags.items())
    flags = result["flags"]
    assert flags["f08.emergency_exit"] is not success
    assert flags["f08.read_log"]["emma"] == ["victor", "emma"]
    assert flags["f08.access_grants"]["victor"] == ["emma"]
    assert flags["f08.publications"] == [{
        "owner": "emma", "content_version": "f08_dossiers_v1", "turn": 3,
        "audience": list(CHARACTERS),
    }]
    assert json.loads(json.dumps(result)) == result
    result["characters"]["emma"]["inventory"].clear()
    result["flags"]["f05.lies"].clear()
    result["flags"]["f08.access_grants"]["victor"].clear()
    assert g.state.members["emma"].inventory["energy_cell"] == 2
    assert g.state.flags == incoming_flags
    assert g.state.access_grants["victor"] == {"emma"}
    campaign = Campaign("emma", 17)
    campaign._floor = g
    assert not campaign.can_continue
    with pytest.raises(IllegalAction):
        campaign.play(NEXT_FLOOR)
