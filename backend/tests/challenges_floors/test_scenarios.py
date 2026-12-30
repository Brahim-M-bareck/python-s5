"""Transition collection: all 10 floor-2 fixtures transmit distinct state
into floor 3, influence agent decisions, and reach a playable floor 4."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from axiome.features.challenges_floors.common.social.agents import DeterministicAgents
from axiome.features.challenges_floors.common.social.models import ROLE_ORDER
from axiome.features.challenges_floors.session.social_service import (
    CampaignService,
    InMemoryRepository,
)

FIXTURES = sorted(
    (Path(__file__).resolve().parents[2].parent / "docs/floors-3-4/fixtures/scenarios").glob(
        "*.json"
    )
)


class TransitionScenarioTests(unittest.TestCase):
    def test_collection_has_10_labelled_fixtures(self):
        self.assertEqual(len(FIXTURES), 10)
        for f in FIXTURES:
            data = json.loads(f.read_text())
            self.assertIn("TEST DATA ONLY", data["_fixture"], f.name)
            self.assertEqual({c["id"] for c in data["characters"]}, set(ROLE_ORDER))

    def test_each_scenario_transmits_and_plays_to_floor4(self):
        agents = DeterministicAgents()
        first_choices = {}
        for f in FIXTURES:
            data = json.loads(f.read_text())
            svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
            s = svc.create_session("victor", data)
            by_id = {c["id"]: c for c in data["characters"]}
            for role in ROLE_ORDER:  # resources faithfully inherited
                self.assertEqual(s.chars[role].credits, by_id[role]["credits"], f"{f.name}:{role}")
                self.assertEqual(
                    s.chars[role].integrity, by_id[role]["integrity"], f"{f.name}:{role}"
                )
            for role, m in data.get("memories", {}).items():  # private memory inherited
                self.assertEqual(
                    dict(s.memories[role].fulfilled_by),
                    {k: int(v) for k, v in m.get("fulfilled_by", {}).items()},
                )
                self.assertEqual(
                    dict(s.memories[role].betrayed_by),
                    {k: int(v) for k, v in m.get("betrayed_by", {}).items()},
                )
            if data.get("private_notes"):  # secret info stays with its owner only
                owners = [r for r, n in data["private_notes"].items() if n]
                self.assertEqual(set(s.private_notes), set(owners))
            # Agent decisions differ across scenarios (same turns, same rules):
            # record turns 1 and 2 — inherited memory changes both.
            first_choices[f.stem] = {
                f"{r}@t{t}": agents.floor3_choice(r, t, 5, list(ROLE_ORDER), {}, s.memories[r])
                for t in (1, 2)
                for r in ROLE_ORDER
                if r != "victor"
            }
            # Play floor 3 to resolution through the service, then floor 4 opens.
            for _ in range(5):
                if s.floor3.finished:
                    break
                svc.play_floor3_turn(s.session_id, "cooperate")
            self.assertTrue(s.floor3.finished, f.name)
            svc.play_floor4_turn(s.session_id, [{"action": "wait"}])  # must not raise
        distinct = {tuple(sorted(c.items())) for c in first_choices.values()}
        self.assertGreater(len(distinct), 3, f"agent first choices should vary: {first_choices}")


if __name__ == "__main__":
    unittest.main()
