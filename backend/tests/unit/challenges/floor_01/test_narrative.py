"""Récit : aucune répétition, aucun mort qui parle, et un bilan qui dit la vérité."""

from dataclasses import replace
from random import Random

import pytest
from helpers import brave, play_through

from axiome.features.challenges_floors.floor_01 import narrative
from axiome.features.challenges_floors.floor_01.config import DEFAULT_CONFIG
from axiome.features.challenges_floors.floor_01.engine import FloorOneGame
from axiome.features.challenges_floors.floor_01.projection import player_view
from axiome.features.challenges_floors.floor_01.state import CHARACTERS, Event, Phase


def random_games(player: str, count: int = 250) -> list[tuple[FloorOneGame, list[Event]]]:
    """Parties jouées au hasard : elles visitent aussi les situations rares."""
    games = []
    for seed in range(count):
        rng = Random(seed)
        game = FloorOneGame(player, seed)
        events = play_through(game, lambda g, rng=rng: rng.choice(g.options()).id)
        games.append((game, events))
    return games


@pytest.mark.parametrize("player", CHARACTERS)
def test_no_line_is_said_twice_and_the_fallen_stay_silent(player: str) -> None:
    for _, events in random_games(player):
        lines = [e.text for e in events if e.type == "line"]
        assert len(lines) == len(set(lines))
        gone = next((i for i, e in enumerate(events) if e.type == "eliminated"), None)
        if gone is not None:
            after = [e.actor for e in events[gone:] if e.type == "line"]
            assert events[gone].actor not in after


@pytest.mark.parametrize("player", CHARACTERS)
def test_summary_tells_only_what_happened(player: str) -> None:
    """Décisions, comptes et promesses du bilan correspondent aux événements joués."""
    for game, events in random_games(player):
        summary = player_view(game)["summary"]
        seen = [e.type for e in events]
        passed = {e.actor for e in events if e.type == "passed"}
        passes = [d for d in summary["decisions"] if d.startswith("Passer")]
        assert len(passes) == (player in passed)
        holds = [d for d in summary["decisions"] if d == "Tenir le levier de la salle"]
        assert len(holds) == (game.state.holder == player)
        for account in summary["points"].values():
            total = account["before"] + sum(c["delta"] for c in account["changes"])
            assert total == account["after"]
        if len(passed) < 3:  # « Revenir » n'a jamais été proposé
            assert summary["promises_broken"] == []
        assert not set(summary["promises_broken"]) & game.state.came_back
        assert not {who for who, _ in game.state.left_behind} & game.state.came_back
        if summary["title"] == "Personne n'est revenu pour vous":
            assert "came_back" not in seen and len(passed) == 3


def test_a_refused_pass_always_gives_its_reason() -> None:
    reasons = set()
    for seed in range(300):
        rng = Random(seed)
        game = FloorOneGame(CHARACTERS[seed % 4], seed)
        me = game.state.player
        while not game.finished:
            legal = game.legal_actions(me)
            wants_to_pass = "pass_silent" in legal
            events = game.play("pass_silent" if wants_to_pass else rng.choice(legal))
            refused = [e for e in events if e.type == "pass_refused"]
            if wants_to_pass:
                assert bool(refused) == (me in game.state.outside)
            reasons |= {e.data["reason"] for e in refused}
    assert reasons == {"nobody_holds", "poorer", "tie"}


def test_only_empty_choices_are_automatic() -> None:
    """La page ne joue seule que « Attendre » ou « Continuer à tenir », jamais un vrai choix."""
    seen = set()
    for seed in range(100):
        game = FloorOneGame("emma", seed)
        while not game.finished:
            options = game.options()
            if any(o.automatic for o in options):
                assert len(options) == 1 and options[0].id in ("wait", "hold")
                assert options[0].hint
            seen |= {(o.label, o.automatic) for o in options}
            game.play(brave(game))
    assert ("Frapper à la vitre", False) in seen
    assert ("Continuer à tenir le levier", True) in seen


def test_prices_in_the_texts_follow_the_config() -> None:
    config = replace(DEFAULT_CONFIG, hoarding_turn=5, hiding_cost=4, shut_cost=3)
    game = FloorOneGame("lena", 1, config)
    assert "tour 5" in narrative.door_notice(config) and "4 points" in narrative.door_notice(config)
    game.state.phase, game.state.outside = Phase.DARK, ["lena"]
    release = next(o for o in game.options() if o.id == "release")
    assert "−3 points" in release.hint


def test_view_tells_if_the_door_is_really_open() -> None:
    """Après une porte claquée, le porteur garde son rôle mais la porte est fermée."""
    slammed = 0
    for seed in range(200):
        game = FloorOneGame("emma", seed)
        while not game.finished:
            events = [e.type for e in game.play(brave(game))]
            if "door_shut" in events:
                slammed += 1
                view = player_view(game)
                assert view["holder"] == "emma" and view["door_open"] is False
                if view["phase"] == "door":
                    assert view["options"][0]["label"] == "Reprendre le levier"
                    assert "lever_retaken" in [e.type for e in game.play("hold")]
        assert player_view(game)["letter_lit"] and not player_view(game)["door_open"]
    assert slammed


def test_emma_says_her_last_words_before_falling() -> None:
    for game, events in random_games("victor"):
        if game.state.eliminated == "emma":
            types = [e.type for e in events]
            letter = next(i for i, e in enumerate(events) if e.text == "reveal_n")
            assert letter < types.index("eliminated")
            return
    raise AssertionError("Emma n'est jamais tombée dans ces parties")
