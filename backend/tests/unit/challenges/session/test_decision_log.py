"""R-08b: LLM proposals are saved with their action and replayed without calling the model."""

from __future__ import annotations

import itertools
import json
import threading
from random import Random

from axiome.features.challenges_floors.session.campaign import NEXT_FLOOR
from axiome.features.challenges_floors.session.service import GameService, MemoryStore, _replay


class _ChattyLLM:
    """Answers differ from the deterministic policy and depend on call order (not replayable)."""

    provider_label = "fake"
    model = "fake-1"

    def __init__(self) -> None:
        self._count = itertools.count()
        self._lock = threading.Lock()
        self.calls = 0

    def propose_choice(self, observation, allowed):
        with self._lock:
            self.calls += 1
            return allowed[next(self._count) % len(allowed)]

    def propose_json(self, observation, instruction):
        with self._lock:
            self.calls += 1
        return {"action": "wait"}


class _NeverCall:
    provider_label = "never"
    model = "never"

    def propose_choice(self, observation, allowed):
        raise AssertionError("replay must not call the model")

    propose_json = propose_choice


def _rules_state(view: dict) -> dict:
    """The view minus `ai_status`, which names the adapter configured now, not the recorded one."""
    return {k: v for k, v in view.items() if k != "ai_status"}


def _to_floor_three(service: GameService, player: str):
    for seed in range(40):
        created = service.create(player, seed=seed)
        gid, token = created.game_id, created.token
        rng = Random(f"r08b:{seed}")
        for _ in range(80):
            view = service.view(gid, token)
            if view["floor"] == 3:
                return gid, token
            if view["summary"] and not view["can_continue"]:
                break
            action = NEXT_FLOOR if view["summary"] else rng.choice(view["options"])["id"]
            service.play(gid, token, action, view["version"])
    raise AssertionError("no seed reached floor 3")


def test_llm_decisions_are_saved_and_replayed_without_the_model():
    store, llm = MemoryStore(), _ChattyLLM()
    service = GameService(store, llm=llm)
    gid, token = _to_floor_three(service, "victor")
    for _ in range(3):
        view = service.view(gid, token)
        if view["floor"] != 3 or view["floor3"]["finished"]:
            break
        service.play(gid, token, {"kind": "floor3_turn", "choice": "abstain"}, view["version"])
    assert llm.calls > 0
    saved = store.load(gid)
    assert saved.decisions, "each LLM turn is recorded next to its action"
    for version, record in saved.decisions.items():
        assert 0 < int(version) <= len(saved.actions)
        assert record["provider"] == "fake" and record["proposals"]

    live = service.view(gid, token)
    rebuilt = _replay(saved, llm=_NeverCall())
    assert _rules_state(rebuilt.view()) == _rules_state(live)

    # Nothing recorded reaches the player.
    payload = json.dumps(live, default=str)
    assert '"proposals"' not in payload


def test_refused_action_keeps_no_proposal():
    store = MemoryStore()
    service = GameService(store, llm=_ChattyLLM())
    gid, token = _to_floor_three(service, "victor")
    view = service.view(gid, token)
    before = dict(store.load(gid).decisions)
    try:
        service.play(gid, token, {"kind": "floor3_turn", "choice": "nope"}, view["version"])
    except Exception:
        pass
    assert store.load(gid).decisions == before
    view = service.view(gid, token)
    service.play(gid, token, {"kind": "floor3_turn", "choice": "abstain"}, view["version"])
    rebuilt = _replay(store.load(gid), llm=_NeverCall())
    assert _rules_state(rebuilt.view()) == _rules_state(service.view(gid, token))
