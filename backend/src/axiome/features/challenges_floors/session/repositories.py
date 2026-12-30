"""Where a floors 3-4 session snapshot is stored.

`SessionRepository` is the port. `InMemoryRepository` serves the connected campaign (which saves
its own action log through `session/service.py`), `SqliteRepository` serves isolated tests, and
`PostgresRepository` stores one ``games`` row per session (AXIOME-docs/database/schema.sql): the
``snapshot`` JSONB satisfies the table CHECKs and carries the slice payload under ``payload``.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from typing import Protocol

ENGINE_VERSION = "floors34-slice-1"
CONTENT_VERSION = "candidate-1.1"


class SessionRepository(Protocol):
    def save(self, session_id: str, snapshot: dict) -> None: ...
    def load(self, session_id: str) -> dict | None: ...


class InMemoryRepository:
    """Copies through JSON so a caller can never mutate the stored snapshot."""

    def __init__(self) -> None:
        self._data: dict[str, dict] = {}

    def save(self, session_id: str, snapshot: dict) -> None:
        self._data[session_id] = json.loads(json.dumps(snapshot))

    def load(self, session_id: str) -> dict | None:
        raw = self._data.get(session_id)
        return json.loads(json.dumps(raw)) if raw else None


class SqliteRepository:
    """TEST-ONLY adapter (isolated unit tests). Primary persistence is PostgreSQL."""

    def __init__(self, path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._conn.execute(
                "CREATE TABLE IF NOT EXISTS floor34_sessions "
                "(session_id TEXT PRIMARY KEY, snapshot TEXT NOT NULL)"
            )
            self._conn.commit()

    def save(self, session_id: str, snapshot: dict) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO floor34_sessions VALUES (?, ?)",
                (session_id, json.dumps(snapshot)),
            )
            self._conn.commit()

    def load(self, session_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT snapshot FROM floor34_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        return json.loads(row[0]) if row else None


def _uuid(session_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(session_id)
    except (ValueError, AttributeError):
        return uuid.uuid5(uuid.NAMESPACE_URL, f"axiome-floors34:{session_id}")


class PostgresRepository:
    def __init__(self, dsn: str):
        try:
            import psycopg
        except ImportError as exc:  # pragma: no cover - env dependent
            raise RuntimeError("psycopg is required for PostgresRepository "
                               "(pip install 'psycopg[binary]')") from exc
        self._conn = psycopg.connect(dsn, autocommit=True)

    def save(self, session_id: str, snapshot: dict) -> None:
        gid = _uuid(session_id)
        state_version = int(snapshot.get("global_turn", 0))
        finished = bool(snapshot.get("floor3_finished") and snapshot.get("floor4_finished"))
        phase = "FINISHED" if finished else ("RESOLVING" if state_version else "PLANNING")
        wrapped = {
            "snapshot_schema_version": 1,
            "game_id": str(gid),
            "state_version": state_version,
            "engine_version": ENGINE_VERSION,
            "content_version": CONTENT_VERSION,
            "payload": snapshot,
        }
        with self._conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO games (id, player_role, phase, state_version,
                                   engine_version, content_version, snapshot)
                VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
                ON CONFLICT (id) DO UPDATE SET
                    phase = EXCLUDED.phase,
                    state_version = EXCLUDED.state_version,
                    snapshot = EXCLUDED.snapshot
                """,
                (gid, snapshot.get("player_role", "victor"), phase, state_version,
                 ENGINE_VERSION, CONTENT_VERSION, json.dumps(wrapped)),
            )

    def load(self, session_id: str) -> dict | None:
        with self._conn.cursor() as cur:
            cur.execute("SELECT snapshot->'payload' FROM games WHERE id = %s", (_uuid(session_id),))
            row = cur.fetchone()
        return row[0] if row else None

    def close(self) -> None:
        self._conn.close()
