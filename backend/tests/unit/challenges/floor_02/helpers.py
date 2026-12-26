"""Outils communs aux tests de l'étage 2."""

from collections.abc import Callable
from itertools import combinations

from axiome.features.challenges_floors.floor_02 import actions, agents, desk
from axiome.features.challenges_floors.floor_02.documents import Document
from axiome.features.challenges_floors.floor_02.engine import FloorTwoGame
from axiome.features.challenges_floors.floor_02.state import CHARACTERS, CarryOver, Event, Phase

Policy = Callable[[FloorTwoGame], str]
TRIOS = list(combinations(CHARACTERS, 3))
PAIRS = list(combinations(CHARACTERS, 2))


def carry(*survivors: str, lies=(), left=()) -> CarryOver:
    """Héritage neutre : 5 points chacun, aucune rancune."""
    people = survivors or CHARACTERS
    return CarryOver(
        survivors=tuple(people),
        points=dict.fromkeys(people, 5),
        trust={frozenset(pair): 0 for pair in combinations(people, 2)},
        lies=frozenset(lies),
        left_behind=frozenset(left),
    )


def desk_game(player: str = "emma", seed: int = 3, *survivors: str) -> FloorTwoGame:
    """Partie placée au premier tour du bureau, sans dossier réglé ni coup risqué."""
    game = FloorTwoGame(player, seed, carry(*survivors))
    game.state.victor_sets_trap = False
    game.state.adrian_rushes_on = None
    game.state.phase = Phase.DESK
    return game


def as_character(game: FloorTwoGame) -> str:
    """Le joueur se comporte comme l'agent de son personnage."""
    choose = {
        Phase.FILE: agents.choose_file_action,
        Phase.DESK: agents.choose_desk_action,
        Phase.VOTE: agents.choose_vote,
    }[game.state.phase]
    return choose(game.state, game.state.player)


def passive(game: FloorTwoGame) -> str:
    """Le joueur rend son dossier, puis attend toujours."""
    legal = game.legal_actions(game.state.player)
    return next((a for a in (actions.WAIT, actions.RETURN_FILE) if a in legal), legal[0])


def blind(game: FloorTwoGame) -> str:
    """Le joueur rend son dossier, puis signe tout ce qui se présente sans rien lire."""
    legal = game.legal_actions(game.state.player)
    return next((a for a in legal if a.startswith("sign:")), None) or passive(game)


def careful(game: FloorTwoGame) -> str:
    """Le joueur lit avant d'agir : il retire les faux, puis signe et dépose les vérités."""
    state, me = game.state, game.state.player
    if state.phase is not Phase.DESK:
        return passive(game)
    legal = game.legal_actions(me)
    sight = agents.Sight(state, me)
    known = [d for d in state.documents if sight.has_read(d)]
    wishes = [
        *[do(actions.WITHDRAW, d) for d in known if not d.is_true],
        *[do(actions.SIGN, d) for d in known if d.is_true],
        *[do(actions.EXAMINE, d) for d in sight.unread_proposals],
        *[do(actions.DEPOSIT, d) for d in known if d.is_true and d.owner != me],
        *[do(actions.EXAMINE, d) for d in sight.unread],
    ]
    return next((wish for wish in wishes if wish in legal), actions.WAIT)


def success_rate(policy: Policy, games: int, player: str, *survivors: str) -> float:
    """Nombre de réussites sur cent parties avec cette façon de jouer."""
    wins = 0
    for seed in range(games):
        game = FloorTwoGame(player, seed, carry(*survivors))
        play_through(game, policy)
        wins += bool(game.state.success)
    return 100 * wins / games


def play_through(game: FloorTwoGame, policy: Policy) -> list[Event]:
    """Joue jusqu'au bout. Échoue si la partie ne se termine pas."""
    events = game.start()
    for _ in range(25):
        if game.finished:
            return events
        events += game.play(policy(game))
    raise AssertionError("La partie ne se termine pas")


def find(game: FloorTwoGame, kind: str, is_true: bool = True) -> Document:
    """Le document de cette nature, vrai ou falsifié."""
    return next(d for d in game.state.documents if d.kind == kind and d.is_true == is_true)


def game_with_copy(kind: str, player: str = "emma", *survivors: str) -> FloorTwoGame:
    """Partie au bureau dont le second faux est une copie de ce document."""
    for seed in range(100):
        game = desk_game(player, seed, *survivors)
        if any(d.kind == kind and not d.is_true for d in game.state.documents):
            return game
    raise AssertionError(f"Aucune copie de {kind}")


def do(verb: str, document: Document) -> str:
    """Écrit une action du bureau."""
    return actions.compose(verb, document.id)


def turn(game: FloorTwoGame, **choices: str) -> list[Event]:
    """Joue un tour du bureau : ceux qui ne sont pas cités attendent."""
    waiting = dict.fromkeys(game.state.survivors, actions.WAIT)
    return desk.resolve_turn(game.state, waiting | choices)


def lines(events: list[Event], speaker: str | None = None) -> list[str]:
    """Textes des répliques, de tout le monde ou d'une seule personne."""
    return [e.text for e in events if e.type == "line" and speaker in (None, e.actor)]
