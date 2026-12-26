"""Routes HTTP du jeu.

Cette couche traduit seulement : JSON -> service -> JSON. Aucune règle du jeu ici.

    GET  /api/v1/characters             profils publics pour l'écran de choix
    POST /api/v1/games                  crée une partie, retourne le jeton une seule fois
    GET  /api/v1/games/{id}             état courant (reprise après rechargement)
    POST /api/v1/games/{id}/turns       joue un tour, ou « next_floor » pour monter
"""

from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from ..common.characters import PUBLIC_PROFILES
from ..common.events import Event
from ..common.options import IllegalAction
from ..common.text import typeset_all
from .service import GameNotFound, GameService, SaveFailed, StaleVersion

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
    return {"characters": typeset_all(profiles)}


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
        "events": _to_json(game.events),
        "state": typeset_all(game.view),
    }


@router.get("/games/{game_id}")
def read_game(game_id: UUID, service: Service, token: Token) -> dict[str, Any]:
    """Retourne l'état courant, par exemple après un rechargement de la page."""
    try:
        return {"state": typeset_all(service.view(str(game_id), token))}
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
    except IllegalAction as error:
        raise _error(422, "INVALID_PLAN", "Cette action n'est pas possible.") from error
    except SaveFailed as error:
        raise _not_saved() from error
    return {"events": _to_json(events), "state": typeset_all(view)}


def _to_json(events: list[Event]) -> list[dict[str, Any]]:
    """Transforme les événements en dictionnaires simples, avec une typographie soignée."""
    return [typeset_all(vars(event)) for event in events]


def _not_saved() -> HTTPException:
    """Le disque a refusé l'écriture : rien n'a changé, le joueur peut réessayer."""
    return _error(503, "UNAVAILABLE", "La partie n'a pas pu être sauvegardée. Réessayez.")


def _error(status: int, code: str, message: str) -> HTTPException:
    """Erreur au format unique du projet : {"error": {"code", "message"}}."""
    return HTTPException(status, detail={"error": {"code": code, "message": message}})
