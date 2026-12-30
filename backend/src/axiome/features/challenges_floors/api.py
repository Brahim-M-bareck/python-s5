"""FastAPI adapter for the floors 3-4 slice (server arbitrates everything).

Endpoints (all bodies validated server-side; the client never decides an
outcome):
  POST /games                      create a floor-3 session (optional floor-2 result)
  GET  /games/{id}                 public projection (impressions only)
  POST /games/{id}/floor3/turn     {choice, pledges[]}  -> simultaneous resolution
  POST /games/{id}/floor4/turn     {actions[]}          -> simultaneous resolution
  WS   /games/{id}/ws              pushes the public projection after each turn
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .session.social_service import CampaignService


class CreateGame(BaseModel):
    player_role: str = "victor"
    previous_floor_result: dict | None = None


class Floor3Turn(BaseModel):
    choice: str = Field(pattern="^(cooperate|keep_reward|abstain)$")
    pledges: list[dict] = []
    destination: list[int] | None = None  # human keyboard tile intent [x, y]
    puzzle: list[str] | None = None  # Victor's 4-symbol submission (Floor 3 puzzle)


class TalkIn(BaseModel):
    target: str
    answer: bool | None = None
    topic: str | None = None


class Floor4Turn(BaseModel):
    actions: list[dict] = []
    destination: list[int] | None = None


def create_app(service: CampaignService | None = None) -> FastAPI:
    svc = service or CampaignService()
    app = FastAPI(title="AXIOME floors 3-4 slice")
    app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5173"],
                       allow_methods=["GET", "POST"], allow_headers=["*"])
    sockets: dict[str, list[WebSocket]] = {}

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "floors": [3, 4]}

    @app.post("/games", status_code=201)
    def create_game(body: CreateGame) -> dict:
        try:
            session = svc.create_session(body.player_role, body.previous_floor_result)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        return svc.public_state(session)

    def _session(session_id: str):
        try:
            return svc.get(session_id)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc

    @app.get("/games/{session_id}")
    def get_game(session_id: str) -> dict:
        return svc.public_state(_session(session_id))

    async def _broadcast(session_id: str) -> None:
        payload = svc.public_state(_session(session_id))
        for ws in list(sockets.get(session_id, [])):
            try:
                await ws.send_json({"type": "state.updated", "state": payload})
            except RuntimeError:
                sockets[session_id].remove(ws)

    @app.post("/games/{session_id}/floor3/turn")
    async def floor3_turn(session_id: str, body: Floor3Turn) -> dict:
        _session(session_id)
        try:
            result = svc.play_floor3_turn(session_id, body.choice, body.pledges,
                                          body.destination, puzzle_guess=body.puzzle)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        await _broadcast(session_id)
        return result

    @app.post("/games/{session_id}/talk")
    async def talk(session_id: str, body: TalkIn) -> dict:
        try:
            result = svc.talk(session_id, body.target, body.answer, body.topic)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        await _broadcast(session_id)
        return {**result, "projection": svc.public_state(_session(session_id))}

    @app.post("/games/{session_id}/floor4/turn")
    async def floor4_turn(session_id: str, body: Floor4Turn) -> dict:
        _session(session_id)
        try:
            result = svc.play_floor4_turn(session_id, body.actions, body.destination)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        await _broadcast(session_id)
        return result

    @app.websocket("/games/{session_id}/ws")
    async def ws(websocket: WebSocket, session_id: str) -> None:
        _session(session_id)
        await websocket.accept()
        sockets.setdefault(session_id, []).append(websocket)
        await websocket.send_json(
            {"type": "state.updated", "state": svc.public_state(_session(session_id))})
        try:
            while True:
                await websocket.receive_text()  # ping / keepalive
        except WebSocketDisconnect:
            sockets[session_id].remove(websocket)

    app.state.service = svc
    return app


app = create_app()
