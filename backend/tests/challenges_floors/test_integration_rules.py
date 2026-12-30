"""Tests des règles temporaires d'intégration 2 -> 3 -> 4 (branche integration/floors-3-4).

Toutes les vérifications passent par les actions réelles du service : aucune
lecture de l'état serveur pour deviner le code, uniquement les informations que
le joueur peut réellement obtenir (projection + `/talk`).
"""

from __future__ import annotations

import re
import unittest
from itertools import combinations, product
from types import SimpleNamespace

from axiome.features.challenges_floors.common.bonds import impression as floor2_impression
from axiome.features.challenges_floors.common.social.models import ROLE_ORDER, impression
from axiome.features.challenges_floors.floor_03.rules import (
    ADRIAN_DECEPTION_TEXT,
    CHARACTER_AR,
    CHARACTER_CLUE,
    PUBLIC_POSITION_3_CLUE,
)
from axiome.features.challenges_floors.session.social_floors import (
    TRUST_TO_RELATIONS,
    previous_floor_result_from_floor_two,
)
from axiome.features.challenges_floors.session.social_service import (
    CampaignService,
    InMemoryRepository,
)

TRUST_VALUES = (-3, -2, -1, 0, 1, 2, 3)


def _floor2_state(survivors: tuple[str, ...], trust_value: int):
    """État minimal de fin d'étage 2 pour l'adaptateur."""
    pairs = {frozenset(pair): trust_value for pair in combinations(survivors, 2)}
    return SimpleNamespace(
        survivors=list(survivors),
        eliminated=None,
        points={r: 5 for r in survivors},
        trust=pairs,
        trust_between=lambda a, b: pairs[frozenset((a, b))],
    )


def _parse_clue(text: str) -> tuple[dict[int, str], bool]:
    """Extrait uniquement ce que le texte d'indice dit au joueur."""
    known: dict[int, str] = {}
    pair = False
    symbol = re.search(r"\((.)\)", text)
    if "الموضع الثالث" in text:
        assert symbol and symbol.group(1) == "★"
        known[2] = "★"
    elif "الموضع الأول" in text and symbol:
        known[0] = symbol.group(1)
    elif "الموضع الثاني يطابق الموضع الأول" in text:
        pair = True
    elif "الموضع الرابع" in text and symbol:
        known[3] = symbol.group(1)
    return known, pair


class TrustMappingTests(unittest.TestCase):
    def test_all_seven_values_keep_the_same_impression_and_are_symmetric(self):
        for value in TRUST_VALUES:
            with self.subTest(trust=value):
                trust, hostility = TRUST_TO_RELATIONS[value]
                self.assertEqual(hostility, 60 if value in (-2, -3) else 0)
                rel_a_to_b = SimpleNamespace(
                    trust=trust, affinity=50, suspicion=0, hostility=hostility
                )
                rel_b_to_a = SimpleNamespace(
                    trust=trust, affinity=50, suspicion=0, hostility=hostility
                )
                # impression() in floors 3-4 matches common/bonds.impression() in floors 1-2.
                self.assertEqual(impression(rel_a_to_b), floor2_impression(value))
                self.assertEqual(impression(rel_b_to_a), floor2_impression(value))

    def test_adapter_sets_100_integrity_points_credits_and_empty_memories(self):
        state = _floor2_state(ROLE_ORDER, 1)
        state.points = {"victor": 7, "lena": 4, "adrian": 9, "emma": 2}
        result = previous_floor_result_from_floor_two(state)
        self.assertEqual(result["memories"], {})
        self.assertEqual(result["private_notes"], {})
        self.assertEqual(result["public_events"], [])
        self.assertEqual(result["floor_history"], {})
        chars = {c["id"]: c for c in result["characters"]}
        for role in ROLE_ORDER:
            self.assertEqual(chars[role]["integrity"], 100)
            self.assertEqual(chars[role]["credits"], state.points[role])
            self.assertFalse(chars[role]["eliminated"])
            self.assertEqual(chars[role]["inventory"], {})
            for target in ROLE_ORDER:
                if target != role:
                    self.assertEqual(
                        (
                            chars[role]["relations"][target]["trust"],
                            chars[role]["relations"][target]["hostility"],
                        ),
                        TRUST_TO_RELATIONS[1],
                    )


class Floor3SolvabilityTests(unittest.TestCase):
    """672 configurations : 4 joueurs × 6 ensembles de survivants × 7 valeurs de confiance."""

    def test_every_configuration_solvable_via_real_service_actions_within_5_turns(self):
        cases = 0
        for player in ROLE_ORDER:
            for size in (2, 3):
                for others in combinations([r for r in ROLE_ORDER if r != player], size - 1):
                    survivors = tuple(sorted((player, *others)))
                    for trust_values in product(TRUST_VALUES, repeat=len(others)):
                        cases += 1
                        with self.subTest(player=player, survivors=survivors, trust=trust_values):
                            state = _floor2_state(survivors, 0)
                            for target, value in zip(others, trust_values, strict=True):
                                state.trust[frozenset((player, target))] = value
                            result = previous_floor_result_from_floor_two(state)
                            svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
                            session = svc.create_session(player, result)
                            sid = session.session_id
                            view = svc.public_state(session)
                            self.assertEqual(
                                {c["id"] for c in view["group"] if not c["eliminated"]},
                                set(survivors),
                            )
                            hints = view["floor3"]["puzzle_hints"]
                            self.assertIn(PUBLIC_POSITION_3_CLUE, hints["public_clues"])
                            self.assertEqual(hints["own_clue"], CHARACTER_CLUE[player])
                            for role in ROLE_ORDER:
                                if role not in survivors:
                                    self.assertTrue(
                                        any(
                                            text.startswith(f"{CHARACTER_AR[role]}:")
                                            for text in hints["public_clues"]
                                        ),
                                        f"clue of eliminated {role} must be public",
                                    )

                            known: dict[int, str] = {}
                            equal_first_two = False
                            for clue_text in [*hints["public_clues"], hints["own_clue"]]:
                                pos, pair = _parse_clue(clue_text)
                                known.update(pos)
                                equal_first_two |= pair

                            # Real /talk actions: never target self; offer before request.
                            player_name = CHARACTER_AR[player]
                            for target in others:
                                self.assertNotEqual(target, player)
                                before = svc.get(sid).chars[target].relation_to(player)
                                if before.hostility >= 60:
                                    refused = svc.talk(sid, target, topic="request_clue")
                                    self.assertIsNone(refused["clue"])
                                    self.assertEqual(refused["message"]["speakerId"], target)
                                    if player != "victor":
                                        self.assertNotIn("يا فيكتور", refused["message"]["text"])
                                offered = svc.talk(sid, target, topic="offer_clue")
                                self.assertEqual(offered["clue"]["hint"], CHARACTER_CLUE[player])
                                if player != "victor":
                                    self.assertNotIn("يا فيكتور", offered["message"]["text"])
                                else:
                                    self.assertIn(f"يا {player_name}", offered["message"]["text"])
                                after = svc.get(sid).chars[target].relation_to(player)
                                self.assertEqual(
                                    after.hostility,
                                    0,
                                    "offering clears only this target's hostility",
                                )
                                requested = svc.talk(sid, target, topic="request_clue")
                                if target == "victor":
                                    # Victor's starting hint carries no positional clue;
                                    # it is already public/own, so no request is needed.
                                    self.assertIsNone(requested["clue"])
                                    continue
                                self.assertIsNotNone(
                                    requested["clue"], f"{target} must share after offer"
                                )
                                self.assertEqual(requested["clue"]["from"], target)
                                self.assertNotEqual(
                                    requested["clue"]["text"], ADRIAN_DECEPTION_TEXT
                                )
                                pos, pair = _parse_clue(requested["clue"]["text"])
                                known.update(pos)
                                equal_first_two |= pair

                            self.assertTrue(equal_first_two, "equality must be learned from a clue")
                            if equal_first_two and (0 in known or 1 in known):
                                if 0 in known:
                                    known[1] = known[0]
                                else:
                                    known[0] = known[1]
                            self.assertEqual(sorted(known), [0, 1, 2, 3], "all positions deducible")

                            # Solve on turn 1 with the deduced sequence, within the 5-turn limit.
                            played = svc.play_floor3_turn(
                                sid, "cooperate", puzzle_guess=[known[i] for i in range(4)]
                            )
                            self.assertEqual(played["status"], "success")
                            self.assertTrue(played["projection"]["floor3"]["success"])
                            self.assertLessEqual(played["projection"]["floor3"]["turn"], 5)
                            self.assertEqual(
                                {
                                    c["id"]
                                    for c in played["projection"]["group"]
                                    if not c["eliminated"]
                                },
                                set(survivors),
                            )
        self.assertEqual(cases, 672)


class PlayerRelativeRulesTests(unittest.TestCase):
    def test_offer_changes_only_target_hostility_toward_player(self):
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        session = svc.create_session(
            "lena", previous_floor_result_from_floor_two(_floor2_state(ROLE_ORDER, -3))
        )
        svc.talk(session.session_id, "adrian", topic="offer_clue")
        for source in ROLE_ORDER:
            for target in ROLE_ORDER:
                if source != target:
                    expected = 0 if (source, target) == ("adrian", "lena") else 60
                    self.assertEqual(session.chars[source].relation_to(target).hostility, expected)

    def setUp(self):
        self.svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        previous = previous_floor_result_from_floor_two(_floor2_state(ROLE_ORDER, 0))
        self.session = self.svc.create_session("lena", previous)
        self.sid = self.session.session_id

    def test_hostile_character_refuses_without_offer(self):
        state = _floor2_state(ROLE_ORDER, -3)
        svc = CampaignService(llm_adapter=None, repository=InMemoryRepository())
        session = svc.create_session("lena", previous_floor_result_from_floor_two(state))
        for target in ("victor", "adrian", "emma"):
            reply = svc.talk(session.session_id, target, topic="request_clue")
            self.assertIsNone(reply["clue"])
            self.assertEqual(
                svc.get(session.session_id).chars[target].relation_to("lena").hostility, 60
            )

    def test_puzzle_penalty_follows_player_and_expiration_has_no_collective_penalty(self):
        wrong = ["✦", "✦", "✦", "✦"]
        s = self.svc.get(self.sid)
        for _ in range(3):
            if s.floor3.finished:
                break
            self.svc.play_floor3_turn(self.sid, "abstain", puzzle_guess=wrong)
        if s.floor3.puzzle.wrong_attempts >= 3:
            self.assertEqual(s.chars["lena"].integrity, 90)
            self.assertTrue(s.floor3.puzzle.integrity_penalty_applied)
        self.assertEqual(s.chars["victor"].integrity, 100, "penalty follows the player")
        while not s.floor3.finished:
            self.svc.play_floor3_turn(self.sid, "abstain", puzzle_guess=wrong)
        # D03 ratified: no -10 INT to everyone at expiration; exactly one elimination.
        for role in ("victor", "adrian", "emma"):
            self.assertEqual(s.chars[role].integrity, 100)
        if not s.floor3.success:
            eliminated = [r for r in ROLE_ORDER if s.chars[r].eliminated]
            self.assertEqual(eliminated, [s.floor3.eliminated_id])

    def test_dialogue_uses_player_name_and_self_talk_is_rejected(self):
        with self.assertRaises(ValueError):
            self.svc.talk(self.sid, "lena")
        reply = self.svc.talk(self.sid, "victor", topic="request_clue")
        self.assertIn("يا لينا", reply["message"]["text"])
        self.assertNotIn("يا فيكتور", reply["message"]["text"])
        negotiation = self.svc.talk(self.sid, "victor")
        self.assertNotIn("يا فيكتور", negotiation["message"]["text"])
        refusal = self.svc.talk(self.sid, "victor", answer=False)
        self.assertIn("يا لينا", refusal["message"]["text"])
        self.assertNotIn("يا فيكتور", refusal["message"]["text"])

    def test_engine_never_registers_a_self_pledge(self):
        from axiome.features.challenges_floors.common.social.models import AgentMemory
        from axiome.features.challenges_floors.floor_03.rules import Floor3Handler

        s = self.svc.get(self.sid)
        Floor3Handler().apply_turn(
            s.floor3,
            s.chars,
            {r: AgentMemory() for r in ROLE_ORDER},
            {r: "cooperate" for r in ROLE_ORDER},
            [{"obligor": "lena", "beneficiary": "lena"}],
            0,
            [],
        )
        self.assertNotIn(
            "lena",
            [p.obligor for p in s.floor3.pledges if p.beneficiary == "lena"],
        )


if __name__ == "__main__":
    unittest.main()
