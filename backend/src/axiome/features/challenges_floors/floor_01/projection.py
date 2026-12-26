"""Ce que le joueur a le droit de voir.

Règle de sécurité : on construit la vue champ par champ. On n'envoie jamais l'état
complet « moins les secrets », car un nouveau champ secret serait alors divulgué par
oubli. Restent sur le serveur : la confiance chiffrée, la nature des fragments des
autres, la vérité d'un code chuchoté et les intentions des agents.
"""

from typing import Any

from ..common.bonds import impression
from ..common.characters import NAMES
from . import narrative
from .engine import FloorOneGame
from .state import CHARACTERS, FloorState, Phase


def player_view(game: FloorOneGame) -> dict[str, Any]:
    """Construit la vue complète envoyée au navigateur après chaque tour."""
    state = game.state
    me = state.player
    code = state.received.get(me)
    in_wrist = state.phase is Phase.WRIST
    return {
        "version": state.version,
        "phase": state.phase.value,
        "turn": state.turn,
        "max_turns": state.config.wrist_turns if in_wrist else state.config.door_turns,
        "rule": narrative.rule(state),
        "stakes": narrative.stakes(state),
        "player": me,
        "characters": [_character_view(state, who) for who in CHARACTERS],
        "bracelet": {
            "target": state.next_of[me],
            "digits": state.true_codes[state.next_of[me]],
        },
        "received_code": (
            {"digits": code.digits, "giver": code.giver, "public": code.is_public} if code else None
        ),
        "fragment": _fragment_view(state),
        "personal_object": (narrative.PERSONAL_OBJECTS[me] if me in state.open_lockers else None),
        "lever_known": me in state.lever_known,
        "inserted": state.inserted,
        "door_ready": state.door_usable,
        "door_open": state.door_open,
        "holder": state.holder,
        "threshold_held": bool(state.returners),
        "letter_lit": state.phase in (Phase.REVEAL, Phase.FINISHED),
        "options": [vars(option) for option in game.options()],
        "summary": _summary(state) if game.finished else None,
    }


def _character_view(state: FloorState, who: str) -> dict[str, Any]:
    """Informations publiques d'un personnage : tout est visible dans la pièce."""
    me = state.player
    return {
        "id": who,
        "name": NAMES[who],
        "points": state.points[who],  # affichés par le bracelet de chacun
        "locker_open": who in state.open_lockers,
        "inside": who not in state.outside,
        "promised": state.promises.get(who),
        "eliminated": who == state.eliminated,
        "impression": None if who == me else impression(state.trust_between(me, who)),
    }


def _fragment_view(state: FloorState) -> str | None:
    """Fragment du joueur : inconnu tant qu'il ne l'a pas examiné ou présenté."""
    me = state.player
    fragment = state.fragments[me]
    if me not in state.open_lockers or fragment is None:
        return None
    return fragment.value if me in state.known_fragments else "unknown"


def _summary(state: FloorState) -> dict[str, Any]:
    """Écran de bilan : ce qui s'est passé, pourquoi les points ont bougé, et le souvenir."""
    me = state.player
    return {
        "title": narrative.summary_title(state),
        "facts": narrative.summary_facts(state),
        "success": bool(state.success),
        "game_over": state.eliminated == me,
        "eliminated": state.eliminated,
        "points": {
            who: state.points_account(who, state.config.starting_points, narrative.POINT_REASONS)
            for who in CHARACTERS
        },
        "impressions": {
            who: impression(state.trust_between(me, who)) for who in CHARACTERS if who != me
        },
        "promises_kept": list(state.promises_kept),
        "promises_broken": list(state.promises_broken),
        "memory": narrative.MEMORIES[me],
        "decisions": list(state.decisions),
    }
