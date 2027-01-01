"""Tous les textes de l'étage 5, en français. Les autres langues : `translations/floor_05.py`.

Les règles demandent une phrase par une fonction ou une constante ; elles ne contiennent aucun
texte. Les nombres viennent de `config.py`.

    1. règles affichées      3. événements
    2. textes des actions    4. scène d'ouverture et bilan
"""

from ..common.characters import first_name
from ..common.text import tr
from . import actions
from .state import Event, FloorFiveState

LETTER = {"console_a": "A", "console_b": "B"}

# ---------------------------------------------------------------- 1. règles affichées

RULE = (
    "Chaque zone affiche le code de la console de l'autre zone. Seule la radio traverse le mur. "
    "Les deux consoles doivent s'allumer à {window} tour d'écart au plus."
)
RULE_SOLO = (
    "Vous êtes [you:seul|seule] : le passage entre les zones est ouvert. "
    "Lisez les deux indices et allumez les deux consoles à {window} tours d'écart au plus."
)
STAKES = "Si la sortie reste fermée après {turns} tours : −{loss} d'intégrité pour chacun."


def rule(state: FloorFiveState) -> str:
    return tr(RULE_SOLO if state.solo else RULE, window=state.window, you=first_name(state.player))


def stakes(state: FloorFiveState) -> str:
    cfg = state.config
    return tr(STAKES, turns=cfg.max_turns, loss=cfg.timeout_integrity_loss)


# ---------------------------------------------------------------- 2. textes des actions

OPTION_TEXT = {
    actions.WAIT: ("Attendre", "Ne rien faire ce tour-ci."),
    actions.INSPECT: ("Lire l'indice", "Le code de la console de l'autre zone est gravé ici."),
    actions.RADIO_TRUE: (
        "Transmettre le vrai code",
        "Par radio, à ceux de l'autre zone. Ils l'essaieront au tour suivant.",
    ),
    actions.RADIO_FALSE: (
        "Transmettre un faux code",
        "Ils ne peuvent pas le vérifier avant de l'essayer.",
    ),
}
ACTIVATE_LABEL = "Activer la console {letter} avec « {code} »"
FROM_CLUE = "Code lu sur l'indice."
FROM_SENDER = "Reçu par radio : {name}."
FROM_SENDERS = "Reçu par radio : {name} et {other}."
INSPECT_ZONE_LABEL = "Lire l'indice de la zone {zone}"
INSPECT_ZONE_HINT = "Le passage est ouvert : vous pouvez aller d'une zone à l'autre."


def option_text(state: FloorFiveState, action: str) -> tuple[str, str]:
    """Texte et aide d'une action du joueur."""
    if action in OPTION_TEXT:
        return OPTION_TEXT[action]
    if action.startswith(actions.INSPECT_ZONE + ":"):
        hint = tr(INSPECT_ZONE_HINT, you=first_name(state.player))
        return tr(INSPECT_ZONE_LABEL, zone=action.split(":", 1)[1]), hint
    parsed = actions.parse_activation(action)
    if parsed is None:
        raise ValueError(action)
    console, code = parsed
    label = tr(ACTIVATE_LABEL, letter=LETTER[console], code=code)
    me = state.player
    if console in state.known[me] and code == state.config.code_of(console):
        return label, FROM_CLUE
    senders: list[str] = []
    for received in state.inbox[me]:
        if received.console == console and received.code == code and received.sender not in senders:
            senders.append(received.sender)
    if len(senders) >= 2:
        return label, tr(FROM_SENDERS, name=first_name(senders[0]), other=first_name(senders[1]))
    return label, tr(FROM_SENDER, name=first_name(senders[0]))


# ---------------------------------------------------------------- 3. événements

CLUE = "L'indice de votre zone : « {code} », le code de la console {letter}."
RADIO = "« Le code de votre console est {code}. »"
CONSOLE_LIT = "La console {letter} s'allume (tour {turn})."
REFUSED = "La console refuse « {code} »."
LIE_FOUND = "Le code donné par {name} était faux."
DOORS_OPEN = "Les deux consoles brillent ensemble. La sortie commune s'ouvre."
TIMEOUT = "Le temps est écoulé : les consoles s'éteignent. Il faut forcer la sortie de secours."
ELIMINATED = "{name} ne se relève pas."


def clue(console: str, code: str) -> str:
    return tr(CLUE, code=code, letter=LETTER[console])


def radio(code: str) -> str:
    return tr(RADIO, code=code)


def console_lit(console: str, turn: int) -> str:
    return tr(CONSOLE_LIT, letter=LETTER[console], turn=turn)


def refused(code: str) -> str:
    return tr(REFUSED, code=code)


def lie_found(liar: str) -> str:
    return tr(LIE_FOUND, name=first_name(liar))


def eliminated(who: str) -> str:
    return tr(ELIMINATED, name=first_name(who))


# ---------------------------------------------------------------- 4. ouverture et bilan

OPENING = "Un mur descend entre vous. « Vous possédez la réponse de l'autre. »"
OPENING_ZONE = "Vous êtes dans la zone {zone}."
OPENING_ZONE_WITH = "Vous êtes dans la zone {zone}, avec {names}."
OPENING_SOLO = (
    "Personne d'autre ne reste. Le passage entre les zones s'ouvre pour vous [you:seul|seule]."
)
WITH_TWO = "{a} et {b}"


def opening(state: FloorFiveState) -> list[Event]:
    me = state.player
    events = [Event("intro", text=OPENING)]
    if state.solo:
        return [*events, Event("intro", me, text=tr(OPENING_SOLO, you=first_name(me)))]
    zone = state.zone_of[me]
    mates = [first_name(o) for o in state.zone_mates(me)]
    if not mates:
        text = tr(OPENING_ZONE, zone=zone, you=first_name(me))
    else:
        names = mates[0] if len(mates) == 1 else tr(WITH_TWO, a=mates[0], b=mates[1])
        text = tr(OPENING_ZONE_WITH, zone=zone, names=names, you=first_name(me))
    return [*events, Event("intro", me, text=text)]


SUCCESS_TITLE = "Réussite : les deux consoles ont répondu ensemble."
FAILURE_TITLE = "Échec : la sortie de secours, et −{loss} d'intégrité pour chacun."
FACT_TURN = "La sortie s'est ouverte au tour {turn}."
FACT_LIE = "{name} vous a transmis un faux code."
FACT_YOUR_LIE = "Vous avez transmis un faux code à {name}."
FACT_ELIMINATED = "{name} n'a pas survécu à la sortie de secours."


def summary_title(state: FloorFiveState) -> str:
    if state.success:
        return SUCCESS_TITLE
    return tr(FAILURE_TITLE, loss=state.config.timeout_integrity_loss)


def summary_facts(state: FloorFiveState) -> list[str]:
    """Ce que le joueur a vu ou fait ; jamais un mensonge dont il n'a pas été témoin."""
    me = state.player
    facts: list[str] = []
    if state.success:
        facts.append(tr(FACT_TURN, turn=state.turn))
    for liar, victim in state.lies:
        if victim == me:
            facts.append(tr(FACT_LIE, name=first_name(liar)))
    for radio_sent in state.radios:
        if radio_sent.sender == me and not radio_sent.truthful:
            for listener in radio_sent.listeners:
                fact = tr(FACT_YOUR_LIE, name=first_name(listener), you=first_name(me))
                if fact not in facts:
                    facts.append(fact)
    for who in state.eliminated_here:
        facts.append(tr(FACT_ELIMINATED, name=first_name(who)))
    return facts
