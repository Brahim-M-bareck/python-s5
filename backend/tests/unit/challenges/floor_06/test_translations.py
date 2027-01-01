"""Chaque phrase française que l'étage 6 peut envoyer a sa version anglaise et arabe."""

import pytest

from axiome.features.challenges_floors.common.text import Message
from axiome.features.challenges_floors.floor_06 import narrative
from axiome.features.challenges_floors.floor_06.projection import player_view
from axiome.features.challenges_floors.session.router import (
    _events_to_json,
    _view_to_json,
    translator,
)
from axiome.features.challenges_floors.translations.floor_06 import TEXTS as FLOOR_SIX

from .helpers import SURVIVOR_SETS, game, good_faith

CONSTANTS = [
    value
    for name, value in vars(narrative).items()
    if name.isupper() and isinstance(value, str) and name != "LETTER"
]


def test_every_template_of_the_narrative_is_translated():
    labels = list(narrative.WAIT_TEXT)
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
                events = g.play(good_faith(g))


@pytest.mark.parametrize("player", ["victor", "emma"])
def test_failure_and_elimination_are_translated(player):
    g = game(player, integrity=20)
    g.state.config = type(g.state.config)(max_turns=1)
    events = g.play("wait")
    sent = [_view_to_json(player_view(g)), _events_to_json(events, player)]
    assert _french_left(sent) == []
    assert g.state.eliminated_here


def _messages(value):
    if isinstance(value, Message):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _messages(v)
    elif isinstance(value, list | tuple):
        for v in value:
            yield from _messages(v)


@pytest.mark.parametrize("player", ["lena", "emma"])
def test_arabic_agrees_with_a_feminine_player(player):
    """Une phrase dont l'arabe s'accorde avec « vous » reçoit toujours le prénom du joueur."""
    agreeing = {fr for fr, (_, ar) in FLOOR_SIX.items() if "[you:" in ar}
    for survivors in [s for n in (1, 2, 4) for s in SURVIVOR_SETS[n] if player in s]:
        g = game(player, survivors, tokens={player: 1})
        sent: list = list(g.start())
        while True:
            sent += [player_view(g), [o.label for o in g.options()], [o.hint for o in g.options()]]
            if g.finished:
                break
            ids = [o.id for o in g.options()]  # toutes les sortes d'actions, tour après tour
            sent += g.play(ids[g.state.turn % len(ids)])
        texts = [m for e in sent for m in _messages(getattr(e, "text", e))]
        wrong = [m.template for m in texts if m.template in agreeing and "you" not in m.params]
        assert wrong == [], (player, survivors)


# Impératifs arabes au masculin : une action proposée au joueur ne doit pas en commencer un
# sans choix [you:..|..] (sinon Lena et Emma reçoivent un ordre au masculin).
IMPERATIVES = ("امنح", "استخدم", "تنازل", "ادفع", "خذ")
LABELS = [
    narrative.CLAIM_SELF,
    narrative.CLAIM_OTHER,
    narrative.GIVE,
    narrative.TOKEN_SELF,
    narrative.TOKEN_OTHER,
    narrative.FUND,
]


def test_option_labels_are_not_masculine_orders():
    for french in LABELS:
        arabic = FLOOR_SIX[french][1]
        assert "[you:" in arabic or not arabic.startswith(IMPERATIVES), french
