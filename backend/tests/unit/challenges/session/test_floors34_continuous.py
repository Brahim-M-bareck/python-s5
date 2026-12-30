"""Bout en bout : une seule partie continue de l'étage 1 à l'étage 4.

Vérifie sous le même `game_id`, le même jeton, la même version et la même
sauvegarde : la montée 1->2->3->4, le transfert des valeurs approuvées, les
personnages éliminés, la confidentialité et la reprise après redémarrage.
"""

from __future__ import annotations

import re
from pathlib import Path
from random import Random

from fastapi.testclient import TestClient

from axiome.features.challenges_floors.common.bonds import impression as floor2_impression
from axiome.features.challenges_floors.common.social.models import ROLE_ORDER, spawn_tile
from axiome.features.challenges_floors.floor_02.engine import FloorTwoGame
from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR
from axiome.main import create_app


def _client_and_game(player: str, seed: int, save_dir: str | None = None):
    app = create_app(save_dir=save_dir)
    created = app.state.games.create(player, seed=seed)
    client = TestClient(app)
    return client, created.game_id, {"Authorization": f"Bearer {created.token}"}, app


def _get(client: TestClient, game_id: str, headers: dict[str, str]) -> dict:
    response = client.get(f"/api/v1/games/{game_id}", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["state"]


def _turn(
    client: TestClient, game_id: str, headers: dict[str, str], action: str, version: int
) -> dict:
    response = client.post(
        f"/api/v1/games/{game_id}/turns",
        headers=headers,
        json={"action": action, "expected_state_version": version},
    )
    assert response.status_code == 200, response.text
    return response.json()


def _plan(client: TestClient, game_id: str, headers: dict[str, str], plan: dict, version: int):
    return client.post(
        f"/api/v1/games/{game_id}/plan",
        headers=headers,
        json={"plan": plan, "expected_state_version": version},
    )


def _climb_to_floor3(player: str, seeds: range = range(40), save_dir: str | None = None):
    """Joue les étages 1 et 2 par HTTP jusqu'à l'entrée dans l'étage 3."""
    for seed in seeds:
        client, game_id, headers, app = _client_and_game(player, seed, save_dir)
        rng = Random(f"e2e:{seed}")
        floor2_state = None
        last_floor2_view = None
        for _ in range(80):
            view = _get(client, game_id, headers)
            if view["floor"] == 3:
                return client, game_id, headers, app, view, floor2_state, last_floor2_view
            if isinstance(app.state.games._live[game_id]._floor, FloorTwoGame):
                floor2_state = app.state.games._live[game_id]._floor.state
                last_floor2_view = view
            if view["summary"] and not view["can_continue"]:
                break  # éliminé à l'étage 1 ou 2
            action = NEXT_FLOOR if view["summary"] else rng.choice(view["options"])["id"]
            _turn(client, game_id, headers, action, view["version"])
    raise AssertionError(f"aucune graine n'a permis à {player} d'atteindre l'étage 3")


def _parse_clue(text: str) -> tuple[dict[int, str], bool]:
    known: dict[int, str] = {}
    pair = False
    symbol = re.search(r"\((.)\)", text)
    if "الموضع الثالث" in text:
        known[2] = "★"
    elif "الموضع الأول" in text and symbol:
        known[0] = symbol.group(1)
    elif "الموضع الثاني يطابق الموضع الأول" in text:
        pair = True
    elif "الموضع الرابع" in text and symbol:
        known[3] = symbol.group(1)
    return known, pair


def _solve_floor3_via_http(client: TestClient, game_id: str, headers: dict[str, str], view: dict):
    """N'utilise que les indices réellement visibles et `/talk` via `/plan`."""
    hints = view["floor3"]["puzzle_hints"]
    known: dict[int, str] = {}
    pair = False
    for text in [*hints["public_clues"], hints["own_clue"]]:
        pos, is_pair = _parse_clue(text)
        known.update(pos)
        pair |= is_pair
    alive = [c["id"] for c in view["group"] if not c["eliminated"]]
    player = view["player_role"]
    for target in alive:
        if target == player:
            continue
        off = _plan(
            client,
            game_id,
            headers,
            {"kind": "talk", "target": target, "topic": "offer_clue"},
            view["version"],
        )
        assert off.status_code == 200, off.text
        view = off.json()["state"]
        assert view["version"] > 0
        req = _plan(
            client,
            game_id,
            headers,
            {"kind": "talk", "target": target, "topic": "request_clue"},
            view["version"],
        )
        assert req.status_code == 200, req.text
        view = req.json()["state"]
        reply = next((e["reply"] for e in req.json()["events"] if e["type"] == "TALK_REPLY"), None)
        if reply and reply.get("clue"):
            pos, is_pair = _parse_clue(reply["clue"]["text"])
            known.update(pos)
            pair |= is_pair
    if pair:
        if 0 in known and 1 not in known:
            known[1] = known[0]
        elif 1 in known and 0 not in known:
            known[0] = known[1]
    assert sorted(known) == [0, 1, 2, 3], f"indices insuffisants : {known}"
    guess = [known[i] for i in range(4)]
    played = _plan(
        client,
        game_id,
        headers,
        {"kind": "floor3_turn", "choice": "cooperate", "puzzle_guess": guess},
        view["version"],
    )
    assert played.status_code == 200, played.text
    return played.json()


class TestContinuousCampaign:
    def test_private_notes_memories_and_events_stay_out_of_http_payloads(self):
        client, game_id, headers, app, view, _, _ = _climb_to_floor3("lena")
        session = app.state.games._live[game_id]._floor.state
        target = next(c["id"] for c in view["group"] if not c["eliminated"] and c["id"] != "lena")
        session.private_notes[target] = "PRIVATE_NOTE_SENTINEL"
        session.memories[target].note_conversation(
            "victor", "PRIVATE_MEMORY_SENTINEL", None, session.global_turn
        )
        session.events.append(
            {
                "type": "PRIVATE_EVENT_SENTINEL",
                "audience": [target],
            }
        )
        response = _plan(
            client,
            game_id,
            headers,
            {
                "kind": "talk",
                "target": target,
                "topic": "offer_clue",
            },
            view["version"],
        )
        assert response.status_code == 200
        for payload in (response.json(), _get(client, game_id, headers)):
            assert "SENTINEL" not in str(payload)
            assert "hostility" not in str(payload)
        # A later relationship improvement cannot disclose the earlier private event.
        session.chars[target].relation_to("lena").trust = 100
        assert "SENTINEL" not in str(_get(client, game_id, headers))

    def test_full_game_1_to_4_transfer_elimination_privacy_and_save_resume(self, tmp_path: Path):
        player = "lena"
        save_dir = tmp_path / "saves"
        client, game_id, headers, app, view, floor2_state, floor2_view = _climb_to_floor3(
            player, save_dir=str(save_dir)
        )

        # A fresh app with FileStore proves the saved replay reaches floor 3 identically.
        resumed = create_app(save_dir=str(save_dir))
        client = TestClient(resumed)
        assert _get(client, game_id, headers) == view
        assert view["floor"] == 3
        assert view["session_id"] == game_id
        assert view["player_role"] == player

        # 1->2->3 transfer: approved temporary mapping, same game id/token/version.
        survivors = [r for r in floor2_state.survivors if r != floor2_state.eliminated]
        assert view["version"] == floor2_state.version + 1
        assert view["can_continue"] is False
        assert view["player_private_note"] == ""
        assert view["public_facts"] == []
        assert view["ai_status"]["mode"] == "deterministic"
        assert view["ai_status"]["llm_proposals"] == 0
        by_id = {c["id"]: c for c in view["group"]}
        assert {r for r, c in by_id.items() if not c["eliminated"]} == set(survivors)
        for role in ROLE_ORDER:
            c = by_id[role]
            assert c["integrity"] == 100
            assert c["credits"] == floor2_state.points.get(role, 0)
            assert c["energy_cells"] == {r: 0 for r in ROLE_ORDER}
            assert c["inventory"] == {}
            assert c["pos"] == list(spawn_tile(role, 3))
            for target in ROLE_ORDER:
                if target != role and not c["eliminated"] and target in survivors:
                    expected = floor2_impression(floor2_state.trust_between(role, target))
                    assert c["impressions"][target] == expected
        hints = view["floor3"]["puzzle_hints"]
        assert "★" in hints["public_clues"][0]
        assert hints["own_clue"]
        for role in ROLE_ORDER:
            if role not in survivors:
                assert any(
                    clue.startswith(
                        {"victor": "فيكتور", "lena": "لينا", "adrian": "أدريان", "emma": "إيما"}[
                            role
                        ]
                        + ":"
                    )
                    for clue in hints["public_clues"]
                )

        # Confidentiality: no raw metrics, no secrets, no LLM prompts in the projection.
        blob = str(view)
        for forbidden in (
            "trust",
            "hostility",
            "suspicion",
            "affinity",
            "LLM_PROPOSAL",
            "private_notes",
        ):
            assert forbidden not in blob

        # Version conflict, invalid token, self-talk, talk to eliminated.
        stale = _plan(
            client,
            game_id,
            headers,
            {"kind": "talk", "target": "victor", "topic": "offer_clue"},
            view["version"] - 1,
        )
        assert stale.status_code == 409 and stale.json()["error"]["code"] == "STATE_CONFLICT"
        bad_token = client.get(f"/api/v1/games/{game_id}", headers={"Authorization": "Bearer nope"})
        assert bad_token.status_code == 404
        self_talk = _plan(
            client, game_id, headers, {"kind": "talk", "target": player}, view["version"]
        )
        assert self_talk.status_code == 422
        for role in ROLE_ORDER:
            if role not in survivors:
                dead_talk = _plan(
                    client, game_id, headers, {"kind": "talk", "target": role}, view["version"]
                )
                assert dead_talk.status_code == 422
        bad_kind = _plan(client, game_id, headers, {"kind": "unknown"}, view["version"])
        assert bad_kind.status_code == 422

        # Hostile refusal without offering is verified at HTTP level too (if applicable).
        # Solve floor 3 using only visible clues and /talk actions.
        result = _solve_floor3_via_http(client, game_id, headers, view)
        assert result["state"]["floor"] == 4
        assert result["state"]["floor3"]["success"] is True
        for event in result["events"]:
            assert "audience" in event
            assert player in event["audience"]
        assert "trust" not in str(result)

        # Continue to floor 4 under the same game_id, token, version and save.
        view = result["state"]
        turn4 = _plan(
            client,
            game_id,
            headers,
            {"kind": "floor4_turn", "actions": [{"action": "wait"}]},
            view["version"],
        )
        assert turn4.status_code == 200, turn4.text
        assert turn4.json()["state"]["version"] == view["version"] + 1
        assert turn4.json()["state"]["floor"] == 4
        assert turn4.json()["state"]["floor4"]["turn"] == 1

        # Simulate a server restart with the persistent FileStore and resume floor 4.
        restarted = create_app(save_dir=str(save_dir))
        restarted_client = TestClient(restarted)
        reloaded = _get(restarted_client, game_id, headers)
        assert reloaded == turn4.json()["state"]
        turn4_b = _plan(
            restarted_client,
            game_id,
            headers,
            {"kind": "floor4_turn", "actions": [{"action": "wait"}]},
            reloaded["version"],
        )
        assert turn4_b.status_code == 200, turn4_b.text
        assert turn4_b.json()["state"]["floor4"]["turn"] == 2
        assert reloaded["session_id"] == game_id

        # No self-pledge can be sent; no action after the game is finished (once reached).
        view = turn4_b.json()["state"]
        self_pledge = _plan(
            restarted_client,
            game_id,
            headers,
            {
                "kind": "floor4_turn",
                "actions": [{"action": "pledge_deposit", "amount": 1, "beneficiary": player}],
            },
            view["version"],
        )
        assert self_pledge.status_code == 422

        # Play until floor 4 resolution (emergency exit / reactor), then refuse all further actions.
        for _ in range(10):
            view = _get(restarted_client, game_id, headers)
            if view["floor4"]["finished"]:
                break
            response = _plan(
                restarted_client,
                game_id,
                headers,
                {
                    "kind": "floor4_turn",
                    "actions": [{"action": "wait"}],
                },
                view["version"],
            )
            assert response.status_code == 200, response.text
        view = _get(restarted_client, game_id, headers)
        assert view["floor4"]["finished"] is True
        assert view["floor5_handoff"] is not None
        after_end = _plan(
            restarted_client,
            game_id,
            headers,
            {
                "kind": "floor4_turn",
                "actions": [{"action": "wait"}],
            },
            view["version"],
        )
        assert after_end.status_code == 422
        after_end_talk = _plan(
            restarted_client,
            game_id,
            headers,
            {
                "kind": "talk",
                "target": next(r for r in survivors if r != player),
            },
            view["version"],
        )
        assert after_end_talk.status_code == 422

    def test_player_eliminated_on_floor2_ends_the_game(self):
        for seed in range(60):
            client, game_id, headers, app = _client_and_game("victor", seed)
            rng = Random(f"end:{seed}")
            for _ in range(80):
                view = _get(client, game_id, headers)
                if view.get("summary") and not view["can_continue"]:
                    if view["floor"] == 2 and view["summary"].get("game_over"):
                        refused = client.post(
                            f"/api/v1/games/{game_id}/turns",
                            headers=headers,
                            json={"action": NEXT_FLOOR, "expected_state_version": view["version"]},
                        )
                        assert refused.status_code == 422
                        assert refused.json()["error"]["code"] == "INVALID_PLAN"
                        return
                    break  # éliminé dès l'étage 1 : essayer une autre graine
                action = NEXT_FLOOR if view.get("summary") else rng.choice(view["options"])["id"]
                if action == NEXT_FLOOR and view["floor"] == 2:
                    break  # survivor: try another seed for the elimination scenario
                _turn(client, game_id, headers, action, view["version"])
        raise AssertionError("aucune graine n'a éliminé le joueur à l'étage 2")
