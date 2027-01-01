"""Chaque phrase française que l'étage 5 peut envoyer a sa version anglaise et arabe."""

import pytest

from axiome.features.challenges_floors.floor_05 import narrative
from axiome.features.challenges_floors.floor_05.projection import player_view
from axiome.features.challenges_floors.session.router import (
    _events_to_json,
    _view_to_json,
    translator,
)

from .helpers import SURVIVOR_SETS, cooperative_action, game

CONSTANTS = [
    value
    for name, value in vars(narrative).items()
    if name.isupper() and isinstance(value, str) and name != "LETTER"
]


def test_every_template_of_the_narrative_is_translated():
    labels = [text for pair in narrative.OPTION_TEXT.values() for text in pair]
    assert [t for t in CONSTANTS + labels if not translator.knows(t)] == []


def _french_left(value) -> list[str]:
    """Textes envoyés seuls avec des mots français : il n'en faut aucun."""
    if isinstance(value, dict):
        if set(value) == {"fr", "en", "ar"}:
            return []
        return [t for v in value.values() for t in _french_left(v)]
    if isinstance(value, list):
        return [t for v in value for t in _french_left(v)]
    if isinstance(value, str) and " " in value:
        return [value]
    return []


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_real_games_send_nothing_untranslated(n):
    for survivors in SURVIVOR_SETS[n]:
        for player in survivors:
            g = game(player, survivors)
            events = g.start()
            while True:
                view = player_view(g)
                sent = [_view_to_json(view), _events_to_json(events, player)]
                assert _french_left(sent) == [], (player, survivors)
                if g.finished:
                    break
                events = g.play(cooperative_action(g))


@pytest.mark.parametrize("player", ["victor", "emma"])
def test_failure_and_elimination_are_translated(player):
    g = game(player, integrity=20)
    g.state.config = type(g.state.config)(max_turns=1)
    events = g.play("wait")
    sent = [_view_to_json(player_view(g)), _events_to_json(events, player)]
    assert _french_left(sent) == []
    assert g.state.eliminated_here
