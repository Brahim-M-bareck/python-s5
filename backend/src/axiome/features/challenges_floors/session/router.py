"""Routes HTTP du jeu.

Cette couche traduit seulement : JSON -> service -> JSON. Aucune règle du jeu ici.
Chaque phrase part dans les trois langues : voir `common/translate.py`.

    GET  /api/v1/characters             profils publics pour l'écran de choix
    POST /api/v1/games                  crée une partie, retourne le jeton une seule fois
    GET  /api/v1/games/{id}             état courant (reprise après rechargement)
    POST /api/v1/games/{id}/turns       joue un tour, ou « next_floor » pour monter
    POST /api/v1/games/{id}/plan        joue une intention structurée (étages 3-4)
"""

from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from ..common.characters import PUBLIC_PROFILES, first_name
from ..common.events import Event
from ..common.options import IllegalAction
from ..common.translate import Translator
from ..translations import DICTIONARIES
from .service import GameNotFound, GameService, SaveFailed, StaleVersion

translator = Translator(*DICTIONARIES)
router = APIRouter(prefix="/api/v1", tags=["partie"])


class CreateGame(BaseModel):
    """Corps de la création d'une partie. Tout champ inconnu est refusé."""

    model_config = ConfigDict(extra="forbid")
    character_id: Literal["victor", "lena", "adrian", "emma"]


class PlayTurn(BaseModel):
    """Corps d'un tour : l'action choisie et la version affichée au joueur."""

    model_config = ConfigDict(extra="forbid")
    action: str = Field(min_length=1, max_length=40)
    expected_state_version: int = Field(ge=0)


class PlayPlan(BaseModel):
    """Corps d'une intention structurée pour les étages 3-4 (même partie)."""

    model_config = ConfigDict(extra="forbid")
    plan: dict[str, Any]
    expected_state_version: int = Field(ge=0)


def get_service(request: Request) -> GameService:
    """Récupère le service créé au démarrage de l'application."""
    return request.app.state.games


def get_token(authorization: Annotated[str | None, Header()] = None) -> str:
    """Lit le jeton de l'en-tête `Authorization: Bearer …`."""
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise _error(401, "INVALID_SESSION", "Jeton de partie manquant.")
    return token


Service = Annotated[GameService, Depends(get_service)]
Token = Annotated[str, Depends(get_token)]


@router.get("/characters")
def list_characters() -> dict[str, Any]:
    """Profils publics. Les secrets et objectifs des personnages n'y figurent pas."""
    profiles = [{"id": key, **value} for key, value in PUBLIC_PROFILES.items()]
    return {"characters": [translator.localize_all(p, you=first_name(p["id"])) for p in profiles]}


@router.post("/games", status_code=201)
def create_game(body: CreateGame, service: Service) -> dict[str, Any]:
    """Crée une partie et retourne la scène d'ouverture."""
    try:
        game = service.create(body.character_id)
    except SaveFailed as error:
        raise _not_saved() from error
    return {
        "game_id": game.game_id,
        "session_token": game.token,
        "events": _events_to_json(game.events, _player_of(game.view)),
        "state": _view_to_json(game.view),
    }


@router.get("/games/{game_id}")
def read_game(game_id: UUID, service: Service, token: Token) -> dict[str, Any]:
    """Retourne l'état courant, par exemple après un rechargement de la page."""
    try:
        return {"state": _view_to_json(service.view(str(game_id), token))}
    except GameNotFound as error:
        raise _error(404, "NOT_FOUND", "Partie introuvable.") from error


@router.post("/games/{game_id}/turns")
def play_turn(game_id: UUID, body: PlayTurn, service: Service, token: Token) -> dict[str, Any]:
    """Joue un tour : les événements à animer, puis le nouvel état officiel."""
    try:
        events, view = service.play(str(game_id), token, body.action, body.expected_state_version)
    except GameNotFound as error:
        raise _error(404, "NOT_FOUND", "Partie introuvable.") from error
    except StaleVersion as error:
        raise _error(409, "STATE_CONFLICT", "Ce tour a déjà été joué.") from error
    except (IllegalAction, ValueError) as error:
        raise _error(422, "INVALID_PLAN", "Cette action n'est pas possible.") from error
    except SaveFailed as error:
        raise _not_saved() from error
    return {"events": _events_to_json(events, _player_of(view)), "state": _view_to_json(view)}


@router.post("/games/{game_id}/plan")
def play_plan(game_id: UUID, body: PlayPlan, service: Service, token: Token) -> dict[str, Any]:
    """Joue une intention des étages 3-4 sous le même jeton, verrou et sauvegarde."""
    try:
        events, view = service.play(str(game_id), token, body.plan, body.expected_state_version)
    except GameNotFound as error:
        raise _error(404, "NOT_FOUND", "Partie introuvable.") from error
    except StaleVersion as error:
        raise _error(409, "STATE_CONFLICT", "Ce tour a déjà été joué.") from error
    except (IllegalAction, ValueError) as error:
        raise _error(422, "INVALID_PLAN", "Cette action n'est pas possible.") from error
    except SaveFailed as error:
        raise _not_saved() from error
    return {"events": _events_to_json(events, _player_of(view)), "state": _view_to_json(view)}


def _player_of(view: dict[str, Any]) -> str:
    """Identifiant du joueur, quel que soit le format de vue de l'étage."""
    return str(view.get("player") or view.get("player_role") or "")


def _view_to_json(view: dict[str, Any]) -> dict[str, Any]:
    """Traduit une vue. Ses phrases s'adressent toutes au joueur."""
    # Exception temporaire : les étages 3-4 sont arabes (RTL) uniquement.
    if view.get("floor") in (3, 4):
        return view
    return translator.localize_all(view, you=first_name(view["player"]))


def _events_to_json(
    events: list[Event] | list[dict[str, Any]], player: str
) -> list[dict[str, Any]]:
    """Traduit les événements. Ceux des étages 3-4 sont déjà filtrés et en arabe."""
    if events and isinstance(events[0], dict):
        return events
    listeners = [event.target if event.type == "line" else player for event in events]
    return [
        translator.localize_all(vars(event), you=first_name(listener) if listener else "")
        for event, listener in zip(events, listeners, strict=True)
    ]


def _not_saved() -> HTTPException:
    """Le disque a refusé l'écriture : rien n'a changé, le joueur peut réessayer."""
    return _error(503, "UNAVAILABLE", "La partie n'a pas pu être sauvegardée. Réessayez.")


def _error(status: int, code: str, message: str) -> HTTPException:
    """Erreur au format unique du projet : {"error": {"code", "message"}}."""
    return HTTPException(status, detail={"error": {"code": code, "message": message}})
