"""Independent movement: human keyboard destination is validated server-side;
AI destinations are each agent's own choice and never move together."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from axiome.features.challenges_floors.common.social.models import spawn_tile
from axiome.features.challenges_floors.session.social_service import (
    CampaignService,
    InMemoryRepository,
)


def run(human_dest):
    svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
    s = svc.create_session("victor")
    start = {r: s.chars[r].pos for r in s.chars}
    svc.play_floor3_turn(s.session_id, "cooperate", human_destination=human_dest)
    return s, start


class MovementTests(unittest.TestCase):
    def test_human_destination_clamped_to_6mp(self):
        s, start = run([19, 10])  # far corner: only 6 cardinal steps allowed
        moved = abs(s.chars["victor"].pos[0] - start["victor"][0]) + abs(
            s.chars["victor"].pos[1] - start["victor"][1]
        )
        self.assertLessEqual(moved, 6)
        self.assertGreater(moved, 0)

    def test_moving_human_does_not_move_ai_differently(self):
        s1, _ = run([6, 4])
        s2, _ = run([5, 5])
        for role in ("lena", "adrian", "emma"):
            self.assertEqual(s1.chars[role].pos, s2.chars[role].pos, role)
        self.assertNotEqual(s1.chars["victor"].pos, s2.chars["victor"].pos)

    def test_ai_destinations_are_individual(self):
        s, _ = run(None)
        self.assertEqual(s.chars["emma"].pos, spawn_tile("emma", 3))  # cooperates at own podium
        events = [e for e in s.events if e.get("type") == "MOVEMENT"]
        for e in events:  # every movement event names exactly one actor
            self.assertIn("actor", e)
            self.assertNotIn("actors", e)

    def test_positions_survive_restore(self):
        repo = InMemoryRepository()
        svc1 = CampaignService(llm_adapter=None, repository=repo)
        s = svc1.create_session("victor")
        svc1.play_floor3_turn(s.session_id, "cooperate", human_destination=[8, 4])
        svc2 = CampaignService(llm_adapter=None, repository=repo)
        restored = svc2.get(s.session_id)
        self.assertEqual(restored.chars["victor"].pos, s.chars["victor"].pos)


if __name__ == "__main__":
    unittest.main()
