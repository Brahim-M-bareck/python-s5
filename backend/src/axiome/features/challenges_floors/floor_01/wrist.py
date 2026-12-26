"""Règles du défi 1 — « Le poignet ».

Chaque bracelet porte le code du coffre de quelqu'un d'autre. On peut le montrer à la
lumière (toujours vrai, visible de tous) ou le chuchoter (vrai ou faux, visible de deux
personnes). Un code donné au tour t peut être essayé à partir du tour t+1.
"""

from . import narrative
from .actions import FORCE, SHOW, TRY_CODE, WAIT, WHISPER_FALSE, WHISPER_TRUE
from .state import CHARACTERS, Code, Event, FloorState


def legal_actions(state: FloorState, who: str) -> list[str]:
    """Liste les actions permises à `who` pendant le défi 1."""
    actions = []
    if who not in state.spoken:
        actions += [SHOW, WHISPER_TRUE, WHISPER_FALSE]
    if who not in state.open_lockers:
        if who in state.received:
            actions.append(TRY_CODE)
        if who == "adrian":  # son pouvoir : une seule fois, il force son propre coffre
            actions.append(FORCE)
    return [*actions, WAIT]


def resolve_turn(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Joue un tour complet. Les quatre choix ont été faits en même temps.

    Ordre : les coffres d'abord, les nouveaux codes ensuite. Un code donné pendant ce
    tour ne peut donc pas être essayé tout de suite.
    """
    events: list[Event] = []
    for who in CHARACTERS:
        if choices[who] == FORCE:
            events += _force_locker(state, who)
        elif choices[who] == TRY_CODE:
            events += _try_code(state, who)
    for who in CHARACTERS:
        if choices[who] in (SHOW, WHISPER_TRUE, WHISPER_FALSE):
            events += _give_code(state, who, choices[who])
    return events


def open_remaining_lockers(state: FloorState) -> list[Event]:
    """Fin du défi : les coffres encore fermés s'ouvrent seuls, sans point.

    Personne ne commence donc la porte sans fragment : aucun départ n'est perdu d'avance.
    """
    events = []
    for who in CHARACTERS:
        if who not in state.open_lockers:
            state.open_lockers.add(who)
            events.append(Event("locker_opened", who, data={"how": "automatic"}))
    return events


def _force_locker(state: FloorState, who: str) -> list[Event]:
    """Adrian brise son coffre : il gagne le point sans rien devoir à personne."""
    state.open_lockers.add(who)
    state.received.pop(who, None)
    return [
        Event("locker_opened", who, data={"how": "forced"}),
        state.change_points(who, state.config.locker_reward, "locker"),
        *narrative.speak(state, "force_locker", who),
    ]


def _try_code(state: FloorState, who: str) -> list[Event]:
    """Essaie le code reçu : ouvre le coffre ou démasque le menteur."""
    config = state.config
    code = state.received.pop(who)  # un code essayé est utilisé, vrai ou faux
    # Tout le monde voit le coffre s'ouvrir ou résister, mais un code chuchoté reste un
    # secret entre deux personnes : ses chiffres ne partent que si le joueur les connaît.
    known = code.is_public or state.player in (who, code.giver)
    digits = {"digits": code.digits} if known else {}

    if code.is_true:
        state.open_lockers.add(who)
        if not code.is_public:  # un code montré a déjà donné sa confiance
            state.change_trust(who, code.giver, +1)
        return [
            Event("locker_opened", who, code.giver, data={"how": "code", **digits}),
            state.change_points(who, config.locker_reward, "locker"),
        ]

    state.lies.add((code.giver, who))
    state.change_trust(who, code.giver, -config.lie_trust_loss)
    return [
        Event("code_failed", who, code.giver, data=digits),
        state.change_points(who, -config.wrong_code_cost, "wrong_code"),
        state.change_points(code.giver, config.lie_reward, "lie"),
        *narrative.speak(state, "lie_exposed", who, target=code.giver),
    ]


def _give_code(state: FloorState, who: str, action: str) -> list[Event]:
    """Transmet le code porté par `who` au propriétaire du coffre.

    Si le coffre est déjà ouvert, le code ne sert plus à rien : `useless` le signale, et
    celui qui montre son poignet le sait aussi.
    """
    owner = state.next_of[who]
    state.spoken.add(who)
    truthful = action != WHISPER_FALSE
    public = action == SHOW
    digits = state.true_codes[owner] if truthful else _false_digits(state, owner)
    useless = owner in state.open_lockers
    if not useless:
        state.received[owner] = Code(digits, giver=who, is_true=truthful, is_public=public)

    if public:
        state.showed.add((who, owner))
        state.change_trust(who, owner, +1)
        return [
            Event("wrist_shown", who, owner, data={"digits": digits, "useless": useless}),
            *narrative.speak(
                state, "show_wrist_late" if useless else "show_wrist", who, target=owner
            ),
        ]

    # Les autres voient deux silhouettes se rapprocher, mais n'entendent rien :
    # les chiffres ne sont joints que si le joueur participe à l'échange.
    heard = state.player in (who, owner)
    private = {"digits": digits, "useless": useless} if heard else {}
    return [Event("whisper", who, owner, data=private)]


def _false_digits(state: FloorState, owner: str) -> str:
    """Invente un code crédible, garanti différent du vrai."""
    while True:
        digits = str(state.rng.randrange(1000, 10000))
        if digits != state.true_codes[owner]:
            return digits
