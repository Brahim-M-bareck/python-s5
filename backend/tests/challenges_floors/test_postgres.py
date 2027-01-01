"""PostgreSQL 17 repository test — runs only when AXIOME_TEST_PG_DSN is set
(official schema AXIOME-docs/database/schema.sql already applied)."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

DSN = os.environ.get("AXIOME_TEST_PG_DSN")


@unittest.skipUnless(DSN, "AXIOME_TEST_PG_DSN not set (PostgreSQL 17 not configured)")
class PostgresRepositoryTests(unittest.TestCase):
    def test_roundtrip_satisfies_official_games_checks(self):
        from axiome.features.challenges_floors.session.repositories import PostgresRepository
        repo = PostgresRepository(DSN)
        snap = {"player_role": "victor", "global_turn": 3,
                "floor3_finished": True, "floor4_finished": False,
                "events": [{"type": "X"}], "characters": {}}
        repo.save("test-session-pg-1", snap)
        loaded = repo.load("test-session-pg-1")
        self.assertEqual(loaded["global_turn"], 3)
        self.assertEqual(loaded["events"][0]["type"], "X")
        # second save updates in place (upsert, snapshot CHECKs hold)
        snap["global_turn"] = 4
        repo.save("test-session-pg-1", snap)
        self.assertEqual(repo.load("test-session-pg-1")["global_turn"], 4)
        repo.close()


if __name__ == "__main__":
    unittest.main()
