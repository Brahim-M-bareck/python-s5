"""Primary persistence: PostgreSQL 17 via the official ``games`` table.

Reuses the ratified design schema in AXIOME-docs/database/schema.sql
(no duplicated tables, no local session table): each floors 3-4 session is
one ``games`` row whose ``snapshot`` JSONB satisfies the table CHECKs
(``snapshot_schema_version``, ``game_id``, ``state_version``,
``engine_version``, ``content_version``) and carries our slice payload
under ``payload``. SQLite exists only as a test adapter in service.py.
"""

from __future__ import annotations

import json
import uuid

ENGINE_VERSION = "floors34-slice-1"
CONTENT_VERSION = "candidate-1.1"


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
