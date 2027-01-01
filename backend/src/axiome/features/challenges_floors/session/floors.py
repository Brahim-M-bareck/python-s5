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
from ..floor_05.engine import FloorFiveGame
from ..floor_05.handoff import carry_to_floor_six
from ..floor_05.projection import player_view as view_floor_five
from ..floor_06.engine import FloorSixGame
from ..floor_06.handoff import carry_to_floor_seven
from ..floor_06.projection import player_view as view_floor_six
from ..floor_07.engine import FloorSevenGame
from ..floor_07.handoff import carry_to_floor_eight
from ..floor_07.projection import player_view as view_floor_seven
from ..floor_08.engine import FloorEightGame
from ..floor_08.projection import player_view as view_floor_eight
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


def _floor_four_survived(game: Floor4Game, context: CampaignContext) -> bool:
    return game.finished and not game.state.chars[context.player].eliminated


def _enter_floor_five(previous: Floor4Game, context: CampaignContext) -> FloorGame:
    """Fin de l'étage 4 -> arrivée à l'étage 5 : tous les survivants montent (GDD, D13).

    Les relations restent en D11 (nombres serveur seulement) ; les cellules d'énergie achetées
    et non déposées traversent les étages (NARRATIVE §04) : l'étage 4 les tient déjà dans
    `inventory["energy_cell"]` (et en double dans `energy_cells`, qu'on ne rajoute donc pas).
    """
    session = previous.state
    handoff = session.floor5_handoff or {}
    characters = {}
    for role, c in session.chars.items():
        inventory = dict(c.inventory)
        characters[role] = {
            "integrity": c.integrity,
            "credits": c.credits,
            "inventory": inventory,
            "eliminated": c.eliminated,
            "relations": {
                target: {
                    "trust": rel.trust,
                    "affinity": rel.affinity,
                    "suspicion": rel.suspicion,
                    "hostility": rel.hostility,
                }
                for target, rel in c.relations.items()
            },
        }
    carry = {"characters": characters, "emergency_exit": bool(handoff.get("emergency_exit"))}
    return FloorFiveGame(context.player, context.seed, carry, base_version=previous.version + 1)


def _floor_five_survived(game: FloorFiveGame, context: CampaignContext) -> bool:
    """Consoles allumées ou sortie de secours : tous les survivants montent (D12, D13)."""
    return game.finished and not game.player_eliminated


def _enter_floor_six(previous: FloorFiveGame, context: CampaignContext) -> FloorGame:
    carry = carry_to_floor_six(previous.state)
    return FloorSixGame(context.player, context.seed, carry, base_version=previous.version + 1)


def _enter_floor_seven(previous: FloorSixGame, context: CampaignContext) -> FloorGame:
    carry = carry_to_floor_seven(previous.state)
    return FloorSevenGame(context.player, context.seed, carry, base_version=previous.version + 1)


def _enter_floor_eight(previous: FloorSevenGame, context: CampaignContext) -> FloorGame:
    carry = carry_to_floor_eight(previous.state)
    return FloorEightGame(context.player, context.seed, carry, base_version=previous.version + 1)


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
    Floor4Game: FloorEntry(
        view=lambda game: game.view(),
        # D02 : un joueur éliminé à l'étage 4 termine la partie ; sinon tous les survivants
        # montent, réacteur plein ou sortie de secours.
        can_leave=_floor_four_survived,
        enter_next=_enter_floor_five,
        accepts_intents=True,
    ),
    FloorFiveGame: FloorEntry(
        view=view_floor_five,
        can_leave=_floor_five_survived,
        enter_next=_enter_floor_six,
    ),
    FloorSixGame: FloorEntry(
        view=view_floor_six,
        can_leave=lambda game, context: game.finished and not game.player_eliminated,
        enter_next=_enter_floor_seven,
    ),
    FloorSevenGame: FloorEntry(
        view=view_floor_seven,
        can_leave=lambda game, context: game.finished and not game.player_eliminated,
        enter_next=_enter_floor_eight,
    ),
    # Limite provisoire approuvée : bilan F08, contrat de sortie pour le vrai F09 futur.
    FloorEightGame: FloorEntry(
        view=view_floor_eight,
        can_leave=lambda game, context: False,
    ),
}


def entry_for(floor: FloorGame) -> FloorEntry:
    """Description d'un étage ; une erreur claire si quelqu'un a oublié de l'enregistrer."""
    try:
        return REGISTRY[type(floor)]
    except KeyError as error:
        raise LookupError(f"Étage non enregistré : {type(floor).__name__}") from error
