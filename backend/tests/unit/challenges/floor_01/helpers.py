"""Outils communs aux tests de l'étage 1."""

from collections.abc import Callable

from axiome.features.challenges_floors.floor_01 import agents
from axiome.features.challenges_floors.floor_01.engine import FloorOneGame
from axiome.features.challenges_floors.floor_01.state import Event, Phase

Policy = Callable[[FloorOneGame], str]


def as_character(game: FloorOneGame) -> str:
    """Le joueur se comporte exactement comme l'agent de son personnage."""
    state = game.state
    if state.phase is Phase.REVEAL:
        return "hide_letter"
    if state.phase is Phase.WRIST:
        return agents.choose_wrist_action(state, state.player)
    return agents.choose_door_action(state, state.player)


def brave(game: FloorOneGame) -> str:
    """Joueur honnête : il montre son code, insère, tient le levier et fait confiance."""
    return _volunteer(game, code="show")


def liar(game: FloorOneGame) -> str:
    """Joueur qui ment sur le code, puis se porte tout de même volontaire."""
    return _volunteer(game, code="whisper_false")


def coward(game: FloorOneGame) -> str:
    """Joueur qui ne tient jamais le levier et ne revient jamais."""
    return _first(game, "try_code", "show", "insert", "pass_promise", "stay", "wait", "hide_letter")


def _volunteer(game: FloorOneGame, code: str) -> str:
    order = ("try_code", code, "insert", "hold", "release", "return", "wait", "hide_letter")
    return _first(game, *order)


def _first(game: FloorOneGame, *wanted: str) -> str:
    """Première action permise de la liste."""
    legal = game.legal_actions(game.state.player)
    return next(action for action in wanted if action in legal)


def play_through(game: FloorOneGame, policy: Policy) -> list[Event]:
    """Joue jusqu'au bout. Échoue si la partie ne se termine pas."""
    events = game.start()
    for _ in range(20):
        if game.finished:
            return events
        events += game.play(policy(game))
    raise AssertionError("La partie ne se termine pas")
