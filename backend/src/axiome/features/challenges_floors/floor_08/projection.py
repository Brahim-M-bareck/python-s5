"""Liste blanche F08. Seuls les dossiers lus et encore autorisés, ou publiés, sortent.

Les titres privés sont eux aussi des contenus : absents avant lecture. Aucune permission ni
lecture d'autrui, aucun drapeau, vote F07, nombre relationnel ou objectif privé dans la vue.
"""

from typing import Any

from ..common.characters import CHARACTERS, NAMES
from ..common.social.models import impression
from ..common.text import tr
from . import narrative, rules
from .content import DOSSIERS
from .engine import FloorEightGame


def player_view(game: FloorEightGame) -> dict[str, Any]:
    state = game.state
    me = state.player
    return {
        "floor": 8,
        "version": state.version,
        "phase": state.phase.value,
        "turn": state.turn,
        "max_turns": state.config.max_turns,
        "solo": len(state.survivors) == 1,
        "rule": narrative.rule(state),
        "stakes": narrative.stakes(state),
        "player": me,
        "characters": [
            {"id": who, "name": NAMES[who], "integrity": member.integrity,
             "points": member.credits, "eliminated": member.eliminated,
             "impression": None if who == me else impression(state.members[me].relation_to(who))}
            for who, member in state.members.items()
        ],
        "stations": [
            {"id": d.station_id, "owner": d.owner,
             "activated": d.station_id in state.activated_station_ids,
             "fragment": narrative.fragment(d) if d.station_id in state.activated_station_ids
             else None}
            for d in DOSSIERS
        ],
        "required_activations": state.config.required_activations,
        "files": [
            {"owner": d.owner, "title": tr(d.title),
             "paragraphs": [tr(p) for p in d.paragraphs], "public": d.owner in state.publications}
            for d in DOSSIERS
            if d.owner in state.publications or (
                d.owner in state.read_log.get(me, set()) and rules.can_read(state, me, d.owner)
            )
        ],
        "grants": [
            {"owner": owner, "grantee": target}
            for owner in CHARACTERS for target in CHARACTERS
            if target in state.access_grants.get(owner, set()) and me in (owner, target)
        ],
        "credits": state.members[me].credits,
        "options": [vars(option) for option in game.options()],
        "summary": {
            "title": narrative.exit_text(state),
            "success": state.success,
            "game_over": game.player_eliminated,
            "integrity": {
                who: {"before": state.integrity_before[who], "after": state.members[who].integrity}
                for who in CHARACTERS
            },
            "eliminated": list(state.eliminated_here),
        } if game.finished else None,
    }
