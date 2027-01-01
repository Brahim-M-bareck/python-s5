"""Ce que le joueur a le droit de voir à l'étage 5.

On construit la vue champ par champ (jamais l'état complet « moins les secrets »). Restent sur
le serveur : les codes que le joueur n'a ni lus ni reçus, la vérité des codes reçus avant leur
essai, les transmissions qu'il n'a pas entendues, les mensonges des autres, les relations
chiffrées (seule l'impression qualitative sort, D11) et le jalon privé d'Emma (D01).
"""

from typing import Any

from ..common.characters import NAMES
from ..common.social.models import impression
from . import narrative
from .engine import FloorFiveGame
from .state import CHARACTERS, CONSOLE_OF_ZONE, FloorFiveState, Phase


def player_view(game: FloorFiveGame) -> dict[str, Any]:
    state = game.state
    me = state.player
    return {
        "floor": 5,
        "version": state.version,
        "phase": state.phase.value,
        "turn": state.turn,
        "max_turns": state.config.max_turns,
        "window": state.window,
        "solo": state.solo,
        "rule": narrative.rule(state),
        "stakes": narrative.stakes(state),
        "player": me,
        "zone": state.zone_of.get(me),
        "characters": [_character(state, who) for who in CHARACTERS],
        # Le tableau de la sortie commune : ses deux lampes sont visibles de tous.
        "consoles": [
            {"id": console, "zone": zone, "lit_turn": state.lit[console]}
            for zone, console in CONSOLE_OF_ZONE.items()
        ],
        "clues": [
            {"console": console, "code": state.config.code_of(console)}
            for console in CONSOLE_OF_ZONE.values()
            if console in state.known[me]
        ],
        "received": [
            {
                "code": r.code,
                "console": r.console,
                "sender": r.sender,
                "turn": r.turn,
                "status": r.status,
            }
            for r in state.inbox[me]
        ],
        "sent": [
            {"turn": r.turn, "code": r.code, "truthful": r.truthful}
            for r in state.radios
            if r.sender == me
        ],
        "options": [vars(option) for option in game.options()],
        "summary": _summary(state) if state.phase is Phase.FINISHED else None,
    }


def _character(state: FloorFiveState, who: str) -> dict[str, Any]:
    me = state.player
    member = state.members[who]
    return {
        "id": who,
        "name": NAMES[who],
        "zone": None if member.eliminated else state.zone_of.get(who),
        "integrity": member.integrity,
        "points": member.credits,  # crédits (CR), comme aux étages 1-2
        "eliminated": member.eliminated,
        "impression": None if who == me else impression(state.members[me].relation_to(who)),
    }


def _summary(state: FloorFiveState) -> dict[str, Any]:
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
