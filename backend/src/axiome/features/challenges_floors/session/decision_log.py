"""LLM decisions kept next to the action they belong to, so replay never calls a model (R-08b).

A saved game is `player + seed + actions` (FLOOR-CONTRACT §6). When agents ask an LLM, the
answer is not reproducible, so the server records each raw proposal under the version of the
action that produced it (`SavedGame.decisions[str(version)]`). Replay feeds the recorded
proposal back instead of asking the adapter; the engine still validates it exactly as it did
live, so the rebuilt state is identical.

The record never leaves the server: it is not in any view, event or log. Clients cannot
supply it either: floor plans reject unknown keys (`social_floors._check_keys`).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


class DecisionLog:
    """Proposals taken during the current action (live), or fed from the save (replay)."""

    def __init__(self) -> None:
        self._taken: dict[str, Any] = {}
        self._feed: dict[str, Any] | None = None
        self.provider: str | None = None
        self.model: str | None = None

    @property
    def replaying(self) -> bool:
        return self._feed is not None

    def feed(self, record: dict[str, Any] | None) -> None:
        """Replay the next action with this record (None: play it live)."""
        if record is None:
            self._feed = None
            return
        self._feed = dict(record.get("proposals", {}))
        self.provider = record.get("provider")
        self.model = record.get("model")

    def ask(self, key: str, call: Callable[[], Any]) -> Any:
        """The recorded proposal when replaying (None if absent), otherwise ask and record."""
        if self._feed is not None:
            return self._feed.get(key)
        proposal = call()
        self._taken[key] = proposal  # distinct key per agent: safe from the worker threads
        return proposal

    def take(self, provider: str | None, model: str | None) -> dict[str, Any] | None:
        """What to save for the action just played; clears the log for the next one."""
        taken, self._taken, self._feed = self._taken, {}, None
        if not taken:
            return None
        return {"provider": provider, "model": model, "proposals": taken}
