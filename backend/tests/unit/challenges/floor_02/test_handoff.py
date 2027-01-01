"""Floor 2 exit contract (R-05): one relation type from floor 3 on, same impressions."""

import json

import pytest

from axiome.features.challenges_floors.common.bonds import impression as level_impression
from axiome.features.challenges_floors.common.social.models import Relations, impression
from axiome.features.challenges_floors.floor_02.handoff import LEVEL_TO_RELATION, relation
from axiome.features.challenges_floors.session.campaign import Campaign
from axiome.features.challenges_floors.session.social_floors import Floor3Game


@pytest.mark.parametrize("level", sorted(LEVEL_TO_RELATION))
def test_every_floor_two_level_keeps_its_impression_on_floor_three(level: int) -> None:
    assert impression(Relations(**relation(level))) == level_impression(level)


def test_levels_outside_the_scale_are_clamped() -> None:
    assert relation(9) == relation(3) and relation(-9) == relation(-3)


def test_no_relation_number_reaches_the_floor_three_view() -> None:
    previous = {"characters": [{"id": r} for r in ("victor", "lena", "adrian", "emma")]}
    game = Campaign("lena", seed=1)
    game._floor = Floor3Game("lena", previous, game_id="r05", base_version=0)
    sent = json.dumps(game.view())
    for key in ("trust", "affinity", "suspicion", "hostility", "relations"):
        assert f'"{key}"' not in sent
