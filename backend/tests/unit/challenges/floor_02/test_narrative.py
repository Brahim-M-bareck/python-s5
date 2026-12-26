"""Étage 2 : répliques du scénario, remplaçants, accords et typographie."""

import json
import re
from collections import Counter
from random import Random

import pytest

from axiome.features.challenges_floors.floor_02 import desk, dialogue, dossier, narrative
from axiome.features.challenges_floors.floor_02 import lines as texts
from axiome.features.challenges_floors.floor_02.engine import FloorTwoGame
from axiome.features.challenges_floors.floor_02.projection import player_view
from axiome.features.challenges_floors.floor_02.state import CHARACTERS

from .helpers import (
    PAIRS,
    TRIOS,
    as_character,
    carry,
    desk_game,
    do,
    find,
    game_with_copy,
    lines,
    play_through,
    turn,
)

GROUPS = [CHARACTERS, *TRIOS, *PAIRS]


def letter_game(kind: str, player: str = "victor", *survivors: str) -> FloorTwoGame:
    """Partie au bureau dont la lettre tentante est de cette nature."""
    for seed in range(100):
        game = desk_game(player, seed, *survivors)
        if any(d.kind == kind for d in game.state.documents):
            game.state.turn = 2  # au premier tour, quelqu'un parle aussi des chaises
            return game
    raise AssertionError(kind)


# ---------------------------------------------------------------- moments du scénario


def test_emma_reads_the_tell_of_adrian() -> None:
    game = desk_game("victor")
    events = desk.announce(game.state, "adrian", find(game, "register"), as_true=False)
    assert lines(events) == ["Ce registre est faux.", "Tu tournes le dos à la porte, Adrian."]
    assert [e.type for e in events] == ["announced", "line", "gesture", "line"]


def test_lena_asks_if_her_file_was_read() -> None:
    for seed in range(50):
        game = FloorTwoGame("victor", seed, carry())
        if game.state.subject_of["adrian"] == "lena":
            break
    choices = {"victor": "keep_file", "lena": "return_file", "emma": "return_file"}
    events = dossier.resolve_turn(game.state, choices | {"adrian": "return_file"})
    said = [(e.actor, e.text) for e in events if e.type == "line"]
    start = next(
        i for i, (who, _) in enumerate(said) if who == "lena" and said[i + 1][0] == "adrian"
    )
    for offset, (who, key) in enumerate(
        [("lena", "ask_seal"), ("adrian", "return_sealed"), ("lena", "trust_seal")]
    ):
        variants = {narrative.typeset(text) for text, _ in texts.LINES[key][who]}
        assert said[start + offset][0] == who and said[start + offset][1] in variants


@pytest.mark.parametrize(
    ("kind", "adrian", "lena"),
    [
        ("resignation", "Démission. Affaire classée.", "Cette lettre n’accuse personne."),
        ("death", "Décès. Affaire classée.", "Cet acte n’accuse personne."),
    ],
)
def test_temptation(kind: str, adrian: str, lena: str) -> None:
    game = letter_game(kind)
    events = turn(game, adrian=do("deposit", find(game, kind, False)))
    assert lines(events) == [adrian, f"{lena} C’est ce qui me gêne."]


def test_objection_is_never_repeated() -> None:
    game = letter_game("resignation")
    letter = find(game, "resignation", False)
    first = lines(turn(game, adrian=do("deposit", letter)), "lena")
    game.state.proposals.clear()
    second = lines(turn(game, emma=do("deposit", letter)), "lena")
    assert len(first) == 1 and second == []


def test_photo_shows_the_clock_whatever_the_outcome() -> None:
    for seed in range(30):
        events = play_through(FloorTwoGame("emma", seed, carry()), as_character)
        captions = [e.text for e in events if e.type == "caption"]
        assert sum("03:17" in caption for caption in captions) == 1


def test_last_place_is_only_offered_while_it_is_free() -> None:
    asked = 0
    questions = {
        narrative.typeset(text)
        for script in texts.EXCHANGES["last_place"]
        for _, text, _ in script[0]
    }
    for seed in range(300):
        game = FloorTwoGame("emma", seed, carry())
        while not game.finished:
            if questions & set(lines(game.play(as_character(game)))):
                asked += 1
                assert game.state.free_places == 1 and game.state.archived
                assert any(o.id.startswith("deposit") for o in game.options())
    assert asked > 120


# ---------------------------------------------------------------- absents


@pytest.mark.parametrize("survivors", GROUPS)
@pytest.mark.parametrize("key", ["opening", "last_place", "reveal"])
def test_exchanges_only_use_people_who_are_present(survivors: tuple[str, ...], key: str) -> None:
    for script in texts.EXCHANGES[key]:
        speakers = [e.actor for e in dialogue.play_script(script, survivors)]
        assert set(speakers) <= set(survivors)
        assert len(speakers) == len(set(speakers)), "personne ne se répond à lui-même"
        assert len(speakers) >= 2, "une question reçoit toujours une réponse"


def test_an_answer_without_a_question_is_dropped() -> None:
    assert dialogue.play_script(texts.EXCHANGES["reveal"][0], ["victor"]) == []


@pytest.mark.parametrize("player", CHARACTERS)
def test_no_line_is_said_twice(player: str) -> None:
    for seed in range(150):
        rng = Random(seed)
        game = FloorTwoGame(player, seed, carry())
        events = play_through(game, lambda g, rng=rng: rng.choice(g.options()).id)
        said = Counter((e.actor, e.text) for e in events if e.type == "line")
        assert max(said.values()) == 1, said.most_common(1)


def test_pair_never_talks_about_signing() -> None:
    for survivors in PAIRS:
        for seed in range(80):
            rng = Random(seed)
            game = FloorTwoGame(survivors[0], seed, carry(*survivors))
            events = play_through(game, lambda g, rng=rng: rng.choice(g.options()).id)
            text = " ".join(lines(events)).lower()
            assert not re.search(r"\bsign(e|ez)\b", text)


# ---------------------------------------------------------------- savoir du joueur


def test_player_confesses_only_once_the_document_is_known() -> None:
    confession = "C’est mon nom. Signez."
    for is_known in (False, True):
        game = game_with_copy("register", "adrian")
        register = find(game, "register")
        if is_known:
            game.state.verified["adrian"].add(register.id)  # appris dans un dossier
        said = lines(turn(game, adrian=do("deposit", register)))
        assert (confession in said) is is_known


def test_lena_player_does_not_comment_a_letter_she_has_not_read() -> None:
    game = letter_game("resignation", "lena")
    events = turn(game, adrian=do("deposit", find(game, "resignation", False)))
    assert lines(events, "lena") == [] and len(lines(events, "emma")) == 1


# ---------------------------------------------------------------- forme


def test_words_agree_with_the_document() -> None:
    game = desk_game("emma")
    photo, register = find(game, "photo"), find(game, "register")
    labels = {o.id: o.label for o in game.options()}
    assert labels[do("claim_false", photo)] == "La déclarer fausse"
    assert labels[do("claim_false", register)] == "Le déclarer faux"
    assert narrative.lost_reason("deposited", photo, "victor") == "Victor l’a déposée en premier."


def test_numbers_are_written_with_a_real_minus_sign() -> None:
    assert [narrative.signed(n) for n in (1, 0, -1)] == ["+1", "0", "−1"]


@pytest.mark.parametrize("survivors", GROUPS)
def test_every_text_follows_french_typography(survivors: tuple[str, ...]) -> None:
    for seed in range(40):
        rng = Random(seed)
        game = FloorTwoGame(survivors[seed % len(survivors)], seed, carry(*survivors))
        events = game.start()
        while not game.finished:
            events += game.play(rng.choice(game.options()).id)
            _check_typography(json.dumps(player_view(game), ensure_ascii=False))
        for event in events:
            _check_typography(f"{event.text} {event.data.get('reason')} {event.data.get('text')}")


def _check_typography(text: str) -> None:
    """Pas d'apostrophe droite, d'espace sécable devant un signe, ni d'accolade oubliée."""
    assert "'" not in text
    assert not re.search(r" [?!:;»]|« ", text), text
    assert not re.search(r"\{\w+\}", text), text
