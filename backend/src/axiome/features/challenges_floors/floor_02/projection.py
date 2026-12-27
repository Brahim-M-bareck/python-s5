"""Ce que le joueur a le droit de voir à l'étage 2.

Même principe qu'à l'étage 1 : la vue est construite champ par champ. Le serveur garde
l'authenticité des documents, le contenu de ceux que le joueur n'a pas lus, la confiance
chiffrée, le détail des votes et la nature du document tombé dans l'ombre.
"""

from typing import Any

from ..common.bonds import impression
from ..common.characters import NAMES
from . import narrative
from .documents import Document
from .engine import FloorTwoGame
from .state import FloorTwoState, Phase


def player_view(game: FloorTwoGame) -> dict[str, Any]:
    """Construit la vue envoyée au navigateur après chaque tour."""
    state = game.state
    me = state.player
    in_file = state.phase is Phase.FILE
    return {
        "floor": 2,
        "version": state.version,
        "phase": state.phase.value,
        "turn": state.turn,
        "max_turns": state.config.file_turns if in_file else state.last_turn,
        "rule": _rule(state),
        "player": me,
        "characters": [_character_view(state, who) for who in state.survivors],
        "file": {
            "subject": state.subject_of[me],
            "opened": me in state.opened,
            "fate": state.fates.get(me),
            "clue": _clue(state),
        },
        "documents": [_document_view(state, document) for document in state.documents],
        "archived_count": len(state.archived),
        "places": state.config.places,
        "options": [vars(option) for option in game.options()],
        "summary": _summary(state) if game.finished else None,
    }


def _rule(state: FloorTwoState) -> str:
    """Règle utile maintenant."""
    if state.phase is Phase.FILE:
        return narrative.file_rule()
    if state.phase is Phase.DESK:
        return narrative.desk_rule(state)
    if state.phase is Phase.VOTE:
        return narrative.vote_rule(state.config)
    return narrative.FINISHED_RULE


def _character_view(state: FloorTwoState, who: str) -> dict[str, Any]:
    """Informations publiques d'un survivant."""
    me = state.player
    return {
        "id": who,
        "name": NAMES[who],
        "points": state.points[who],
        "eliminated": who == state.eliminated,
        "gave_word": (who, me) in state.word_given,  # il a promis de m'épargner
        "has_my_word": (me, who) in state.word_given,
        "impression": None if who == me else impression(state.trust_between(me, who)),
    }


def _clue(state: FloorTwoState) -> dict[str, Any] | None:
    """Indice lu dans le dossier, seulement si le joueur a brisé le sceau."""
    me = state.player
    if me not in state.opened:
        return None
    document = state.file_document[me]
    return {"document": document.id, "title": document.title, "is_true": document.is_true}


def _document_view(state: FloorTwoState, document: Document) -> dict[str, Any]:
    """Carte d'un document. Son contenu n'y figure que si le joueur l'a lu ou s'il est archivé."""
    proposal = state.proposals.get(document.id)
    is_archived = document in state.archived
    readable = is_archived or document.id in state.known[state.player]
    status = "archived" if is_archived else "proposed" if proposal else "desk"
    return {
        "id": document.id,
        "title": document.title,
        "status": status,
        "depositor": proposal.depositor if proposal else None,
        "content": ({"text": document.text, "touches": document.owner} if readable else None),
        "claims": state.claims.get(document.id, {}),
    }


def _forgery(state: FloorTwoState) -> dict[str, Any] | None:
    """Le faux archivé et ses deux responsables. À deux, personne ne signe."""
    if state.forgery is None:
        return None
    depositor, *signers = state.forger_pair
    return {
        "title": state.forgery.title,
        "depositor": depositor,
        "signer": signers[0] if signers else None,
    }


def _summary(state: FloorTwoState) -> dict[str, Any]:
    """Bilan : issue, cause d'un échec, votes, compte des points, aveux et décisions."""
    me = state.player
    others = [c for c in state.survivors if c not in (me, state.eliminated)]
    return {
        "success": bool(state.success),
        "game_over": state.eliminated == me,
        "eliminated": state.eliminated,
        "points": {
            who: state.points_account(who, state.points_before[who], narrative.POINT_REASONS)
            for who in state.survivors
        },
        "impressions": {who: impression(state.trust_between(me, who)) for who in others},
        "confessed": [who for who in state.survivors if who in state.confessed],
        "word_broken": [who for who in state.survivors if who in state.word_broken],
        "forgery": _forgery(state),
        "votes": dict(state.votes_received) or None,  # les totaux, jamais qui a voté pour qui
        "timed_out": state.timed_out,
        "memory": narrative.memory(me),
        "decisions": list(state.decisions),
    }
