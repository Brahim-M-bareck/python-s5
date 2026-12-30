"""Registre des étages : comment voir chacun, quand il se quitte, et comment entrer au suivant.

C'est le seul endroit qui connaît deux étages à la fois. Ajouter un étage revient à écrire sa
fonction d'entrée et une ligne dans `REGISTRY` ; `Campaign` ne change pas.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from ..common.floor import FloorGame
from ..floor_01.engine import FloorOneGame
from ..floor_01.projection import player_view as view_floor_one
from ..floor_02.engine import FloorTwoGame
from ..floor_02.projection import player_view as view_floor_two
from ..floor_02.state import CarryOver
from .floors34_adapter import Floors34Campaign, previous_floor_result_from_floor_two


@dataclass
class CampaignContext:
    """Ce qui reste constant d'un étage à l'autre."""

    player: str
    seed: int
    game_id: str | None = None


@dataclass(frozen=True)
class FloorEntry:
    """Ce que la campagne doit savoir d'un type d'étage, sans en connaître les règles."""

    view: Callable[[Any], dict[str, Any]]
    can_leave: Callable[[Any, CampaignContext], bool]
    enter_next: Callable[[Any, CampaignContext], FloorGame] | None = None
    accepts_intents: bool = False  # intentions structurées (dict) au lieu d'identifiants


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
    return Floors34Campaign(
        context.player,
        previous_floor_result_from_floor_two(previous.state),
        game_id=context.game_id,
        base_version=previous.version + 1,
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
    # Les étages 3 et 4 s'enchaînent à l'intérieur de la même session (tâche R-03).
    Floors34Campaign: FloorEntry(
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
