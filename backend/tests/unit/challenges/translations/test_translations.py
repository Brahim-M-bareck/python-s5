"""Aucune phrase du jeu ne doit rester sans traduction, et aucune ne doit changer l'énigme."""

import re
from collections.abc import Iterator
from random import Random
from typing import Any

import pytest

from axiome.features.challenges_floors.common.characters import CHARACTERS, PUBLIC_PROFILES
from axiome.features.challenges_floors.common.text import Message
from axiome.features.challenges_floors.common.translate import LANGUAGES
from axiome.features.challenges_floors.floor_01 import narrative as floor_01
from axiome.features.challenges_floors.floor_02 import lines, narrative, scenes
from axiome.features.challenges_floors.floor_03 import rules as floor_03
from axiome.features.challenges_floors.session.campaign import Campaign
from axiome.features.challenges_floors.session.router import (
    _events_to_json,
    _view_to_json,
    translator,
)
from axiome.features.challenges_floors.translations import DICTIONARIES

ALL = [(key, texts) for dictionary in DICTIONARIES for key, texts in dictionary.items()]
ARABIC = re.compile("[\u0600-\u06ff]")
# Mots qu'une traduction peut utiliser sans que le français les montre : la personne à qui
# l'on parle, la nature du document et les mots de la lettre qui n'accuse personne.
EXTRA = {"you", "doc", "name", "mention", "lettre"}
MOODS = {"neutral", "smile", "angry", "scared", "wary", "sad", "betrayal", "resigned"}


def strings(value: Any) -> Iterator[str]:
    """Tous les textes d'une structure, à toutes les profondeurs."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from strings(item)


def blanks(text: str) -> set[str]:
    """Noms des trous et des choix d'un modèle."""
    return set(re.findall(r"[{\[](\w+)", text))


def plain(value: Any) -> Iterator[str]:
    """Textes envoyés seuls. Ceux qui partent en trois langues doivent être complets."""
    if isinstance(value, dict):
        if set(value) == {"fr", *LANGUAGES}:
            assert all(value.values()), value
            assert not re.search(r"[{}\[\]|]", "".join(value.values())), value
            return
        for item in value.values():
            yield from plain(item)
    elif isinstance(value, list):
        for item in value:
            yield from plain(item)
    elif isinstance(value, str):
        assert not isinstance(value, Message)
        yield value


@pytest.mark.parametrize(
    "texts",
    [
        PUBLIC_PROFILES,
        floor_01.LINES,
        floor_01.MEMORIES,
        floor_01.PERSONAL_OBJECTS,
        floor_01.POINT_REASONS,
        lines.LINES,
        list(lines.PAIR_LINES.values()),
        lines.TELLS,
        lines.TELL_REMARKS,
        lines.EXCHANGES,
        narrative.MEMORIES,
        narrative.TITLES,
        narrative.TRUE_TEXTS,
        narrative.FALSE_TEXTS,
        narrative.DESK_DECISIONS,
        narrative.LOST_REASONS,
        narrative.POINT_REASONS,
        scenes.ARCHIVIST,
        scenes.AWAKENINGS,
        scenes.CONFESSION_STAMPS,
        floor_03.CHARACTER_CLUE,
        [floor_03.PUBLIC_POSITION_3_CLUE, floor_03.ADRIAN_DECEPTION_TEXT],
    ],
)
def test_every_written_text_is_translated(texts: Any) -> None:
    ignored = MOODS | set(CHARACTERS)
    assert [t for t in strings(texts) if t not in ignored and not translator.knows(t)] == []


@pytest.mark.parametrize("player", CHARACTERS)
def test_nothing_french_is_sent_alone_during_real_games(player: str) -> None:
    """Un texte envoyé seul est un identifiant : il n'a ni espace, ni ponctuation."""
    for seed in range(12):
        rng, game = Random(seed), Campaign(player, seed)
        events = game.start()
        while True:
            view = game.view()
            if view["floor"] in (3, 4):
                # Les étages sociaux passent aussi par le traducteur (R-06).
                for reply in (_view_to_json(view), _events_to_json(events, player)):
                    for text in plain(reply):
                        assert not re.search(r"[a-zà-ÿ]{3,} [a-zà-ÿ]{3,}", text), text
                break
            for reply in (_view_to_json(view), _events_to_json(events, player)):
                for text in plain(reply):
                    assert re.fullmatch(r"[\w:.+−-]*", text), text
            if view["summary"] and not game.can_continue:
                break
            action = "next_floor" if view["summary"] else rng.choice(view["options"])["id"]
            events = game.play(action)


@pytest.mark.parametrize(("french", "texts"), ALL)
def test_a_translation_only_uses_known_blanks(french: str, texts: tuple[str, str]) -> None:
    for text in texts:
        assert blanks(text) <= {name.lower() for name in blanks(french)} | EXTRA
    assert ARABIC.search(texts[1]) or not re.search("[a-zA-Z]{2}", re.sub(r"{\w+}", "", french))


def test_the_riddle_of_five_and_four_survives_in_every_language() -> None:
    words = {"en": (("five", "5"), ("four", "4")), "ar": (("خمس", "5"), ("أربع", "4"))}
    for kind, text in narrative.TRUE_TEXTS.items():
        true = translator.localize_all(text)
        for language, (five, _) in words.items():
            assert any(word in true[language].lower() for word in five), kind
    for text in narrative.FALSE_TEXTS.values():
        false = translator.localize_all(text)
        for language, (five, four) in words.items():
            assert any(word in false[language].lower() for word in four), text
            assert not any(word in false[language].lower() for word in five), text


@pytest.mark.parametrize("player", CHARACTERS)
def test_social_talk_lines_are_sent_in_three_languages(player: str) -> None:
    """Every line a floor 3 character says to the player is translated, with agreement."""
    from axiome.features.challenges_floors.session.repositories import InMemoryRepository
    from axiome.features.challenges_floors.session.social_service import CampaignService

    service = CampaignService(llm_adapter=None, repository=InMemoryRepository())
    session = service.create_session(player)
    for target in [role for role in CHARACTERS if role != player]:
        for topic in ("offer_clue", "request_clue", "cooperate", None):
            reply = service.talk(session.session_id, target, topic=topic)
            text = reply["message"]["text"]
            assert translator.knows(text), text
            sent = _view_to_json({"player_role": player, "text": text})["text"]
            assert set(sent) == {"fr", *LANGUAGES}
            assert ARABIC.search(sent["ar"]) and not re.search(r"[\[\]{}|]", sent["ar"])
