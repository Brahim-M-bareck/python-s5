"""Parties complètes : fin garantie, invariants, reproductibilité, équilibre, secrets."""

import json

import pytest
from helpers import as_character, brave, coward, liar, play_through

from axiome.features.challenges_floors.floor_01.engine import FloorOneGame, IllegalAction
from axiome.features.challenges_floors.floor_01.projection import player_view
from axiome.features.challenges_floors.floor_01.state import CHARACTERS, Phase


@pytest.mark.parametrize("player", CHARACTERS)
@pytest.mark.parametrize("policy", [as_character, brave, liar, coward])
def test_every_game_ends_with_valid_state(player: str, policy) -> None:
    for seed in range(60):
        game = FloorOneGame(player, seed)
        play_through(game, policy)
        state = game.state
        assert min(state.points.values()) >= 0
        assert all(-3 <= value <= 3 for value in state.trust.values())
        assert (state.eliminated is None) == bool(state.success)
        assert game.options() == []


@pytest.mark.parametrize("player", CHARACTERS)
def test_random_legal_actions_never_crash(player: str) -> None:
    """Le joueur peut faire n'importe quoi de permis sans bloquer la partie."""
    from random import Random

    for seed in range(300):
        rng = Random(seed)
        game = FloorOneGame(player, seed)
        play_through(game, lambda g, rng=rng: rng.choice(g.options()).id)


def test_same_seed_and_actions_give_same_game() -> None:
    first = play_through(FloorOneGame("lena", 99), brave)
    second = play_through(FloorOneGame("lena", 99), brave)
    assert first == second


def test_darkness_happens_at_most_once() -> None:
    for seed in range(200):
        events = play_through(FloorOneGame("emma", seed), brave)
        assert [e.type for e in events].count("darkness") <= 1


def test_illegal_action_changes_nothing() -> None:
    game = FloorOneGame("emma", 1)
    with pytest.raises(IllegalAction):
        game.play("release")
    assert game.state.version == 0 and game.state.turn == 1


def _rate(policy, player: str, wanted, games: int = 1500) -> float:
    """Pourcentage de parties pour lesquelles `wanted` est vrai."""
    hits = 0
    for seed in range(games):
        game = FloorOneGame(player, seed)
        play_through(game, policy)
        hits += wanted(game)
    return 100 * hits / games


def test_balance_matches_the_approved_simulation() -> None:
    """Le vrai moteur doit retrouver les chiffres du scénario validé (à 4 points près)."""
    success = _rate(as_character, "victor", lambda g: g.state.success)
    assert success == pytest.approx(69.5, abs=4)

    def survives(policy) -> float:
        """Survie moyenne d'un joueur volontaire sur les quatre personnages."""
        rates = [
            _rate(policy, player, lambda g: g.state.eliminated != g.state.player, 1000)
            for player in CHARACTERS
        ]
        return sum(rates) / len(rates)

    assert survives(brave) == pytest.approx(84.7, abs=4)
    assert survives(liar) == pytest.approx(40.4, abs=4)


def test_view_never_leaks_secrets() -> None:
    """La vue ne contient ni confiance chiffrée, ni vérité d'un code, ni fragment d'autrui."""
    for seed in range(40):
        game = FloorOneGame("emma", seed)
        while not game.finished:
            text = json.dumps(player_view(game))
            for secret in ("is_true", "trust", "n_holder", "lies", "seed", "left_behind"):
                assert f'"{secret}"' not in text
            state = game.state
            for owner, digits in state.true_codes.items():
                known = owner == state.next_of["emma"] or owner == "emma"
                assert known or digits not in text
            if state.phase is not Phase.WRIST and "emma" not in state.known_fragments:
                assert player_view(game)["fragment"] == "unknown"
            game.play(brave(game))


def test_received_code_is_not_flagged_as_false() -> None:
    """Un code reçu en chuchotant ne trahit jamais s'il est vrai ou faux."""
    for seed in range(200):
        game = FloorOneGame("lena", seed)
        for _ in range(3):
            game.play("wait")
        code = player_view(game)["received_code"]
        if code:
            assert set(code) == {"digits", "giver", "public"}


def test_emma_player_chooses_what_to_say() -> None:
    seen = False
    for seed in range(100):
        game = FloorOneGame("emma", seed)
        while not game.finished:
            if game.state.phase is Phase.REVEAL:
                seen = True
                assert [o.id for o in game.options()] == ["confess_letter", "hide_letter"]
            game.play(brave(game))
    assert seen
