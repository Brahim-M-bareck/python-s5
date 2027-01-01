"""Point d'entrée du serveur AXIOME.

Lancement, depuis le dossier `backend/` (après `npm run build` dans `frontend/`) :

    .venv/bin/uvicorn axiome.main:app --app-dir src --port 8000

Le jeu complet est alors sur http://127.0.0.1:8000 : ce serveur fournit l'API, les images
et la page. Pour modifier l'interface avec rechargement automatique, lancer en plus, dans
`frontend/` : VITE_API_URL=http://127.0.0.1:8000 npm run dev

Variable facultative : AXIOME_SAVE_DIR, un dossier où conserver les parties. Sans elle,
les parties restent en mémoire et disparaissent à l'arrêt du serveur. Lancer un seul
processus (pas de --workers) : le verrou des tours ne protège que l'intérieur d'un serveur.
"""

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from .features.challenges_floors.session.llm_adapter import adapter_from_env
from .features.challenges_floors.session.router import router as games_router
from .features.challenges_floors.session.service import FileStore, GameService, MemoryStore

REPOSITORY = Path(__file__).resolve().parents[3]
PUBLIC_ASSETS = REPOSITORY / "assets" / "public"
BUILT_FRONTEND = REPOSITORY / "frontend" / "dist"
DEV_FRONTEND = "http://127.0.0.1:5173"


def error_response(status: int, code: str, message: str) -> JSONResponse:
    """Seul format d'erreur du serveur : {"error": {"code", "message"}}."""
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def format_http_error(_: Request, error: Exception) -> JSONResponse:
    """Erreurs des routes, déjà au bon format, et erreurs du serveur web, à traduire."""
    assert isinstance(error, HTTPException)
    if isinstance(error.detail, dict):
        return JSONResponse(error.detail, status_code=error.status_code)
    if error.status_code == 404:
        return error_response(404, "NOT_FOUND", "Cette adresse n'existe pas.")
    return error_response(error.status_code, "BAD_REQUEST", "Requête refusée.")


def format_invalid_request(_: Request, __: Exception) -> JSONResponse:
    """Corps ou adresse mal formés.

    On ne renvoie jamais la valeur reçue : certaines (NaN, demi-caractère Unicode) ne
    peuvent pas être réécrites en JSON et feraient échouer la réponse elle-même.
    """
    return error_response(400, "BAD_REQUEST", "La requête est mal formée.")


def format_crash(_: Request, __: Exception) -> JSONResponse:
    """Panne imprévue : le détail reste dans le journal du serveur, jamais chez le joueur."""
    return error_response(500, "INTERNAL", "Le serveur a rencontré une erreur.")


def create_app(save_dir: str | None = None) -> FastAPI:
    """Construit l'application. Les tests s'en servent pour obtenir un serveur neuf."""
    app = FastAPI(title="AXIOME", version="0.1.0")
    store = FileStore(Path(save_dir)) if save_dir else MemoryStore()
    # Agents of floors 3+ ask an LLM only on explicit opt-in; every proposal is saved with its
    # action so a reload replays it without calling the model (R-08b).
    llm = adapter_from_env() if os.environ.get("AXIOME_CAMPAIGN_LLM") == "1" else None
    app.state.games = GameService(store, llm=llm)
    app.include_router(games_router)

    @app.get("/api/v1/health")
    def health() -> dict[str, str]:
        """Indique que le serveur répond."""
        return {"status": "ok"}

    app.add_exception_handler(HTTPException, format_http_error)
    app.add_exception_handler(RequestValidationError, format_invalid_request)
    app.add_exception_handler(Exception, format_crash)

    # Seule la page de développement locale peut appeler l'API depuis une autre adresse.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[DEV_FRONTEND],
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )
    # Les fichiers sont montés en dernier : l'API reste toujours prioritaire.
    if PUBLIC_ASSETS.is_dir():
        app.mount("/media", StaticFiles(directory=PUBLIC_ASSETS), name="media")
    if BUILT_FRONTEND.is_dir():
        app.mount("/", StaticFiles(directory=BUILT_FRONTEND, html=True), name="game")

    return app


app = create_app(os.environ.get("AXIOME_SAVE_DIR"))
