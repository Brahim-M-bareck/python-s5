"""Routes HTTP : session, conflits, erreurs, sauvegarde et reprise."""

from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from axiome.features.challenges_floors.session.service import FileStore, GameService
from axiome.main import create_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def create(client: TestClient, who: str = "emma") -> tuple[str, dict[str, str], dict]:
    body = client.post("/api/v1/games", json={"character_id": who}).json()
    headers = {"Authorization": f"Bearer {body['session_token']}"}
    return f"/api/v1/games/{body['game_id']}", headers, body


def test_full_game_over_http(client: TestClient) -> None:
    url, headers, body = create(client)
    state = body["state"]
    for _ in range(20):
        if state["phase"] == "finished":
            break
        turn = {"action": state["options"][0]["id"], "expected_state_version": state["version"]}
        response = client.post(f"{url}/turns", json=turn, headers=headers)
        assert response.status_code == 200
        state = response.json()["state"]
    assert state["summary"]["memory"]


def test_double_click_plays_only_one_turn(client: TestClient) -> None:
    url, headers, _ = create(client)
    turn = {"action": "wait", "expected_state_version": 0}
    assert client.post(f"{url}/turns", json=turn, headers=headers).status_code == 200
    second = client.post(f"{url}/turns", json=turn, headers=headers)
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "STATE_CONFLICT"


def test_access_requires_the_right_token(client: TestClient) -> None:
    url, _, _ = create(client)
    assert client.get(url).status_code == 401
    assert client.get(url, headers={"Authorization": "Bearer faux"}).status_code == 404


def test_invalid_requests_are_refused(client: TestClient) -> None:
    url, headers, _ = create(client)
    unknown = client.post("/api/v1/games", json={"character_id": "noah"})
    assert unknown.status_code == 400  # corps mal formé, selon AXIOME-docs/docs/API.md
    turn = {"action": "release", "expected_state_version": 0}
    refused = client.post(f"{url}/turns", json=turn, headers=headers)
    assert refused.status_code == 422
    assert refused.json()["error"]["code"] == "INVALID_PLAN"


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("POST", "/turns", '{"action": "wait", "expected_state_version": NaN}'),
        ("POST", "/turns", '{"action": "\\ud800", "expected_state_version": 0}'),
        ("POST", "/turns", "pas du JSON"),
        ("POST", "/turns", '{"action": "wait"}'),
        ("GET", "/nulle-part", None),
        ("DELETE", "", None),
    ],
)
def test_every_error_has_the_same_shape(
    client: TestClient, method: str, path: str, body: str | None
) -> None:
    url, headers, _ = create(client)
    headers["Content-Type"] = "application/json"
    response = client.request(method, url + path, content=body, headers=headers)
    assert 400 <= response.status_code < 500
    assert set(response.json()) == {"error"}
    assert set(response.json()["error"]) == {"code", "message"}


def test_a_turn_that_cannot_be_saved_is_not_played(tmp_path: Path) -> None:
    """Disque plein : le joueur voit une erreur, puis rejoue le même tour."""
    client = TestClient(create_app(str(tmp_path)))
    url, headers, body = create(client)
    turn = {"action": "show", "expected_state_version": 0}
    with patch.object(FileStore, "save", side_effect=OSError("disque plein")):
        failed = client.post(f"{url}/turns", json=turn, headers=headers)
    assert failed.status_code == 503 and failed.json()["error"]["code"] == "UNAVAILABLE"
    assert client.get(url, headers=headers).json()["state"] == body["state"]
    assert client.post(f"{url}/turns", json=turn, headers=headers).status_code == 200


def test_two_services_on_one_folder_agree(tmp_path: Path) -> None:
    """Un serveur remarque qu'un autre a joué sur la même sauvegarde."""
    first, second = GameService(FileStore(tmp_path)), GameService(FileStore(tmp_path))
    game = first.create("emma", seed=1)
    second.play(game.game_id, game.token, "show", 0)
    assert first.view(game.game_id, game.token) == second.view(game.game_id, game.token)


def test_game_survives_a_server_restart(tmp_path: Path) -> None:
    before = TestClient(create_app(str(tmp_path)))
    url, headers, body = create(before)
    turn = {"action": "show", "expected_state_version": 0}
    state = before.post(f"{url}/turns", json=turn, headers=headers).json()["state"]

    after = TestClient(create_app(str(tmp_path)))
    assert after.get(url, headers=headers).json()["state"] == state
    assert body["session_token"] not in next(tmp_path.glob("*.json")).read_text()


def test_campaign_reaches_floor_two_and_survives_a_restart(tmp_path: Path) -> None:
    """On monte une seule fois, les points suivent, et la reprise retrouve l'étage 2."""
    client = TestClient(create_app(str(tmp_path)))
    climbed = 0
    for _ in range(12):
        url, headers, body = create(client, "lena")
        state = body["state"]

        def play(action: str, version: int, url=url, headers=headers):
            turn = {"action": action, "expected_state_version": version}
            return client.post(f"{url}/turns", json=turn, headers=headers)

        assert play("next_floor", state["version"]).status_code == 422, (
            "l'étage 1 n'est pas terminé"
        )
        while state["phase"] != "finished":
            state = play(state["options"][0]["id"], state["version"]).json()["state"]
        if not state["can_continue"]:
            continue
        before = {c["id"]: c["points"] for c in state["characters"] if not c["eliminated"]}
        version = state["version"]
        state = play("next_floor", version).json()["state"]
        assert state["floor"] == 2 and state["version"] == version + 1
        assert {c["id"]: c["points"] for c in state["characters"]} == before
        assert play("next_floor", state["version"]).status_code == 422
        after = TestClient(create_app(str(tmp_path)))
        assert after.get(url, headers=headers).json()["state"] == state
        climbed += 1
    assert climbed


def test_every_sentence_arrives_in_three_languages(client: TestClient) -> None:
    """La page change de langue sans rien redemander au serveur."""
    _, _, body = create(client, "adrian")
    label = body["state"]["options"][0]["label"]
    assert label["fr"].startswith("Montrer mon poignet à ")
    assert label["en"].startswith("Show my wrist to ")
    assert label["ar"].startswith("إظهار معصمي لـ")
    profiles = client.get("/api/v1/characters").json()["characters"]
    assert profiles[1]["role"] == {"fr": "L’Analyste", "en": "The Analyst", "ar": "المحلِّلة"}
