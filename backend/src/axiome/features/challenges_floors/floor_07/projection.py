"""Projection explicite : preuves publiques et seules preuves privées connues du joueur.

Jamais de compte global de preuves, de connaisseurs, de bulletins, de décompte, de drapeaux,
de graine ou de relations chiffrées. Le bilan révèle seulement le verdict et ses conséquences.
"""

from typing import Any

from ..common.characters import CHARACTERS, NAMES
from ..common.social.models import impression
from . import narrative
from .engine import FloorSevenGame


def player_view(game: FloorSevenGame) -> dict[str, Any]:
    state = game.state
    me = state.player
    public = state.public_evidence_ids
    return {
        "floor": 7,
        "version": state.version,
        "phase": state.phase.value,
        "turn": state.turn,
        "max_turns": state.config.max_turns,
        "solo": state.solo,
        "period": "ballot" if state.ballot else "deliberation",
        "rule": narrative.rule(state),
        "stakes": narrative.stakes(state),
        "player": me,
        "characters": [
            {
                "id": who,
                "name": NAMES[who],
                "integrity": state.members[who].integrity,
                "points": state.members[who].credits,
                "eliminated": state.members[who].eliminated,
                "impression": None if who == me else impression(state.members[me].relation_to(who)),
            }
            for who in CHARACTERS
        ],
        "known_evidence": [
            {"id": e.id, "description": narrative.evidence_text(e)}
            for e in state.evidence.values()
            if me in e.knowers and e.id not in public
        ],
        "public_evidence": [
            {"id": e.id, "description": narrative.evidence_text(e), "target_id": e.target}
            for e in state.evidence.values()
            if e.id in public
        ],
        "credits": state.members[me].credits,
        "options": [vars(option) for option in game.options()],
        "summary": {
            "title": narrative.verdict(state),
            "facts": [narrative.exit_text()],
            "convicted": state.convicted,
            "success": True,
            "game_over": game.player_eliminated,
            "integrity": {
                who: {"before": state.integrity_before[who], "after": state.members[who].integrity}
                for who in CHARACTERS
            },
            "eliminated": list(state.eliminated_here),
        }
        if game.finished
        else None,
    }
