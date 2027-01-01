"""R-02 : la campagne passe d'un étage à l'autre par le registre, sans connaître les règles."""

from random import Random

import pytest

from axiome.features.challenges_floors.common.options import IllegalAction
from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR, Campaign
from axiome.features.challenges_floors.session.floors import REGISTRY, entry_for


def _play_until_summary(game: Campaign, rng: Random) -> None:
    for _ in range(200):
        view = game.view()
        if view.get("summary"):
            return
        game.play(rng.choice(view["options"])["id"])
    raise AssertionError("l'étage ne se termine pas")


def test_every_floor_type_declares_how_it_is_seen_and_left():
    for floor_type, entry in REGISTRY.items():
        assert callable(entry.view), floor_type
        assert callable(entry.can_leave), floor_type


def test_unregistered_floor_is_a_clear_error():
    with pytest.raises(LookupError, match="non enregistré"):
        entry_for(object())  # type: ignore[arg-type]


def test_campaign_climbs_through_the_registry_and_keeps_the_version_stream():
    rng = Random(7)
    game = Campaign("lena", seed=7)
    assert game.floor_number == 1
    with pytest.raises(IllegalAction):
        game.play(NEXT_FLOOR)  # étage 1 pas terminé

    for expected_next in (2, 3):
        _play_until_summary(game, rng)
        if not game.can_continue:
            pytest.skip("joueur éliminé avec cette graine")
        before = game.version
        game.play(NEXT_FLOOR)
        assert game.floor_number == expected_next
        assert game.version == before + 1
        assert game.view()["floor"] == expected_next


def test_structured_intents_are_refused_before_floor_three():
    with pytest.raises(IllegalAction, match="étage 3"):
        Campaign("victor", seed=1).play({"kind": "talk", "target": "lena"})


def test_floor_three_hands_over_to_floor_four_without_a_next_floor_action():
    from axiome.features.challenges_floors.session.floors import REGISTRY as registry
    from axiome.features.challenges_floors.session.social_floors import Floor3Game, Floor4Game

    previous = {"characters": [{"id": r} for r in ("victor", "lena", "adrian", "emma")]}
    game = Campaign("emma", seed=3)
    game._floor = Floor3Game("emma", previous, game_id="f3-test", base_version=10)
    assert registry[Floor3Game].auto_advance
    turns = 0
    while game.floor_number == 3 and not game._floor.finished:
        game.play({"kind": "floor3_turn", "choice": "keep_reward"})
        turns += 1
        assert game.version == 10 + turns
    assert turns <= 5
    if game._floor.number == 3:  # the player was eliminated at expiration: game over (D02)
        assert game._floor.player_eliminated and not game.can_continue
        return
    assert isinstance(game._floor, Floor4Game)  # normal transition, no next_floor (D13)
    assert game.view()["floor"] == 4
    with pytest.raises(IllegalAction):
        game.play({"kind": "floor3_turn", "choice": "cooperate"})


class _AlwaysKeep:
    """Agents that never cooperate, never pledge and never move (forces expiration)."""

    def floor3_choice(self, *args):
        return "keep_reward"

    def should_pledge_floor3(self, *args):
        return False

    def floor3_destination(self, *args):
        return None


def test_player_eliminated_on_floor_three_ends_the_campaign():
    from axiome.features.challenges_floors.session.social_floors import Floor3Game

    previous = {"characters": [{"id": r} for r in ("victor", "lena", "adrian", "emma")]}
    game = Campaign("emma", seed=3)
    game._floor = Floor3Game("emma", previous, game_id="f3-out", base_version=0)
    game._floor.table.service.agents = _AlwaysKeep()
    for _ in range(5):
        game.play({"kind": "floor3_turn", "choice": "keep_reward"})
    # Everyone tied at 0 points, equal INT and CR: the last role (emma, the player) goes.
    assert game.floor_number == 3 and game._floor.player_eliminated
    assert not game.can_continue
    with pytest.raises(IllegalAction):
        game.play(NEXT_FLOOR)
