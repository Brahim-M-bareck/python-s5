"""Étage 2 : gestes remarqués, silence, souvenirs de l'étage 1, vote et variantes."""

import re
from collections import Counter

import pytest

from axiome.features.challenges_floors.common.text import typeset
from axiome.features.challenges_floors.floor_02 import actions, desk, scenes
from axiome.features.challenges_floors.floor_02.engine import FloorTwoGame
from axiome.features.challenges_floors.floor_02.lines import LINES, PAIR_LINES, TELL_REMARKS
from axiome.features.challenges_floors.floor_02.projection import player_view
from axiome.features.challenges_floors.floor_02.state import CHARACTERS, Event, Fate, Phase

from .helpers import (
    PAIRS,
    TRIOS,
    as_character,
    blind,
    carry,
    desk_game,
    do,
    find,
    lines,
    passive,
    play_through,
    turn,
)

LEFT = {("victor", "emma")}
LIES = {("adrian", "lena")}


def says(event: Event, key: str) -> bool:
    """Vrai si cette réplique est une variante de `key`, dite par son personnage."""
    texts = [typeset(text) for text, _ in LINES[key][event.actor]]
    patterns = [re.sub(r"\\{\w+\\}", ".*", re.escape(text)) for text in texts]
    return any(re.fullmatch(pattern, event.text) for pattern in patterns)


def failed_game(player: str, forgers: tuple[str, ...] = (), **past) -> FloorTwoGame:
    """Partie dont le bureau vient de fermer, juste avant le vote."""
    game = FloorTwoGame(player, 3, carry(**past))
    game.state.phase = Phase.VOTE
    game.state.success = False
    if forgers:
        game.state.archived.append(next(d for d in game.state.documents if d.owner is None))
        game.state.forger_pair = forgers
    return game


# ---------------------------------------------------------------- gestes et silence


@pytest.mark.parametrize("player", CHARACTERS)
def test_lies_of_the_player_are_noticed_twice_at_most(player: str) -> None:
    game = desk_game(player)
    state = game.state
    state.verified[player] |= {d.id for d in state.documents}
    remarks = []
    for document in state.documents:
        events = desk.announce(state, player, document, as_true=not document.is_true)
        gesture = [e.type for e in events].index("gesture")
        remarks += events[gesture + 1 :]
    assert len(remarks) == state.config.tell_remarks
    assert len({e.actor for e in remarks}) == 2 and player not in {e.actor for e in remarks}
    for remark in remarks:
        assert not re.search("faux|fausse|authentique|vrai|document", remark.text)


def test_other_liars_are_left_alone_except_adrian() -> None:
    game = desk_game("emma")
    plan = find(game, "plan")
    assert desk.announce(game.state, "victor", plan, as_true=False)[-1].type == "gesture"


def test_an_honest_player_is_never_remarked() -> None:
    game = desk_game("lena")
    desk.announce(game.state, "lena", find(game, "photo"), as_true=False)  # ne l'a pas lue
    assert game.state.tell_remarks == 0


def test_a_silent_player_is_called_out_once() -> None:
    called = 0
    for seed in range(60):
        game = FloorTwoGame("lena", seed, carry())
        events = play_through(game, passive)
        remarks = [e for e in events if e.type == "line" and e.target == "lena"]
        remarks = [e for e in remarks if e.actor != "lena" and says(e, "silence")]
        assert len(remarks) <= 1
        called += len(remarks)
    assert called >= 50


def test_acting_resets_the_silence() -> None:
    game = desk_game("lena")
    for action in (actions.WAIT, actions.WAIT, do("examine", find(game, "photo"))):
        game.play(action)
    assert game.state.silent_turns == 0 and "silence" not in game.state.beats


@pytest.mark.parametrize("player", CHARACTERS)
def test_someone_else_counts_the_chairs_on_the_first_turn(player: str) -> None:
    game = desk_game(player)
    (remark,) = [e for e in turn(game) if e.type == "line"]
    assert says(remark, "five_chairs") and remark.actor == ("emma" if player == "lena" else "lena")
    game.state.turn = 2
    assert lines(turn(game)) == []


# ---------------------------------------------------------------- souvenirs de l'étage 1


def opening(player: str, *survivors: str, **past) -> list[Event]:
    """Scène d'ouverture après ces événements de l'étage 1."""
    return FloorTwoGame(player, 5, carry(*survivors, **past)).start()


@pytest.mark.parametrize(
    ("player", "past", "speaker", "target", "key"),
    [
        ("lena", {"left": LEFT}, "emma", "victor", "left_behind"),
        ("emma", {"left": LEFT}, "victor", "emma", "sorry_left"),
        ("emma", {"lies": LIES}, "lena", "adrian", "lied_to"),
        ("lena", {"lies": LIES}, "adrian", "lena", "sorry_lied"),
        ("lena", {"left": LEFT, "lies": LIES}, "emma", "victor", "left_behind"),
    ],
)
def test_opening_remembers_floor_one(player, past, speaker, target, key) -> None:
    (echo,) = [e for e in opening(player, **past) if e.type == "line" and e.target]
    assert (echo.actor, echo.target) == (speaker, target) and says(echo, key)


def test_opening_is_neutral_when_nothing_happened() -> None:
    assert [e for e in opening("lena") if e.type == "line" and e.target] == []


def test_empty_chair_names_the_missing_person() -> None:
    trio = ("lena", "adrian", "emma")
    events = opening("lena", *trio, left={("adrian", "victor")})
    chair = next(i for i, e in enumerate(events) if e.type == "empty_chair")
    assert events[chair].target == "victor"
    assert events[chair + 1].actor == "adrian" and says(events[chair + 1], "empty_chair")
    neutral = opening("lena", *trio)
    assert [e.target for e in neutral if e.type == "line"] == [None] * len(lines(neutral))


@pytest.mark.parametrize("player", CHARACTERS)
def test_opening_explains_the_goal_before_the_first_choice(player: str) -> None:
    game = FloorTwoGame(player, 5, carry())
    introduction = game.start()[-1]
    assert introduction.type == "caption" and "dossier scellé" in introduction.text
    assert not re.search("de [AE]", introduction.text), "d'Adrian, d'Emma"
    assert "vote" not in player_view(game)["rule"]


def test_desk_rule_mentions_the_time() -> None:
    assert "7 tours" in player_view(desk_game())["rule"]
    assert "temps s’écoule" in player_view(desk_game("emma", 3, "lena", "emma"))["rule"]


# ---------------------------------------------------------------- vote


def test_vote_opens_with_the_public_facts() -> None:
    game = failed_game("emma", ("adrian", "victor"))
    opened, *speech = scenes.vote_scene(game.state)
    assert "Adrian l’a déposé" in opened.text and "Victor l’a signé" in opened.text
    assert game.state.forgery.title in opened.text and "une voix" in opened.text
    assert opened.data == {"votes": {"victor": 1, "lena": 0, "adrian": 1, "emma": 0}}
    assert speech[0].actor == "lena" and says(speech[0], "accuse_forger"), "elle est innocente"
    assert says(speech[1], "answer_forger") and speech[1].actor == speech[0].target
    hints = {o.target: o.hint for o in game.options()}
    assert "porte déjà 1 voix" in hints["victor"] and "porte" not in hints["lena"]


def test_vote_speaks_to_the_player_as_vous() -> None:
    game = failed_game("emma", ("emma", "victor"))
    text = scenes.vote_scene(game.state)[0].text
    assert "Vous l’avez déposé" in text


@pytest.mark.parametrize(
    ("past", "accuser", "key"),
    [({"left": LEFT}, "emma", "accuse_left"), ({"lies": LIES}, "lena", "accuse_lie")],
)
def test_accusation_uses_floor_one(past, accuser: str, key: str) -> None:
    player = "adrian" if accuser == "emma" else "emma"
    speech = scenes.vote_scene(failed_game(player, **past).state)[1:]
    assert speech[0].actor == accuser and says(speech[0], key)


def test_a_kept_file_is_blamed_by_its_owner() -> None:
    game = failed_game("emma")
    holder = next(w for w in CHARACTERS if game.state.subject_of[w] != "emma" and w != "emma")
    game.state.fates[holder] = Fate.KEPT
    speech = scenes.vote_scene(game.state)[1]
    assert (speech.actor, speech.target) == (game.state.subject_of[holder], holder)
    assert says(speech, "accuse_kept")


def test_without_any_fact_nobody_is_accused() -> None:
    game = failed_game("emma")
    game.state.word_given = {("victor", "emma"), ("lena", "emma")}
    regret, promise = scenes.vote_scene(game.state)[1:]
    assert says(regret, "no_culprit") and regret.target is None
    assert says(promise, "keep_word") and promise.target == "emma"
    assert promise.actor != regret.actor


@pytest.mark.parametrize("survivors", [CHARACTERS, *TRIOS])
def test_vote_scene_is_short_and_the_fallen_stay_silent(survivors: tuple[str, ...]) -> None:
    votes = 0
    for seed in range(120):
        player = survivors[seed % len(survivors)]
        past = {"left": LEFT, "lies": LIES} if seed % 2 else {}
        game = FloorTwoGame(player, seed, carry(*survivors, **past))
        events = play_through(game, blind)
        types = [e.type for e in events]
        if "vote_opened" not in types:
            continue
        votes += 1
        start, fall = types.index("vote_opened"), types.index("eliminated")
        gone, scene_end = events[fall].actor, types.index("scene", fall)
        spoken = [e for e in events[start:scene_end] if e.type == "line"]
        assert 2 <= len(spoken) <= 4
        assert events[fall - 1].actor == gone and says(events[fall - 1], "last_words")
        assert events[fall + 1].type == "line" and events[fall + 1].actor != player
        assert gone not in {e.actor for e in events[fall + 1 :] if e.type != "memory"}
        before = [e for e in events[start : types.index("votes_counted")] if e.type == "line"]
        assert player not in {e.actor for e in before}, "sa réponse est son vote"
    assert votes > 10


def test_only_totals_are_told_after_the_ballot() -> None:
    game = failed_game("emma", ("adrian", "victor"))
    events = game.play("vote:victor")
    counted = next(e for e in events if e.type == "votes_counted")
    summary = player_view(game)["summary"]
    assert sum(counted.data["votes"].values()) == 6 and list(counted.data) == ["votes"]
    assert summary["votes"] == counted.data["votes"]
    assert summary["forgery"] == {
        "title": game.state.forgery.title,
        "depositor": "adrian",
        "signer": "victor",
    }


@pytest.mark.parametrize("survivors", [CHARACTERS, *TRIOS, *PAIRS])
def test_summary_explains_every_point(survivors: tuple[str, ...]) -> None:
    for seed in range(40):
        game = FloorTwoGame(survivors[0], seed, carry(*survivors))
        play_through(game, as_character)
        for who, account in player_view(game)["summary"]["points"].items():
            changes = sum(change["delta"] for change in account["changes"])
            assert account["before"] == 5 and account["before"] + changes == account["after"]
            assert account["after"] == game.state.points[who]


# ---------------------------------------------------------------- variantes


@pytest.mark.parametrize(
    ("key", "who"),
    [
        ("keep_file", "victor"),
        ("return_sealed", "lena"),
        ("return_sealed", "adrian"),
        ("return_sealed", "emma"),
        ("ask_seal", "lena"),
        ("trust_seal", "lena"),
        ("claim_false", "victor"),
        *[("deposit", who) for who in CHARACTERS],
    ],
)
def test_lines_heard_in_every_game_have_three_variants(key: str, who: str) -> None:
    assert len(LINES[key][who]) == 3


def test_openings_and_denials_change_from_one_game_to_another() -> None:
    firsts, denials = Counter(), Counter()
    for seed in range(120):
        game = FloorTwoGame("emma", seed, carry())
        events = play_through(game, as_character)
        firsts[lines(events)[0]] += 1
        denials[lines(events, "victor")[-1 if len(lines(events, "victor")) == 1 else 1]] += 1
    assert len(firsts) == 3 and min(firsts.values()) >= 20
    assert len(denials) >= 3


def test_words_never_change_the_rules() -> None:
    """Deux parties aux répliques différentes donnent exactement le même résultat."""
    results = []
    for words in (1, 2):
        game = FloorTwoGame("emma", 9, carry())
        game.state.seed = words
        events = play_through(game, as_character)
        results.append(([e for e in events if e.type not in ("line", "caption")], lines(events)))
    assert results[0][0] == results[1][0] and results[0][1] != results[1][1]


def test_emma_signs_a_confession_with_the_words_of_the_scenario() -> None:
    for seed in range(20):
        game = desk_game("lena", seed)
        register = find(game, "register")
        turn(game, adrian=do("deposit", register))
        game.state.turn = 2
        assert "Je signe. Pas contre toi. Avec toi." in lines(turn(game, emma=do("sign", register)))


def test_no_text_is_shared_by_two_people() -> None:
    owners: dict[str, set[str]] = {}
    tables = [(who, v) for people in LINES.values() for who, v in people.items()]
    tables += [(who, v) for (_, who), v in PAIR_LINES.items()]
    tables += [(who, [r]) for people in TELL_REMARKS.values() for who, r in people.items()]
    for who, group in tables:
        for text, _ in group:
            owners.setdefault(text, set()).add(who)
    assert [text for text, people in owners.items() if len(people) > 1] == []
