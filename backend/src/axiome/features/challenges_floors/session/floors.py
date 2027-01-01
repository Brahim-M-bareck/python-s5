"""Registre des étages : comment voir chacun, quand il se quitte, et comment entrer au suivant.

C'est le seul endroit qui connaît deux étages à la fois. Ajouter un étage revient à écrire sa
fonction d'entrée et une ligne dans `REGISTRY` ; `Campaign` ne change pas.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

from ..common.floor import FloorGame
from ..floor_01.engine import FloorOneGame
from ..floor_01.projection import player_view as view_floor_one
from ..floor_02.engine import FloorTwoGame
from ..floor_02.handoff import carry_to_floor_three
from ..floor_02.projection import player_view as view_floor_two
from ..floor_02.state import CarryOver
from .decision_log import DecisionLog
from .social_floors import Floor3Game, Floor4Game


@dataclass
class CampaignContext:
    """Ce qui reste constant d'un étage à l'autre."""

    player: str
    seed: int
    game_id: str | None = None
    llm: Any = None  # server-configured adapter, or None: deterministic agents
    decisions: DecisionLog = field(default_factory=DecisionLog)


@dataclass(frozen=True)
class FloorEntry:
    """Ce que la campagne doit savoir d'un type d'étage, sans en connaître les règles."""

    view: Callable[[Any], dict[str, Any]]
    can_leave: Callable[[Any, CampaignContext], bool]
    enter_next: Callable[[Any, CampaignContext], FloorGame] | None = None
    accepts_intents: bool = False  # intentions structurées (dict) au lieu d'identifiants
    # Vrai si l'étage suivant commence dès que `can_leave` le permet, sans action « next_floor ».
    auto_advance: bool = False


def first_floor(context: CampaignContext) -> FloorGame:
    """Étage où commence toute partie (D13 : jamais de départ ailleurs)."""
    return FloorOneGame(context.player, context.seed)


def _survived(game: FloorOneGame | FloorTwoGame, context: CampaignContext) -> bool:
    return game.finished and game.state.eliminated != context.player


def _enter_floor_two(previous: FloorOneGame, context: CampaignContext) -> FloorGame:
    floor = FloorTwoGame(context.player, context.seed, CarryOver.from_floor_one(previous.state))
    floor.state.version = previous.version + 1
    return floor


def _enter_floor_three(previous: FloorTwoGame, context: CampaignContext) -> FloorGame:
    if context.game_id is None:
        context.game_id = uuid4().hex
    return Floor3Game(
        context.player,
        carry_to_floor_three(previous.state),
        game_id=context.game_id,
        base_version=previous.version + 1,
        llm=context.llm,
        decisions=context.decisions,
    )


REGISTRY: dict[type, FloorEntry] = {
    FloorOneGame: FloorEntry(
        view=lambda game: {"floor": 1, **view_floor_one(game)},
        can_leave=_survived,
        enter_next=_enter_floor_two,
    ),
    FloorTwoGame: FloorEntry(
        view=view_floor_two,
        can_leave=_survived,
        enter_next=_enter_floor_three,
    ),
    # Le passage 3 -> 4 est la transition normale de D13 : automatique, sans action du joueur.
    Floor3Game: FloorEntry(
        view=lambda game: game.view(),
        # D02 : un joueur éliminé à l'expiration (D03) termine la partie ; il ne monte pas.
        can_leave=lambda game, context: game.finished and not game.player_eliminated,
        enter_next=lambda game, context: Floor4Game.after(game),
        accepts_intents=True,
        auto_advance=True,
    ),
    # Fin de la tranche jouable : l'étage 5 s'ajoutera ici (enter_next) avec sa fonction d'entrée.
    Floor4Game: FloorEntry(
        view=lambda game: game.view(),
        can_leave=lambda game, context: False,
        accepts_intents=True,
    ),
}


def entry_for(floor: FloorGame) -> FloorEntry:
    """Description d'un étage ; une erreur claire si quelqu'un a oublié de l'enregistrer."""
    try:
        return REGISTRY[type(floor)]
    except KeyError as error:
        raise LookupError(f"Étage non enregistré : {type(floor).__name__}") from error
