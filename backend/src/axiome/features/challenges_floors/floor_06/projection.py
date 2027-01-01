"""Ce que le joueur a le droit de voir à l'étage 6.

On construit la vue champ par champ (jamais l'état complet « moins les secrets »). Sont publics
dans la pièce : le stock du distributeur, le fonds et qui y a versé, les protections posées et
qui les a posées, les crédits. Restent sur le serveur : les jetons des autres, les relations
chiffrées (seule l'impression qualitative sort, D11), les choix des agents avant résolution et
le RESCUE d'Emma (objectif privé, D01).
"""

from typing import Any

from ..common.characters import NAMES
from ..common.social.models import impression
from . import narrative
from .engine import FloorSixGame
from .state import CHARACTERS, FloorSixState, Phase


def player_view(game: FloorSixGame) -> dict[str, Any]:
    state = game.state
    me = state.player
    cfg = state.config
    return {
        "floor": 6,
        "version": state.version,
        "phase": state.phase.value,
        "turn": state.turn,
        "max_turns": cfg.max_turns,
        "solo": state.solo,
        "rule": narrative.rule(state),
        "stakes": narrative.stakes(state),
        "player": me,
        "characters": [_character(state, who) for who in CHARACTERS],
        "stock": state.stock,
        "fund": {
            "amount": state.fund,
            "price": cfg.extra_unit_price,
            "funded": state.extra_funded,
            "max": cfg.max_extra_units,
            "left": state.extra_left,
            "contributions": [
                {"id": who, "amount": amount} for who, amount in state.contributions.items()
            ],
        },
        "protections": [
            {"id": who, "by": p.by, "source": p.source, "turn": p.turn}
            for who, p in state.protections.items()
        ],
        "claimed": me in state.claimed,
        "tokens": state.tokens(me),
        "credits": state.members[me].credits,
        "options": [vars(option) for option in game.options()],
        "summary": _summary(state) if state.phase is Phase.FINISHED else None,
    }


def _character(state: FloorSixState, who: str) -> dict[str, Any]:
    me = state.player
    member = state.members[who]
    return {
        "id": who,
        "name": NAMES[who],
        "integrity": member.integrity,
        "points": member.credits,  # crédits (CR), publics comme aux étages 4-5
        "eliminated": member.eliminated,
        "protected": who in state.protections,
        "impression": None if who == me else impression(state.members[me].relation_to(who)),
    }


def _summary(state: FloorSixState) -> dict[str, Any]:
    me = state.player
    return {
        "title": narrative.summary_title(state),
        "facts": narrative.summary_facts(state),
        "success": bool(state.success),
        "game_over": state.members[me].eliminated,
        "integrity": {
            who: {"before": state.integrity_before[who], "after": state.members[who].integrity}
            for who in CHARACTERS
        },
        "eliminated": list(state.eliminated_here),
    }
