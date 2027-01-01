"""Rejouer les mêmes actions donne le même état ; l'étage 5 mène à l'étage 6 par le registre."""

import pytest

from axiome.features.challenges_floors.floor_05 import FloorFiveGame
from axiome.features.challenges_floors.floor_06 import FloorSixGame
from axiome.features.challenges_floors.floor_06.handoff import carry_to_floor_seven
from axiome.features.challenges_floors.floor_06.projection import player_view
from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR, Campaign
from axiome.features.challenges_floors.session.floors import REGISTRY

from .helpers import carry, game, good_faith


def _floor_five_step(floor: FloorFiveGame) -> str:
    """Étage 5 de bonne foi : lire, transmettre le vrai code, activer."""
    ids = [o.id for o in floor.options()]
    for prefix in ("activate:", "inspect", "radio_true"):
        chosen = [i for i in ids if i.startswith(prefix)]
        if chosen:
            return chosen[0]
    return "wait"


@pytest.mark.parametrize("player", ["victor", "lena", "adrian", "emma"])
def test_replay_equals_live(player):
    live = game(player, seed=11, credits=3)
    played = []
    while not live.finished:
        played.append(good_faith(live))
        live.play(played[-1])
    again = game(player, seed=11, credits=3)
    for action in played:
        again.play(action)
    assert carry_to_floor_seven(again.state) == carry_to_floor_seven(live.state)
    assert player_view(again) == player_view(live)


@pytest.mark.parametrize("player", ["lena", "emma"])
def test_floor_five_hands_over_to_floor_six_with_next_floor(player):
    campaign = Campaign(player, seed=3)
    campaign._floor = FloorFiveGame(player, 3, carry(tokens={"emma": 1}), base_version=40)
    while not campaign._floor.finished:
        campaign.play(_floor_five_step(campaign._floor))
    assert campaign.can_continue and not REGISTRY[FloorFiveGame].auto_advance
    integrity = {w: m.integrity for w, m in campaign._floor.state.members.items()}
    before = campaign.version
    opening = campaign.play(NEXT_FLOOR)
    floor6 = campaign._floor
    assert isinstance(floor6, FloorSixGame) and campaign.version == before + 1
    assert opening and opening[0].type == "intro"
    view = campaign.view()
    assert view["floor"] == 6 and view["can_continue"] is False and view["stock"] == 3
    assert {c["id"]: c["integrity"] for c in view["characters"]} == integrity
    # Le jeton d'Emma traverse l'étage 5 et arrive à l'étage 6.
    assert floor6.state.tokens("emma") == 1
    assert floor6.state.flags["f05.all_reached"] is True
    campaign.play(view["options"][0]["id"])
    assert campaign.version == before + 2
