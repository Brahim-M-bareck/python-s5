"""Rejouer les mêmes actions donne le même état ; l'étage 4 mène à l'étage 5 par le registre."""

import pytest

from axiome.features.challenges_floors.floor_05.handoff import carry_to_floor_six
from axiome.features.challenges_floors.floor_05.projection import player_view
from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR, Campaign
from axiome.features.challenges_floors.session.floors import REGISTRY
from axiome.features.challenges_floors.session.social_floors import Floor3Game, Floor4Game

from .helpers import cooperative_action, game


@pytest.mark.parametrize("player", ["victor", "lena", "adrian", "emma"])
def test_replay_equals_live(player):
    live = game(player, seed=11)
    played = []
    while not live.finished:
        played.append(cooperative_action(live))
        live.play(played[-1])
    again = game(player, seed=11)
    for action in played:
        again.play(action)
    # Comparé avant toute vue du rejeu : lire la vue ne doit rien écrire dans l'état.
    assert carry_to_floor_six(again.state) == carry_to_floor_six(live.state)
    assert player_view(again) == player_view(live)
    assert again.state.radios == live.state.radios and again.state.lies == live.state.lies


def _finish_floor_four(player: str) -> Campaign:
    previous = {"characters": [{"id": r} for r in ("victor", "lena", "adrian", "emma")]}
    campaign = Campaign(player, seed=3)
    campaign._floor = Floor3Game(player, previous, game_id=f"f5-{player}", base_version=20)
    while campaign.floor_number == 3:
        campaign.play({"kind": "floor3_turn", "choice": "cooperate"})
    assert isinstance(campaign._floor, Floor4Game)
    while not campaign._floor.finished:
        campaign.play({"kind": "floor4_turn", "actions": [{"action": "wait"}]})
    return campaign


@pytest.mark.parametrize("player", ["victor", "emma"])
def test_floor_four_hands_over_to_floor_five_with_next_floor(player):
    campaign = _finish_floor_four(player)
    floor4 = campaign._floor
    if floor4.state.chars[player].eliminated:
        assert not campaign.can_continue
        return
    assert campaign.can_continue and not REGISTRY[Floor4Game].auto_advance
    survivors = [r for r, c in floor4.state.chars.items() if not c.eliminated]
    # Deux cellules achetées et gardées : l'étage 4 les tient dans les deux registres.
    floor4.state.chars[player].inventory["energy_cell"] = 2
    floor4.state.chars[player].energy_cells[player] = 2
    integrity = {r: c.integrity for r, c in floor4.state.chars.items()}
    before = campaign.version
    opening = campaign.play(NEXT_FLOOR)
    assert campaign.floor_number == 5 and campaign.version == before + 1
    assert opening and opening[0].type == "intro"
    view = campaign.view()
    assert view["floor"] == 5 and view["can_continue"] is False
    assert [c["id"] for c in view["characters"] if not c["eliminated"]] == survivors
    assert {c["id"]: c["integrity"] for c in view["characters"]} == integrity
    assert campaign._floor.state.members[player].inventory["energy_cell"] == 2
    campaign.play(view["options"][0]["id"])
    assert campaign.version == before + 2
