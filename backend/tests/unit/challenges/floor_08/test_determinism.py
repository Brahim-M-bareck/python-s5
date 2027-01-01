"""Replay de l'état, des audiences et du handoff ; reprise HTTP via le vrai GameService."""

from copy import deepcopy

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from axiome.features.challenges_floors.floor_07 import FloorSevenGame
from axiome.features.challenges_floors.floor_08 import agents
from axiome.features.challenges_floors.floor_08.handoff import carry_to_floor_nine
from axiome.features.challenges_floors.floor_08.projection import player_view
from axiome.features.challenges_floors.session import campaign
from axiome.features.challenges_floors.session.router import router
from axiome.features.challenges_floors.session.service import GameService, MemoryStore

from .helpers import CHARACTERS, carry, game, quiet_agents


@pytest.mark.parametrize("player", CHARACTERS)
def test_replay_matches_all_state_and_events_without_view_mutations(player):
    a, b = game(player), game(player)
    before = deepcopy(a.state)
    assert a.start() == a.start() == b.start()
    assert player_view(a) == player_view(a)
    assert a.state == before
    actions = []
    while not a.finished:
        action = agents.choose(a.state, player)
        actions.append(action)
        assert a.play(action) == b.play(action)
        assert player_view(a) == player_view(b)
    assert a.state == b.state
    assert carry_to_floor_nine(a.state) == carry_to_floor_nine(b.state)
    assert a.version == 76 + len(actions)


def test_http_save_reload_preserves_read_grants_publication_and_refusal(monkeypatch):
    # Fixture d'entrée F07 test-only ; API et code de création en production restent inchangés.
    monkeypatch.setattr(campaign, "first_floor", lambda context: FloorSevenGame(
        context.player, context.seed, carry(),
    ))
    quiet_agents(monkeypatch, {(1, "victor"): "grant_file_access:emma"})
    store = MemoryStore()
    app = FastAPI()
    app.state.games = GameService(store)
    app.include_router(router)
    with TestClient(app) as client:
        created = client.post("/api/v1/games", json={"character_id": "emma"}).json()
        path = f'/api/v1/games/{created["game_id"]}'
        auth = {"Authorization": f'Bearer {created["session_token"]}'}
        version = 0

        def play(action):
            nonlocal version
            response = client.post(path + "/turns", headers=auth, json={
                "action": action, "expected_state_version": version,
            })
            assert response.status_code == 200, response.text
            answer = response.json()
            version = answer["state"]["version"]
            return answer

        for action in [*(["wait"] * 5), "abstain", "next_floor"]:
            response = play(action)
        assert response["state"]["floor"] == 8
        play("read_file:emma")
        play("read_file:victor")
        expected = play("publish_file:emma")["state"]
        assert {f["owner"] for f in expected["files"]} == {"emma", "victor"}
        assert next(f for f in expected["files"] if f["owner"] == "victor")["public"] is False
        app.state.games = GameService(store)  # Rechargement sans instance vivante.
        assert client.get(path, headers=auth).json()["state"] == expected
        for illegal in ("read_file:lena", "read_file:absent", "publish_file:victor"):
            bad = client.post(path + "/turns", headers=auth, json={
                "action": illegal, "expected_state_version": version,
            })
            assert bad.status_code == 422
            assert "lena" not in bad.text and "victor" not in bad.text and "absent" not in bad.text
        assert client.get(path, headers=auth).json()["state"] == expected
        assert client.get(path).status_code == 401
        while response["state"]["phase"] != "finished":
            response = play("wait")
        assert not response["state"]["can_continue"]
        app.state.games = GameService(store)
        assert client.get(path, headers=auth).json()["state"] == response["state"]
