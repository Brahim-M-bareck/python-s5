"""Agent independence proofs (Phase 4): distinct profiles, private memory,
resource-aware decisions — no shared decision logic, no shared memory."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from axiome.features.challenges_floors.common.social.agents import DeterministicAgents
from axiome.features.challenges_floors.common.social.models import (
    ROLE_ORDER,
    AgentMemory,
    default_characters,
)
from axiome.features.challenges_floors.session.social_service import (
    CampaignService,
    InMemoryRepository,
)


class _View:
    def __init__(self, deposited=0, required=3, stock=None, pledges_by=None):
        self.deposited, self.required = deposited, required
        self.stock = stock or {"energy_cell": 5, "confidential_document": 2}
        self.pledges_by = pledges_by or {}


class IndependenceTests(unittest.TestCase):
    def setUp(self):
        self.agents = DeterministicAgents()

    def test_same_situation_different_decisions(self):
        # Turn 1, no pledges, virgin memories: protectrice cooperates,
        # the other three keep their reward — profiles differ by construction.
        mem = {r: AgentMemory() for r in ROLE_ORDER}
        choices = {
            r: self.agents.floor3_choice(r, 1, 5, list(ROLE_ORDER), {}, mem[r]) for r in ROLE_ORDER
        }
        self.assertEqual(choices["emma"], "cooperate")
        self.assertEqual(choices["victor"], "keep_reward")
        self.assertEqual(choices["lena"], "keep_reward")
        self.assertEqual(choices["adrian"], "keep_reward")
        self.assertGreater(len(set(choices.values())), 1)

    def test_emma_pledge_changes_victor_not_adrian(self):
        mem = {r: AgentMemory() for r in ROLE_ORDER}
        pledges = {"emma": "cooperate"}
        self.assertEqual(
            self.agents.floor3_choice("victor", 1, 5, list(ROLE_ORDER), pledges, mem["victor"]),
            "cooperate",
        )
        self.assertEqual(
            self.agents.floor3_choice("adrian", 1, 5, list(ROLE_ORDER), pledges, mem["adrian"]),
            "keep_reward",
        )

    def test_private_memory_is_per_agent(self):
        emma_mem, lena_mem = AgentMemory(), AgentMemory()
        emma_mem.note_betrayed("adrian")
        emma_mem.note_betrayed("adrian")
        # Emma lays down cooperation after 2 betrayals; Lena's memory is untouched.
        self.assertEqual(
            self.agents.floor3_choice("emma", 2, 5, list(ROLE_ORDER), {}, emma_mem), "keep_reward"
        )
        self.assertEqual(lena_mem.betrayed_by, {})
        self.assertEqual(
            self.agents.floor3_choice("lena", 3, 5, list(ROLE_ORDER), {}, lena_mem), "cooperate"
        )  # turn>=3 proof-free fallback

    def test_lena_needs_proof_adrian_needs_threat(self):
        mem = AgentMemory()
        mem.note_fulfilled("emma")
        self.assertEqual(
            self.agents.floor3_choice("lena", 1, 5, list(ROLE_ORDER), {}, mem), "cooperate"
        )
        self.assertEqual(
            self.agents.floor3_choice(
                "adrian", 5, 5, list(ROLE_ORDER), {"adrian": "cooperate"}, AgentMemory()
            ),
            "cooperate",
        )
        self.assertEqual(
            self.agents.floor3_choice("adrian", 5, 5, list(ROLE_ORDER), {}, AgentMemory()),
            "keep_reward",
        )

    def test_floor4_resource_aware_economies(self):
        chars = default_characters()
        chars["lena"].credits = 2  # poor Lena never buys what she cannot afford
        act = self.agents.floor4_action("lena", 1, _View(), chars, AgentMemory())
        self.assertEqual(act["action"], "wait")
        chars["victor"].credits = 9
        act = self.agents.floor4_action("victor", 1, _View(), chars, AgentMemory())
        self.assertEqual(act, {"action": "buy", "item_id": "energy_cell", "amount": 1})
        chars["adrian"].credits = 9
        act = self.agents.floor4_action("adrian", 3, _View(), chars, AgentMemory())
        self.assertEqual(act["item_id"], "confidential_document")  # information strategy
        chars["emma"].energy_cells["emma"] = 1
        act = self.agents.floor4_action("emma", 1, _View(deposited=0), chars, AgentMemory())
        self.assertEqual(act["action"], "deposit_energy")  # deposits before buying

    def test_fixture_transition_inherits_resources_and_relations(self):
        import json

        fixture = json.loads(
            (
                Path(__file__).resolve().parents[2].parent
                / "docs/floors-3-4/fixtures/floor2-output.fixture.json"
            ).read_text()
        )
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor", fixture)
        self.assertEqual(s.chars["victor"].credits, 8)
        self.assertEqual(s.chars["victor"].integrity, 92)
        self.assertEqual(s.chars["adrian"].credits, 11)
        self.assertEqual(s.memories["lena"].betrayed_by, {"adrian": 1})
        # Victor trusts Lena (ALLY impression), distrusts Adrian: state crosses floors.
        from axiome.features.challenges_floors.common.social.models import impression

        self.assertEqual(impression(s.chars["victor"].relation_to("lena")), "ALLY")
        self.assertEqual(impression(s.chars["victor"].relation_to("adrian")), "WARY")
        # Inherited memory drives Lena: betrayed by Adrian, but Emma kept a
        # promise to her — proof exists, so she cooperates on turn 1.
        self.assertEqual(
            self.agents.floor3_choice("lena", 1, 5, list(ROLE_ORDER), {}, s.memories["lena"]),
            "cooperate",
        )


class LlmAdapterTests(unittest.TestCase):
    def _fake_opener(self, payload: dict, captured: dict):
        class Resp:
            def read(self):
                return json.dumps(payload).encode()

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def opener(req, timeout=None):
            captured["url"] = req.full_url
            captured["auth"] = req.headers.get("Authorization")
            captured["body"] = req.data
            return Resp()

        return opener

    def test_mock_mode_never_calls_network(self):
        from axiome.features.challenges_floors.session.llm_adapter import (
            adapter_from_env,
            choose_with_fallback,
        )

        self.assertIsNone(adapter_from_env({}))
        self.assertIsNone(adapter_from_env({"LLM_PROVIDER": "openai_compatible"}))  # no key/model
        self.assertEqual(
            choose_with_fallback(None, {}, ["cooperate"], "keep_reward"), "keep_reward"
        )

    def test_propose_validates_choice_and_falls_back(self):
        from axiome.features.challenges_floors.session.llm_adapter import (
            OpenAICompatibleAdapter,
            choose_with_fallback,
        )

        captured = {}
        good = {"choices": [{"message": {"content": '{"choice": "cooperate"}'}}]}
        ad = OpenAICompatibleAdapter(
            "https://api.x.ai/v1", "grok-test", "test-key", opener=self._fake_opener(good, captured)
        )
        self.assertEqual(ad.propose_choice({"turn": 1}, ["cooperate", "keep_reward"]), "cooperate")
        self.assertTrue(captured["url"].endswith("/chat/completions"))
        self.assertEqual(captured["auth"], "Bearer test-key")
        noisy = {
            "choices": [
                {"message": {"content": 'Voici ma décision: {"choice": "keep_reward"} fin.'}}
            ]
        }
        ad3 = OpenAICompatibleAdapter(
            "https://api.groq.com/openai/v1",
            "gpt-oss-20b",
            "k",
            opener=self._fake_opener(noisy, {}),
        )
        self.assertEqual(
            ad3.propose_choice({"turn": 1}, ["cooperate", "keep_reward"]), "keep_reward"
        )
        bad = {"choices": [{"message": {"content": '{"choice": "veto"}'}}]}
        ad2 = OpenAICompatibleAdapter(
            "https://api.x.ai/v1", "grok-test", "k", opener=self._fake_opener(bad, {})
        )
        self.assertEqual(choose_with_fallback(ad2, {}, ["cooperate"], "keep_reward"), "keep_reward")


if __name__ == "__main__":
    unittest.main()
