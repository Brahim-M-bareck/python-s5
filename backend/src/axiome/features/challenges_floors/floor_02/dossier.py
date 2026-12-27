"""Règles du défi 1 — « Le dossier ».

Chaque survivant trouve un dossier scellé sur un autre. Le lire apporte un indice pour le
bureau, mais un dossier rendu ouvert ne vaut plus rien pour son propriétaire.

Le sort des dossiers (`state.fates`) sera relu à l'étage 7 : un dossier gardé y sera une
arme, un dossier détruit une preuve perdue.
"""

from . import dialogue
from .actions import KEEP_FILE, READ_FILE, RETURN_FILE, SHRED_FILE, WAIT
from .state import Event, Fate, FloorTwoState

FATE_OF = {RETURN_FILE: Fate.RETURNED, SHRED_FILE: Fate.SHREDDED, KEEP_FILE: Fate.KEPT}


def legal_actions(state: FloorTwoState, who: str) -> list[str]:
    """Actions permises : une seule décision définitive par dossier."""
    if who in state.fates:
        return [WAIT]
    reading = [] if who in state.opened else [READ_FILE]
    return [*reading, *FATE_OF]


def resolve_turn(state: FloorTwoState, choices: dict[str, str]) -> list[Event]:
    """Joue un tour. Au dernier, un dossier sans décision est considéré comme gardé."""
    events: list[Event] = []
    for who in state.survivors:
        action = choices[who]
        if action == READ_FILE:
            events += _read(state, who)
        elif action in FATE_OF:
            events += _decide(state, who, action)
    if state.turn == state.config.file_turns:
        for who in state.survivors:
            if who not in state.fates:
                events += _decide(state, who, KEEP_FILE)
    return events


def everyone_decided(state: FloorTwoState) -> bool:
    """Le défi s'arrête dès que chacun a choisi : aucun tour vide."""
    return len(state.fates) == len(state.survivors)


def _read(state: FloorTwoState, who: str) -> list[Event]:
    """Brise le sceau et apprend, en privé, si un document précis est vrai ou faux."""
    state.opened.add(who)
    document = state.file_document[who]
    state.verified[who].add(document.id)
    private = {}
    if who == state.player:
        private = {"document": document.id, "title": document.title, "is_true": document.is_true}
    return [Event("file_read", who, state.subject_of[who], data=private)]


def _decide(state: FloorTwoState, who: str, action: str) -> list[Event]:
    """Applique la décision et ses conséquences sur la confiance.

    Rendre un dossier déjà ouvert ne rassure personne ; le détruire, si.
    """
    owner = state.subject_of[who]
    sealed = who not in state.opened
    state.fates[who] = FATE_OF[action]

    if action == KEEP_FILE:
        state.change_trust(who, owner, -state.config.file_trust_loss)
        return [Event("file_kept", who, owner), *dialogue.speak(state, "keep_file", who)]

    if action == SHRED_FILE or sealed:
        state.change_trust(who, owner, state.config.file_trust_gain)
        state.word_given.add((owner, who))
    if action == SHRED_FILE:
        return [Event("file_shredded", who, owner), *dialogue.speak(state, "shred_file", who)]
    event = Event("file_returned", who, owner, data={"sealed": sealed})
    return [event, *dialogue.file_returned(state, who, owner, sealed)]
