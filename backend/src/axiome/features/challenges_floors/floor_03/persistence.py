"""Floor 3 state <-> JSON snapshot (payload_version 2)."""

from __future__ import annotations

from ..common.social.models import Commitment, commitment_from_dict, commitment_to_dict
from .rules import Floor3State, PuzzleState


def dump(state: Floor3State) -> dict:
    puzzle = state.puzzle
    return {
        "turn": state.turn,
        "points": dict(state.points),
        "votes_by_turn": {str(k): dict(v) for k, v in state.votes_by_turn.items()},
        "pledges": [commitment_to_dict(c) for c in state.pledges],
        "finished": state.finished,
        "success": state.success,
        "eliminated_id": state.eliminated_id,
        "rewarded_turn": state.rewarded_turn,
        "puzzle": {
            "solution": list(puzzle.solution),
            "submission": list(puzzle.submission) if puzzle.submission is not None else None,
            "wrong_attempts": puzzle.wrong_attempts,
            "door_opened": puzzle.door_opened,
            "solver_id": puzzle.solver_id,
            "clues_received": dict(puzzle.clues_received),
            "deceptive_givers": sorted(puzzle.deceptive_givers),
            "known_positions": sorted(puzzle.known_positions),
            "shared_clue_with": sorted(puzzle.shared_clue_with),
            "clue_conversation_topics": sorted(puzzle.clue_conversation_topics),
            "attempts_history": list(puzzle.attempts_history),
            "integrity_penalty_applied": puzzle.integrity_penalty_applied,
        },
    }


def load(data: dict) -> Floor3State:
    pz = data["puzzle"]
    pledges: list[Commitment] = [commitment_from_dict(c) for c in data["pledges"]]
    return Floor3State(
        turn=data["turn"],
        points=dict(data["points"]),
        votes_by_turn={int(k): dict(v) for k, v in data["votes_by_turn"].items()},
        pledges=pledges,
        finished=data["finished"],
        success=data["success"],
        eliminated_id=data["eliminated_id"],
        rewarded_turn=data["rewarded_turn"],
        puzzle=PuzzleState(
            solution=tuple(pz["solution"]),
            submission=tuple(pz["submission"]) if pz.get("submission") is not None else None,
            wrong_attempts=int(pz.get("wrong_attempts", 0)),
            door_opened=bool(pz.get("door_opened", False)),
            solver_id=pz.get("solver_id"),
            clues_received=dict(pz.get("clues_received", {})),
            deceptive_givers=set(pz.get("deceptive_givers", [])),
            known_positions={int(x) for x in pz.get("known_positions", [])},
            shared_clue_with=set(pz.get("shared_clue_with", [])),
            clue_conversation_topics=set(pz.get("clue_conversation_topics", [])),
            attempts_history=list(pz.get("attempts_history", [])),
            integrity_penalty_applied=bool(pz.get("integrity_penalty_applied", False)),
        ),
    )
