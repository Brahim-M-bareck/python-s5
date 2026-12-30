"""Restart restoration: a fresh CampaignService over the same repository
must rehydrate the exact session (resources, turns, agent memory) — the
seam P1-04 will reuse with lease/fence orchestration on top."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from axiome.features.challenges_floors.session.social_service import (
    CampaignService,
    InMemoryRepository,
)


class RestoreTests(unittest.TestCase):
    def test_restore_mid_floor4_and_continue(self):
        repo = InMemoryRepository()
        svc1 = CampaignService(llm_adapter=None, repository=repo)
        s = svc1.create_session("victor")
        # F3 with a human pledge to Emma; Emma (agent) pledges back next process.
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION
        svc1.play_floor3_turn(s.session_id, "cooperate",
                              [{"obligor": "victor", "beneficiary": "emma"}],
                              puzzle_guess=list(SOLUTION))
        svc1.play_floor4_turn(s.session_id,
                              [{"action": "buy", "item_id": "energy_cell", "amount": 1}])

        svc2 = CampaignService(llm_adapter=None, repository=repo)  # simulated backend restart
        r = svc2.get(s.session_id)
        self.assertEqual(r.player_role, "victor")
        self.assertTrue(r.floor3.finished)
        self.assertEqual(r.floor3.turn, 1)
        self.assertEqual(r.floor4.turn, 1)
        self.assertEqual(r.chars["victor"].energy_cells["victor"], 1)
        # Solved Floor 3 puzzle grants +3 CR bonus (5 + 3 = 8), minus 3 CR cell = 5 CR
        self.assertEqual(r.chars["victor"].credits, 5)
        self.assertTrue(r.floor3.puzzle.door_opened)
        self.assertEqual(r.floor3.puzzle.solver_id, "victor")
        self.assertGreater(len(r.events), 0)
        # Commitments survived the restart; those floor 3 could no longer honour were
        # CANCELLED without penalty when the floor resolved (D05).
        self.assertTrue(r.floor3.pledges)
        self.assertTrue(all(c.status in ("FULFILLED", "VIOLATED", "CANCELLED")
                            for c in r.floor3.pledges))
        self.assertTrue(any(c.status == "CANCELLED" for c in r.floor3.pledges))
        # Playable again after restore: deposit (agents deposit theirs too).
        out = svc2.play_floor4_turn(s.session_id,
                                    [{"action": "deposit_energy", "amount": 1}])
        self.assertIn("projection", out)

    def test_unknown_session_still_404(self):
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        with self.assertRaises(KeyError):
            svc.get("no-such-session")

    def test_old_payload_format_rejected_explicitly(self):
        repo = InMemoryRepository()
        repo.save("legacy", {"player_role": "victor", "global_turn": 1,
                             "floor3_finished": True, "floor4_finished": False,
                             "events": [], "characters": {}})
        svc = CampaignService(llm_adapter=None, repository=repo)
        with self.assertRaises(KeyError):
            svc.get("legacy")


if __name__ == "__main__":
    unittest.main()
