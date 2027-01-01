"""Floor 3 — Four-Symbol Gate Puzzle with Strategic Clue Exchange & Simultaneous Dilemma.

Coherent competitive rules (server arbitrates everything; D08/D17 privacy preserved):
- All four competitors (Victor, Lena, Adrian, Emma) act independently to win.
- Solution is server-side only (never projected).
- Each character owns one accurate starting clue (the player always sees their own;
  eliminated characters' clues become public at floor start). TEMPORARY integration
  rules: position 3 (★) is public from the start so the fixed puzzle is always solvable.
- Each NPC privately holds a distinct clue:
  * Lena (proof-first skeptic): TRUE clue about position 1 (☥).
  * Emma (reciprocal protector): TRUE clue about position 2 (matches position 1).
  * Adrian (calculating manipulator): TRUE clue about position 4 (◆), OR he may
    DECEIVE with a misleading claim about position 3 (☢) when trust/leverage is low.
- Mastermind-style partial feedback ({exact, misplaced}) lets a player genuinely
  deduce the sequence solo or verify/refute NPC claims.
- Simultaneous secret choice each turn: cooperate / keep_reward / abstain.
  * Votes stay hidden until reveal at floor resolution (D17).
  * D03 A (ratified 2026-12-30, DECISIONS_APPROVED §5.2): the door opens as soon as
    min(2, active) characters cooperate in the same turn. Each cooperation is one point
    (P-D03-1); points start at 0 on this floor and are never carried over.
  * The breakthrough turn rewards each keep_reward competitor +2 CR once, and adds
    +5 rapport between cooperators. Formal COOPERATE_NEXT commitments resolve next turn
    via D06 effects; those still pending when the floor resolves are CANCELLED (D05).
- Local extension kept by the owner: a correct 4-symbol submission also opens the door
  (solver +3 CR); three wrong submissions cost the submitter -10 INT once.
- Expiration after turn 5 without success eliminates exactly one active character:
  fewest points, then lowest integrity, then fewest credits, then the LAST role in stable
  order (P-D03-2). No collective integrity penalty. Success on turn 5 wins over expiration.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..common.characters import first_name
from ..common.social.models import (
    ROLE_ORDER,
    AgentMemory,
    CharacterState,
    Commitment,
    apply_commitment_outcome,
    clamp,
    impression,
)
from ..common.text import tr

# Server-side 4-symbol solution (never projected raw to clients)
SOLUTION = ["☥", "☥", "★", "◆"]

# Puzzle symbol pool (8 distinct UI symbols)
PUZZLE_SYMBOLS = ["☥", "✦", "☢", "✧", "◆", "★", "●", "▲"]

COOPERATE = "cooperate"
KEEP = "keep_reward"
ABSTAIN = "abstain"
VALID_CHOICES = (COOPERATE, KEEP, ABSTAIN)

# Accurate private clues (consistent with SOLUTION = ["☥", "☥", "★", "◆"]). French source text:
# English and Arabic come from `translations/floor_03.py` when the view is sent.
VICTOR_HINT_TEXT = "Deux des quatre symboles de la solution sont identiques."
LENA_CLUE_TEXT = "La première position de la séquence est (☥)."
EMMA_CLUE_TEXT = "La deuxième position est identique à la première (une paire)."
ADRIAN_CLUE_TEXT = "La quatrième position de la séquence est (◆)."
ADRIAN_DECEPTION_TEXT = "Je crois que la troisième position est (☢). Essaie-la en premier."

# Temporary integration rules (approved, documented in docs/floors-3-4/LOCAL-RULES.md):
# position 3 is public from the start so the fixed puzzle is always solvable;
# every character owns one true clue, shown to its player and made public on elimination.
PUBLIC_POSITION_3_CLUE = "La troisième position de la séquence est (★)."
CHARACTER_CLUE: dict[str, str] = {
    "victor": VICTOR_HINT_TEXT,
    "lena": LENA_CLUE_TEXT,
    "emma": EMMA_CLUE_TEXT,
    "adrian": ADRIAN_CLUE_TEXT,
}


# --- Condition predicates (kept exported & consistent with clue rules) ----


def lena_should_share(memory: AgentMemory, victor_credits: int) -> bool:
    """Lena shares her true clue only with reciprocal proof AND cooperation history."""
    has_given_clue = "lena" in memory.fulfilled_by
    has_cooperated_f2 = any(
        c.get("with") == "lena" and c.get("topic") == "floor2_cooperation"
        for c in memory.conversations
    )
    return has_given_clue and has_cooperated_f2 and victor_credits > 0


def adrian_should_share(memory: AgentMemory, victor_credits: int) -> bool:
    """Adrian shares information when leveraged by credits or past betrayals."""
    return victor_credits >= 3 or memory.betrayals_suffered >= 1


def emma_should_share(memory: AgentMemory) -> bool:
    """Emma shares if she remembers Victor cooperating with her previously."""
    return any(
        c.get("with") == "victor" and c.get("topic") == "floor2_cooperation"
        for c in memory.conversations
    )


def evaluate_clue_exchange(
    target: str,
    target_char: CharacterState,
    target_memory: AgentMemory,
    requester_id: str,
    requester_char: CharacterState,
    floor3_turn: int,
    player_shared_clue_with: set[str],
    player_cooperated_this_floor: bool,
) -> tuple[str, str | None, bool, int | None]:
    """Evaluate dynamically whether `target` shares a true clue, deceives, or refuses.

    Returns (outcome, clue_text, is_deceptive, known_position_1based).
    Outcomes: "shared_true" | "deceived" | "refused".
    """
    imp = impression(target_char.relation_to(requester_id))
    rel = target_char.relation_to(requester_id)
    if imp == "HOSTILE":
        return ("refused", None, False, None)

    has_f2_coop = any(
        c.get("with") == requester_id
        and c.get("topic") in ("floor2_cooperation", "cooperate")
        and c.get("answer") in ("accepted", "cooperate", "kept")
        for c in target_memory.conversations
    )
    has_fulfilled = target_memory.fulfilled_by.get(requester_id, 0) > 0
    player_gave_clue = target in player_shared_clue_with
    betrayed_by_req = target_memory.betrayed_by.get(requester_id, 0)

    if target == "lena":
        # Proof-first skeptic: refuses without proof; shares true pos 1 once proven.
        if (
            player_gave_clue
            or has_fulfilled
            or (has_f2_coop and rel.trust >= 50)
            or rel.trust >= 68
        ):
            if betrayed_by_req == 0 or player_gave_clue:
                return ("shared_true", LENA_CLUE_TEXT, False, 1)
        return ("refused", None, False, None)

    if target == "emma":
        # Reciprocal competitor: shares true pos 2 if not betrayed twice & sees goodwill.
        if betrayed_by_req >= 2:
            return ("refused", None, False, None)
        if (
            has_f2_coop
            or has_fulfilled
            or player_gave_clue
            or player_cooperated_this_floor
            or rel.trust >= 55
        ):
            return ("shared_true", EMMA_CLUE_TEXT, False, 2)
        return ("refused", None, False, None)

    if target == "adrian":
        # Manipulator: shares truth under strong leverage/pressure; otherwise may deceive!
        strong_leverage = (player_gave_clue and (has_fulfilled or rel.trust >= 55)) or (
            floor3_turn >= 3 and requester_char.credits <= target_char.credits and rel.trust >= 45
        )
        if strong_leverage:
            return ("shared_true", ADRIAN_CLUE_TEXT, False, 4)
        # If Adrian has credits/room to sabotage a wary/neutral rival, he misleads!
        if requester_char.credits >= 3 or betrayed_by_req > 0 or floor3_turn >= 1:
            if rel.trust < 60:
                return ("deceived", ADRIAN_DECEPTION_TEXT, True, 3)
        return ("refused", None, False, None)

    return ("refused", None, False, None)


def evaluate_guess(
    guess: tuple[str, str, str, str], solution: tuple[str, str, str, str]
) -> dict[str, int]:
    """Mastermind-style feedback without leaking the secret solution."""
    exact = sum(1 for a, b in zip(guess, solution, strict=True) if a == b)
    rem_g: dict[str, int] = {}
    rem_s: dict[str, int] = {}
    for a, b in zip(guess, solution, strict=True):
        if a != b:
            rem_g[a] = rem_g.get(a, 0) + 1
            rem_s[b] = rem_s.get(b, 0) + 1
    misplaced = sum(min(rem_g[sym], rem_s.get(sym, 0)) for sym in rem_g)
    return {"exact": exact, "misplaced": misplaced}


# --- Puzzle & Floor 3 state -----------------------------------------------


@dataclass
class PuzzleState:
    solution: tuple[str, str, str, str] = field(default_factory=lambda: tuple(SOLUTION))
    submission: tuple[str, str, str, str] | None = None
    wrong_attempts: int = 0
    door_opened: bool = False
    solver_id: str | None = None
    # Clues received by Victor only (giver -> clue text; never marks lies explicitly!)
    clues_received: dict[str, str] = field(default_factory=dict)
    # Server-only deception log (NEVER projected to client!)
    deceptive_givers: set[str] = field(default_factory=set)
    # Positions Victor believes he knows from clues (1-4)
    known_positions: set[int] = field(default_factory=set)
    # NPCs with whom Victor has shared his free starting hint
    shared_clue_with: set[str] = field(default_factory=set)
    # Conversation topics related to floor 3 clues
    clue_conversation_topics: set[str] = field(default_factory=set)
    # Deduction log for UI feedback: [{"guess": [...], "exact": int, "misplaced": int, "turn": int}]
    attempts_history: list[dict] = field(default_factory=list)
    integrity_penalty_applied: bool = False


@dataclass
class Floor3State:
    turn: int = 0
    points: dict[str, int] = field(default_factory=dict)
    votes_by_turn: dict[int, dict[str, str]] = field(default_factory=dict)
    pledges: list[Commitment] = field(default_factory=list)
    finished: bool = False
    success: bool = False
    eliminated_id: str | None = None
    rewarded_turn: int | None = None
    puzzle: PuzzleState = field(default_factory=PuzzleState)


def _validate_guess(guess) -> tuple[str, str, str, str]:
    if not isinstance(guess, (list, tuple)) or len(guess) != 4:
        raise ValueError(f"invalid puzzle submission (expected 4 symbols): {guess!r}")
    for s in guess:
        if s not in PUZZLE_SYMBOLS:
            raise ValueError(f"invalid puzzle symbol {s!r} (allowed: {PUZZLE_SYMBOLS})")
    return (guess[0], guess[1], guess[2], guess[3])


class Floor3Handler:
    def __init__(self):
        self.config = type(
            "Cfg",
            (),
            {
                "max_turns": 5,
                "base_threshold": 2,
                "reward_credits": 2,
                "solver_bonus_credits": 3,
                "puzzle_failure_penalty": 10,
                "solo_adaptive": True,
            },
        )()

    @staticmethod
    def _close_floor(state: Floor3State, global_turn: int, events: list[dict]) -> None:
        """D05: obligations made impossible by the floor change are cancelled, no penalty."""
        for c in state.pledges:
            if c.status == "PENDING":
                c.status = "CANCELLED"
                events.append(
                    {
                        "type": "COMMITMENT_CANCELLED",
                        "commitment_id": c.commitment_id,
                        "kind": c.kind,
                        "obligor": c.obligor,
                        "beneficiary": c.beneficiary,
                        "reason": "floor_resolved",
                        "audience": sorted({c.obligor, c.beneficiary}),
                    }
                )

    @staticmethod
    def public_projection(
        state: Floor3State,
        active: list[str],
        player_role: str | None = None,
        eliminated_roles: list[str] | None = None,
    ) -> dict:
        last = state.votes_by_turn.get(max(state.votes_by_turn, default=0), {})
        revealed = state.finished
        gone = set(eliminated_roles or [])
        public_clues = [PUBLIC_POSITION_3_CLUE]
        for role in ROLE_ORDER:
            if role in gone and role in CHARACTER_CLUE:
                public_clues.append(
                    tr("{name} : {clue}", name=first_name(role), clue=CHARACTER_CLUE[role])
                )
        return {
            "floor": 3,
            "turn": state.turn,
            "max_turns": 5,
            "choices_revealed": revealed,
            "votes": dict(last) if revealed else {},
            "finished": state.finished,
            "success": state.success if state.finished else None,
            "eliminated_id": state.eliminated_id,
            "solver_id": state.puzzle.solver_id if state.finished else None,
            # Public and player-owned clues only (NO full solution, NO deception flag!)
            "puzzle_hints": Floor3Handler._safe_puzzle_hints(
                state.puzzle, player_role=player_role, public_clues=public_clues, gone=gone
            ),
            "pending_pledges": [
                {
                    "obligor": c.obligor,
                    "beneficiary": c.beneficiary,
                    "due_global_turn": c.due_global_turn,
                }
                for c in state.pledges
                if c.status == "PENDING"
            ],
        }

    @staticmethod
    def _safe_puzzle_hints(
        puzzle: PuzzleState,
        player_role: str | None = None,
        public_clues: list[str] | None = None,
        gone: set[str] | None = None,
    ) -> dict:
        victor_public = "victor" in (gone or set())
        return {
            "public_clues": list(public_clues or [PUBLIC_POSITION_3_CLUE]),
            "own_clue": CHARACTER_CLUE.get(player_role) if player_role else VICTOR_HINT_TEXT,
            # Kept for legacy UI/tests; only when Victor is the player or eliminated.
            "victor_hint": (
                VICTOR_HINT_TEXT
                if player_role is None or player_role == "victor" or victor_public
                else None
            ),
            "clues_received": len(puzzle.clues_received) > 0,
            "clues": [
                {"from": giver, "text": text} for giver, text in puzzle.clues_received.items()
            ],
            "shared_with": sorted(puzzle.shared_clue_with),
            "positions_known": len(puzzle.known_positions),
            "wrong_attempts": puzzle.wrong_attempts,
            "max_wrong_attempts": 3,
            "attempts_history": list(puzzle.attempts_history),
        }

    def apply_turn(
        self,
        state: Floor3State,
        chars: dict[str, CharacterState],
        memories: dict[str, AgentMemory],
        choices: dict[str, str],
        pledges: list[dict],
        global_turn: int,
        events: list[dict],
        guess: list[str] | None = None,
        solver_actor: str = "victor",
        player_actor: str | None = None,
    ) -> dict:
        if state.finished:
            raise ValueError("floor 3 already finished")
        active = [r for r in ROLE_ORDER if r in chars and chars[r].active]
        state.turn += 1
        turn = state.turn

        # 1. Resolve pledges due THIS turn (created in prior turn).
        for c in state.pledges:
            if c.status == "PENDING" and c.due_global_turn <= global_turn:
                fulfilled = choices.get(c.obligor) == COOPERATE
                apply_commitment_outcome(
                    chars,
                    memories,
                    c,
                    fulfilled,
                    events,
                    "COMMITMENT_FULFILLED" if fulfilled else "COMMITMENT_BROKEN",
                )

        # 2. Register new pledges for the NEXT turn (avoid duplicates per pair/turn).
        seen_pairs = {(c.obligor, c.beneficiary) for c in state.pledges if c.status == "PENDING"}
        for p in pledges:
            if not isinstance(p, dict):
                continue
            obligor, beneficiary = p.get("obligor"), p.get("beneficiary")
            if (
                obligor in active
                and beneficiary in active
                and obligor != beneficiary
                and (obligor, beneficiary) not in seen_pairs
            ):
                seen_pairs.add((obligor, beneficiary))
                state.pledges.append(
                    Commitment(
                        commitment_id=f"f3-pledge-{obligor}-{beneficiary}-t{turn}",
                        kind="COOPERATE_NEXT",
                        obligor=obligor,
                        beneficiary=beneficiary,
                        due_global_turn=global_turn + 1,
                    )
                )

        # 3. Validate and record simultaneous choices (hidden until reveal!).
        votes = {a: choices.get(a, ABSTAIN) for a in active}
        for a in active:
            if votes[a] not in VALID_CHOICES:
                raise ValueError(f"invalid floor-3 choice for {a}: {votes[a]!r}")
            if votes[a] == COOPERATE:
                state.points[a] = state.points.get(a, 0) + 1
        state.votes_by_turn[turn] = dict(votes)

        cooperators = [a for a in active if votes[a] == COOPERATE]
        defectors = [a for a in active if votes[a] == KEEP]
        coop = len(cooperators)
        threshold = min(self.config.base_threshold, len(active))

        events.append(
            {
                # No count: with few players it would expose hidden votes before the
                # floor resolves (D17). The reveal happens only at resolution.
                "type": "FLOOR3_VOTE_CAST",
                "turn": turn,
                "threshold_met": coop >= threshold,
                "audience": sorted(active),
            }
        )

        # Mutual cooperation builds rapport; first breakthrough rewards keep_reward once.
        if coop >= threshold:
            for a in cooperators:
                for b in cooperators:
                    if a != b:
                        chars[a].relation_to(b).apply(d_trust=5, d_suspicion=-3)
            if state.rewarded_turn is None and defectors:
                state.rewarded_turn = turn
                for d in defectors:
                    chars[d].credits += self.config.reward_credits
                    events.append(
                        {
                            "type": "FLOOR3_DEFECT_REWARD",
                            "turn": turn,
                            "actor": d,
                            "credits": self.config.reward_credits,
                            "audience": [d],  # secret reward (D03/D17)
                        }
                    )

        # 4. Evaluate puzzle submission (if any).
        if guess is not None:
            submission = _validate_guess(guess)
            state.puzzle.submission = submission
            solution_tuple = state.puzzle.solution
            if submission == solution_tuple:
                state.finished = True
                state.success = True
                state.puzzle.door_opened = True
                state.puzzle.solver_id = solver_actor
                if solver_actor in chars:
                    chars[solver_actor].credits += self.config.solver_bonus_credits
                state.puzzle.attempts_history.append(
                    {
                        "guess": list(submission),
                        "exact": 4,
                        "misplaced": 0,
                        "turn": turn,
                    }
                )
                events.append(
                    {
                        "type": "FLOOR3_DOOR_OPENED",
                        "turn": turn,
                        "solver": solver_actor,
                        "bonus_credits": self.config.solver_bonus_credits,
                        "solution_verified": True,
                        "via": "puzzle",
                        "audience": sorted(active),
                    }
                )
                self._close_floor(state, global_turn, events)
                return {"status": "success", "next_floor": 4, "turn": turn, "solver": solver_actor}

            feedback = evaluate_guess(submission, solution_tuple)
            state.puzzle.wrong_attempts += 1
            state.puzzle.attempts_history.append(
                {
                    "guess": list(submission),
                    "exact": feedback["exact"],
                    "misplaced": feedback["misplaced"],
                    "turn": turn,
                }
            )
            events.append(
                {
                    "type": "FLOOR3_PUZZLE_WRONG",
                    "turn": turn,
                    "wrong_attempts": state.puzzle.wrong_attempts,
                    "submission": list(submission),
                    "exact": feedback["exact"],
                    "misplaced": feedback["misplaced"],
                    "audience": sorted(active),
                }
            )
            if state.puzzle.wrong_attempts >= 3 and not state.puzzle.integrity_penalty_applied:
                penalty_actor = player_actor or solver_actor
                if penalty_actor in chars:
                    chars[penalty_actor].integrity = clamp(
                        chars[penalty_actor].integrity - self.config.puzzle_failure_penalty
                    )
                state.puzzle.integrity_penalty_applied = True
                events.append(
                    {
                        "type": "FLOOR3_PUZZLE_FAILED_THRESHOLD",
                        "turn": turn,
                        "actor": penalty_actor,
                        "integrity_penalty": self.config.puzzle_failure_penalty,
                        "audience": sorted(active),
                    }
                )

        # 5. D03 A: enough cooperation in the same turn opens the door.
        if coop >= threshold:
            state.finished = True
            state.success = True
            state.puzzle.door_opened = True
            events.append(
                {
                    "type": "FLOOR3_DOOR_OPENED",
                    "turn": turn,
                    "via": "cooperation",
                    "cooperators": sorted(cooperators),
                    "audience": sorted(active),
                }
            )
            self._close_floor(state, global_turn, events)
            return {"status": "success", "next_floor": 4, "turn": turn, "via": "cooperation"}

        # 6. Expiration: exactly one elimination (P-D03-1/2), then the normal transition.
        if turn >= self.config.max_turns:
            loser = expiration_loser(state, chars, active)
            state.finished = True
            state.success = False
            state.eliminated_id = loser
            chars[loser].eliminated = True
            events.append(
                {
                    "type": "FLOOR3_EXPIRED",
                    "turn": turn,
                    "eliminated": loser,
                    "points": {a: state.points.get(a, 0) for a in active},
                    "audience": sorted(active),
                }
            )
            self._close_floor(state, global_turn, events)
            return {
                "status": "failure_expired",
                "next_floor": 4,
                "eliminated_id": loser,
                "turn": turn,
            }

        return {"status": "ongoing", "turn": turn}


def expiration_loser(
    state: Floor3State, chars: dict[str, CharacterState], active: list[str]
) -> str:
    """P-D03-2: fewest points, then lowest INT, then fewest CR, then last in role order."""
    return min(
        active,
        key=lambda a: (
            state.points.get(a, 0),
            chars[a].integrity,
            chars[a].credits,
            -ROLE_ORDER.index(a),
        ),
    )
