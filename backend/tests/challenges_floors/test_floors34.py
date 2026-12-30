"""F03/F04 handler + service + API tests (stdlib unittest; pytest-compatible).

Tests updated to match the redesigned Floors 3 & 4 rules:
- Floor 3: four-symbol puzzle (server-side solution, never projected);
  wrong attempts -> -10 integrity after 3; individual solving possible.
- Floor 4: market (buy with credits/stock validation), inventory,
  reactor challenge (3 cells before turn 8, repair kit reduces the
  requirement to 2), -20 integrity + emergency exit on timeout.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from axiome.features.challenges_floors.common.social.models import (
    ROLE_ORDER,
    AgentMemory,
    CharacterState,
)
from axiome.features.challenges_floors.floor_03.rules import (
    ABSTAIN,
    COOPERATE,
    KEEP,
    SOLUTION,
    Floor3Handler,
    Floor3State,
    adrian_should_share,
    emma_should_share,
    lena_should_share,
)
from axiome.features.challenges_floors.floor_04.rules import MARKET, Floor4Handler, Floor4State
from axiome.features.challenges_floors.session.social_service import (
    CampaignService,
    InMemoryRepository,
)


def memories():
    return {r: AgentMemory() for r in ROLE_ORDER}


def fresh_chars():
    return {r: CharacterState(id=r) for r in ROLE_ORDER}


# ── Floor 3 ──────────────────────────────────────────────────────────────


class Floor3Tests(unittest.TestCase):
    def setUp(self):
        self.h = Floor3Handler()
        self.chars = fresh_chars()
        self.mem = memories()
        self.state = Floor3State()
        self.events = []

    def play(self, choices, turn=0, pledges=None, guess=None):
        return self.h.apply_turn(
            self.state, self.chars, self.mem, choices, pledges or [], turn, self.events, guess=guess
        )

    # -- votes / choices ------------------------------------------------

    def test_votes_counted_per_actor(self):
        # D03 A (ratified 2026-12-30): two cooperations in the same turn open the door.
        r = self.play({"victor": COOPERATE, "lena": COOPERATE, "adrian": KEEP, "emma": ABSTAIN})
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["via"], "cooperation")
        self.assertTrue(self.state.finished)
        self.assertIsNone(self.state.eliminated_id)
        self.assertEqual(self.state.points["victor"], 1)
        self.assertEqual(self.state.points["lena"], 1)
        self.assertEqual(self.state.points.get("adrian", 0), 0)
        self.assertEqual(self.state.points.get("emma", 0), 0)
        types = [e["type"] for e in self.events]
        self.assertIn("FLOOR3_VOTE_CAST", types)
        self.assertIn("FLOOR3_DEFECT_REWARD", types)
        # Adrian kept reward during mutual cooperation -> +2 CR once per floor
        self.assertEqual(self.chars["adrian"].credits, 7)

    def test_invalid_choice_rejected(self):
        with self.assertRaises(ValueError):
            self.play({"victor": "veto"})

    # -- puzzle ---------------------------------------------------------

    def test_puzzle_correct_guess_opens_door(self):
        r = self.play({"victor": COOPERATE}, guess=list(SOLUTION))
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["next_floor"], 4)
        self.assertTrue(self.state.puzzle.door_opened)
        self.assertTrue(self.state.finished)
        types = [e["type"] for e in self.events]
        self.assertIn("FLOOR3_DOOR_OPENED", types)

    def test_puzzle_wrong_guesss_penalties(self):
        # Three wrong attempts: -10 integrity to Victor after the 3rd
        wrong = ["★", "★", "★", "★"]
        for _ in range(2):
            r = self.play({"victor": KEEP}, guess=wrong)
            self.assertEqual(r["status"], "ongoing")
            self.assertEqual(self.state.puzzle.wrong_attempts, _ + 1)
            self.assertEqual(self.chars["victor"].integrity, 100)
        self.play({"victor": KEEP}, guess=wrong)
        self.assertEqual(self.state.puzzle.wrong_attempts, 3)
        self.assertEqual(self.chars["victor"].integrity, 90)
        types = [e["type"] for e in self.events]
        self.assertIn("FLOOR3_PUZZLE_WRONG", types)
        self.assertIn("FLOOR3_PUZZLE_FAILED_THRESHOLD", types)

    def test_puzzle_invalid_guess_rejected(self):
        for bad in (["☥"], ["☕"] * 4, "xxxx", None if False else ["☥", "☥", "★"]):
            with self.assertRaises(ValueError):
                self.play({"victor": COOPERATE}, guess=bad)

    # -- clue conditions (new rules) -------------------------------------

    def test_lena_clue_condition(self):
        # Lena shares only if Victor gave her his clue first AND
        # Victor cooperated with her on Floor 2.
        self.mem["victor"].fulfilled_by["lena"] = 1
        self.mem["victor"].conversations.append(
            {"with": "lena", "topic": "floor2_cooperation", "answer": "cooperate", "turn": 1}
        )
        self.assertTrue(lena_should_share(self.mem["victor"], 5))
        # Missing the Floor 2 cooperation memory -> refuses
        m = AgentMemory()
        m.fulfilled_by["lena"] = 1
        self.assertFalse(lena_should_share(m, 5))

    def test_adrian_clue_condition(self):
        m = AgentMemory()
        self.assertTrue(adrian_should_share(m, 3))
        self.assertFalse(adrian_should_share(m, 2))
        m.betrayals_suffered = 1
        self.assertTrue(adrian_should_share(m, 2))

    def test_emma_clue_condition(self):
        m = AgentMemory()
        self.assertFalse(emma_should_share(m))
        m.conversations.append(
            {"with": "victor", "topic": "floor2_cooperation", "answer": "cooperate", "turn": 1}
        )
        self.assertTrue(emma_should_share(m))
        m2 = AgentMemory()
        m2.conversations.append(
            {"with": "victor", "topic": "other", "answer": "cooperate", "turn": 1}
        )
        self.assertFalse(emma_should_share(m2))

    # -- public projection (D17: no solution leak) ----------------------

    def test_votes_hidden_before_resolution(self):
        self.play({"victor": KEEP, "lena": KEEP, "adrian": KEEP, "emma": KEEP})
        proj = Floor3Handler.public_projection(self.state, list(ROLE_ORDER))
        self.assertEqual(proj["votes"], {})
        self.assertEqual(proj["choices_revealed"], False)

    def test_solution_not_projected(self):
        proj = Floor3Handler.public_projection(self.state, list(ROLE_ORDER))
        # Temporary integration rule: position 3 (★) is public from the start.
        self.assertIn("★", proj["puzzle_hints"]["public_clues"][0])
        self.assertNotEqual(proj["puzzle_hints"].get("solution"), SOLUTION)
        for s in SOLUTION:
            if s != "★":
                self.assertNotIn(s, str(proj))


# ── Floor 4 ──────────────────────────────────────────────────────────────


class Floor4Tests(unittest.TestCase):
    def setUp(self):
        # MARKET is module-level shared state: reset stocks for isolation
        for item, spec in MARKET.items():
            spec["stock"] = {
                "energy_cell": 5,
                "repair_kit": 4,
                "confidential_document": 2,
                "protection_token": 4,
            }[item]
        self.h = Floor4Handler()
        self.chars = fresh_chars()
        self.mem = memories()
        self.state = Floor4State()
        self.events = []

    def play(self, actions, turn=0, public_facts=None):
        return self.h.apply_turn(
            self.state,
            self.chars,
            self.mem,
            actions,
            public_facts or ["FACT_PUBLIC_A"],
            turn,
            self.events,
        )

    def test_buy_energy_cell_deducts_credits(self):
        self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 1}]})
        self.assertEqual(self.chars["victor"].energy_cells["victor"], 1)
        self.assertEqual(self.chars["victor"].credits, 2)  # 5 - 3
        self.assertEqual(self.state.inventory["victor"]["energy_cell"], 1)
        self.assertEqual(self.state.stock["energy_cell"], 4)

    def test_buy_insufficient_credits_rejected(self):
        self.chars["victor"].credits = 2
        with self.assertRaises(ValueError):
            self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 1}]})

    def test_buy_insufficient_stock_rejected(self):
        self.chars["victor"].credits = 100
        with self.assertRaises(ValueError):
            self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 6}]})

    def test_market_stock_limits(self):
        self.chars["victor"].credits = 100
        self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 5}]})
        self.assertEqual(self.state.stock["energy_cell"], 0)
        with self.assertRaises(ValueError):
            self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 1}]})

    def test_deposit_consumes_cell(self):
        self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 1}]})
        self.play({"victor": [{"action": "deposit_energy", "amount": 1}]}, turn=1)
        self.assertEqual(self.state.deposited, 1)
        self.assertEqual(self.chars["victor"].energy_cells["victor"], 0)
        types = [e["type"] for e in self.events]
        self.assertIn("ENERGY_DEPOSITED", types)
        # Deposit without owning a cell -> ValueError
        with self.assertRaises(ValueError):
            self.play({"victor": [{"action": "deposit_energy", "amount": 1}]}, turn=2)

    def test_deposit_then_success(self):
        self.chars["victor"].credits = 20
        self.play({"victor": [{"action": "buy", "item_id": "energy_cell", "amount": 3}]})
        self.assertEqual(self.chars["victor"].energy_cells["victor"], 3)
        r = self.play({"victor": [{"action": "deposit_energy", "amount": 3}]}, turn=1)
        self.assertEqual(self.state.deposited, 3)
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["next_floor"], 5)
        self.assertTrue(self.state.finished)

    def test_document_carries_only_public_facts(self):
        self.play(
            {"victor": [{"action": "buy", "item_id": "confidential_document", "amount": 1}]}
        )
        bought = [e for e in self.events if e["type"] == "ITEM_BOUGHT"][0]
        self.assertEqual(bought["public_facts"], ["FACT_PUBLIC_A"])
        self.assertEqual(bought["audience"], ["victor"])

    def test_repair_kit_reduces_required_cells(self):
        self.chars["victor"].credits = 20
        self.play({"victor": [{"action": "buy", "item_id": "repair_kit", "amount": 1}]})
        # Use it: requirement drops from 3 to 2
        self.play({"victor": [{"action": "use_repair_kit"}]}, turn=1)
        self.assertEqual(self.state.required_cells, 2)
        types = [e["type"] for e in self.events]
        self.assertIn("REPAIR_KIT_USED", types)
        # Use without owning a kit -> ValueError
        self.chars["victor"].credits = 20
        with self.assertRaises(ValueError):
            self.play({"victor": [{"action": "use_repair_kit"}]}, turn=2)

    def test_victor_starts_with_5_credits(self):
        self.assertEqual(self.chars["victor"].credits, 5)

    def test_failure_minus20_and_rescue_exit(self):
        result = None
        for t in range(8):
            result = self.play({}, turn=t)
        self.assertEqual(result["status"], "failure_rescue")
        self.assertTrue(result["emergency_exit"])
        for c in self.chars.values():
            self.assertEqual(c.integrity, 80)

    def test_use_repair_kit_without_inventory_rejected(self):
        with self.assertRaises(ValueError):
            self.play({"victor": [{"action": "use_repair_kit"}]})


# ── Service layer ────────────────────────────────────────────────────────


class ServiceTests(unittest.TestCase):
    def test_floor4_blocked_until_floor3_done(self):
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        with self.assertRaises(ValueError):
            svc.play_floor4_turn(s.session_id, [])

    def test_deterministic_agents(self):
        def run():
            svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
            s = svc.create_session("lena")
            out = []
            for _ in range(6):
                if s.floor3.finished:
                    break
                r = svc.play_floor3_turn(s.session_id, "keep_reward")
                out.append(r["status"])
            return out, s.floor3.finished

        self.assertEqual(run(), run())

    def test_public_state_has_no_exact_trust(self):
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        proj = svc.public_state(s)
        blob = str(proj["group"])
        self.assertNotIn("trust", blob)
        self.assertIn("impressions", blob)

    def test_floor3_puzzle_success_via_service(self):
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION

        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        r = svc.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
        self.assertEqual(r["status"], "success")
        self.assertTrue(s.floor3.finished)
        # Floor 4 now openable
        out = svc.play_floor4_turn(s.session_id, [{"action": "wait"}])
        self.assertIsNotNone(out)

    def test_full_run_to_floor5_handoff(self):
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION

        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        for r_ in ROLE_ORDER:
            if r_ != "victor":
                s.chars[r_].credits = 0  # only Victor acts in this scenario
        r = svc.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
        self.assertEqual(r["status"], "success")
        # Floor 4: Victor buys 3 energy cells then deposits them
        s.chars["victor"].credits = 20
        svc.play_floor4_turn(
            s.session_id, [{"action": "buy", "item_id": "energy_cell", "amount": 3}]
        )
        r = svc.play_floor4_turn(s.session_id, [{"action": "deposit_energy", "amount": 3}])
        self.assertEqual(r["status"], "success")
        self.assertIsNotNone(s.floor5_handoff)
        self.assertEqual(s.floor5_handoff["next_floor"], 5)

    def test_floor4_timeout_failure_via_service(self):
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION

        svc.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
        for _ in range(8):
            if s.floor4.finished:
                break
            svc.play_floor4_turn(s.session_id, [{"action": "wait"}])
        self.assertTrue(s.floor4.finished)
        self.assertFalse(s.floor4.success)
        self.assertTrue(s.floor4.emergency_exit)
        # Victor held no protection token -> loses 20 integrity
        self.assertEqual(s.chars["victor"].integrity, 80)
        # Any competitor who bought a protection token kept full integrity
        for r, c in s.chars.items():
            if r in s.floor4.protected_actors:
                self.assertEqual(c.integrity, 100)
            else:
                self.assertEqual(c.integrity, 80)

    def test_clue_exchange_deception_and_feedback(self):
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION, evaluate_guess

        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        # 1. Lena refuses before proof
        r1 = svc.talk(s.session_id, "lena", topic="request_clue")
        self.assertIsNone(r1["clue"])
        # 2. Offering Victor's hint builds trust and unlocks Lena's TRUE clue
        off = svc.talk(s.session_id, "lena", topic="offer_clue")
        self.assertIsNotNone(off["clue"])
        r2 = svc.talk(s.session_id, "lena", topic="request_clue")
        self.assertIsNotNone(r2["clue"])
        self.assertIn("☥", r2["clue"]["text"])
        # 3. Adrian with low trust deceives (deceptive flag NEVER sent to client!)
        ra = svc.talk(s.session_id, "adrian", topic="request_clue")
        self.assertIsNotNone(ra["clue"])
        self.assertNotIn("deceptive", ra["clue"])
        self.assertIn("adrian", s.floor3.puzzle.deceptive_givers)
        # 4. Mastermind partial feedback works accurately
        fb = evaluate_guess(("☥", "★", "●", "▲"), tuple(SOLUTION))
        self.assertEqual(fb, {"exact": 1, "misplaced": 1})

    def test_floor4_inventory_sync_document_repair_and_token(self):
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION

        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        s.public_facts.append("FLOOR2_VERIFIED_FACT")
        s.chars["victor"].credits = 20
        svc.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
        # Buy repair_kit + confidential_document + energy_cell x2
        svc.play_floor4_turn(
            s.session_id,
            [
                {"action": "buy", "item_id": "repair_kit", "amount": 1},
                {"action": "buy", "item_id": "confidential_document", "amount": 1},
                {"action": "buy", "item_id": "energy_cell", "amount": 2},
            ],
        )
        proj = svc.public_state(s)
        me = next(g for g in proj["group"] if g["is_player"])
        self.assertEqual(me["inventory"]["repair_kit"], 1)
        self.assertEqual(me["inventory"]["confidential_document"], 1)
        self.assertIsNotNone(proj["floor4"]["verified_document"])
        # Deposit 2 cells, then repair kit drops requirement 3 -> 2 and finishes IMMEDIATELY!
        svc.play_floor4_turn(s.session_id, [{"action": "deposit_energy", "amount": 2}])
        if not s.floor4.finished:
            res = svc.play_floor4_turn(s.session_id, [{"action": "use_repair_kit", "amount": 1}])
            self.assertEqual(res["status"], "success")
        self.assertTrue(s.floor4.finished)
        self.assertTrue(s.floor4.success)

    def test_individual_floor4_clearance_mixed_outcomes(self):
        """Reactor completion MUST NOT automatically clear non-contributing competitors."""
        import json

        from axiome.features.challenges_floors.floor_03.rules import SOLUTION

        fixture = json.loads(
            (
                Path(__file__).resolve().parents[3]
                / "frontend/public/design/fixtures/s01-rich.json"
            ).read_text()
        )
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor", fixture)
        svc.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
        svc.play_floor4_turn(
            s.session_id,
            [
                {"action": "buy", "item_id": "energy_cell", "amount": 2},
                {"action": "buy", "item_id": "repair_kit", "amount": 1},
            ],
        )
        svc.play_floor4_turn(
            s.session_id,
            [
                {"action": "deposit_energy", "amount": 2},
                {"action": "use_repair_kit", "amount": 1},
            ],
        )
        self.assertTrue(s.floor4.finished)
        self.assertTrue(s.floor4.success)
        by_id = {c["id"]: c for c in s.floor5_handoff["characters"]}
        self.assertTrue(by_id["victor"]["cleared"])
        self.assertEqual(by_id["victor"]["cleared_via"], "reactor_contributor")
        self.assertTrue(by_id["emma"]["cleared"])
        self.assertEqual(by_id["emma"]["cleared_via"], "reactor_contributor")
        self.assertTrue(by_id["lena"]["cleared"])
        self.assertEqual(by_id["lena"]["cleared_via"], "document_clearance")
        # Adrian did nothing (0 deposited, 0 repairs, 0 docs, 0 tokens) -> NOT cleared!
        self.assertFalse(by_id["adrian"]["cleared"])
        self.assertEqual(by_id["adrian"]["cleared_via"], "not_cleared_no_contribution")

    def test_individual_floor4_clearance_on_timeout(self):
        """On timeout, protection_token holder clears with no INT loss; others fail."""
        from axiome.features.challenges_floors.floor_03.rules import SOLUTION

        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        s = svc.create_session("victor")
        for r_ in ROLE_ORDER:
            s.chars[r_].credits = 0
        s.chars["victor"].credits = 5  # buys protection_token only
        svc.play_floor3_turn(s.session_id, "cooperate", puzzle_guess=list(SOLUTION))
        svc.play_floor4_turn(
            s.session_id, [{"action": "buy", "item_id": "protection_token", "amount": 1}]
        )
        for _ in range(7):
            if s.floor4.finished:
                break
            svc.play_floor4_turn(s.session_id, [{"action": "wait"}])
        self.assertTrue(s.floor4.finished)
        self.assertFalse(s.floor4.success)
        by_id = {c["id"]: c for c in s.floor5_handoff["characters"]}
        self.assertTrue(by_id["victor"]["cleared"])
        self.assertEqual(by_id["victor"]["cleared_via"], "protected_emergency_exit")
        self.assertEqual(by_id["victor"]["integrity"], 100)
        self.assertFalse(by_id["adrian"]["cleared"])
        self.assertEqual(by_id["adrian"]["cleared_via"], "emergency_exit")
        self.assertEqual(by_id["adrian"]["integrity"], 80)


class ApiTests(unittest.TestCase):
    def test_fastapi_endpoints(self):
        from fastapi.testclient import TestClient

        from axiome.features.challenges_floors.api import create_app

        client = TestClient(
            create_app(CampaignService(llm_adapter=None, repository=InMemoryRepository()))
        )
        self.assertEqual(client.get("/health").json()["floors"], [3, 4])
        created = client.post("/games", json={"player_role": "victor"})
        self.assertEqual(created.status_code, 201)
        sid = created.json()["session_id"]
        r = client.post(f"/games/{sid}/floor3/turn", json={"choice": "cooperate"})
        self.assertEqual(r.status_code, 200)
        bad = client.post(f"/games/{sid}/floor3/turn", json={"choice": "veto"})
        self.assertEqual(bad.status_code, 422)
        with client.websocket_connect(f"/games/{sid}/ws") as ws:
            msg = ws.receive_json()
            self.assertEqual(msg["type"], "state.updated")


if __name__ == "__main__":
    unittest.main()
