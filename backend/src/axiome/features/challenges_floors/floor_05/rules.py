"""Règles de l'étage 5 : zones A/B, indices croisés, radio, consoles, réussite et échec.

Source : `AXIOME-docs/docs/NARRATIVE.md` §05 et `floor_05.yaml`. Chaque zone affiche le code de
la console de l'AUTRE zone ; on se le transmet par radio (seul canal entre les zones). Un code
valide enregistre le tour d'activation de sa console, et une nouvelle activation le rafraîchit.
Réussite si les deux consoles ont été activées à au plus `window` tours d'écart.

Toutes les actions d'un tour sont simultanées : lectures, puis transmissions, puis activations.
Un code reçu pendant un tour ne peut servir qu'au tour suivant.
"""

from . import actions, narrative
from .state import (
    CONSOLE_OF_ZONE,
    OTHER_ZONE,
    ZONE_OF_CONSOLE,
    ZONES,
    Event,
    FloorFiveState,
    Heard,
    Phase,
    Radio,
    Received,
)


def clue_zone(console: str) -> str:
    """Zone où est affiché l'indice d'une console : toujours l'autre zone."""
    return OTHER_ZONE[ZONE_OF_CONSOLE[console]]


def console_read_in(zone: str) -> str:
    """Console dont le code est écrit dans cette zone."""
    return CONSOLE_OF_ZONE[OTHER_ZONE[zone]]


def usable_codes(state: FloorFiveState, who: str, console: str) -> list[str]:
    """Codes qu'un personnage peut essayer sur une console, sans doublon, dans l'ordre reçu."""
    codes: list[str] = []
    if console in state.known[who]:
        codes.append(state.config.code_of(console))
    for received in state.inbox[who]:
        if received.console == console and received.status != "refused":
            if received.code not in codes:
                codes.append(received.code)
    return codes


def legal_actions(state: FloorFiveState, who: str) -> list[str]:
    """Actions permises à un personnage ce tour-ci."""
    if state.phase is Phase.FINISHED or who not in state.survivors:
        return []
    legal = [actions.WAIT]
    if state.solo:
        for zone in ZONES:
            if console_read_in(zone) not in state.known[who]:
                legal.append(actions.inspect_zone(zone))
        for console in CONSOLE_OF_ZONE.values():
            legal += [actions.activation(console, c) for c in usable_codes(state, who, console)]
        return legal
    zone = state.zone_of[who]
    read = console_read_in(zone)
    if read not in state.known[who]:
        legal.append(actions.INSPECT)
    else:
        legal += list(actions.RADIOS)
    mine = CONSOLE_OF_ZONE[zone]
    legal += [actions.activation(mine, c) for c in usable_codes(state, who, mine)]
    return legal


def fake_code(state: FloorFiveState, sender: str, console: str) -> str:
    """Un faux code plausible : même mot, autre chiffre. Déterministe, jamais le vrai."""
    word, _, digit = state.config.code_of(console).partition("-")
    shift = 1 + (state.seed + state.turn + len(sender)) % 8
    return f"{word}-{(int(digit) + shift) % 10}"


def resolve_turn(state: FloorFiveState, choices: dict[str, str]) -> list[Heard]:
    """Applique les choix du tour (déjà vérifiés), dans l'ordre lire -> transmettre -> activer."""
    heard: list[Heard] = []
    for who, action in choices.items():
        heard += _read(state, who, action)
    for who, action in choices.items():
        if action in actions.RADIOS:
            heard += _transmit(state, who, truthful=action == actions.RADIO_TRUE)
    tried = []
    for who, action in choices.items():
        parsed = actions.parse_activation(action)
        if parsed:
            tried.append((who, *parsed))
    for who, console, code in tried:
        heard += _activate(state, who, console, code)
    return heard


def _read(state: FloorFiveState, who: str, action: str) -> list[Heard]:
    if action == actions.INSPECT:
        console = console_read_in(state.zone_of[who])
    elif action.startswith(actions.INSPECT_ZONE + ":"):
        console = console_read_in(action.split(":", 1)[1])
    else:
        return []
    state.known[who].add(console)
    code = state.config.code_of(console)
    event = Event("clue", who, text=narrative.clue(console, code), data={"console": console})
    return [Heard(event, frozenset({who}))]


def _transmit(state: FloorFiveState, sender: str, truthful: bool) -> list[Heard]:
    console = console_read_in(state.zone_of[sender])
    code = state.config.code_of(console) if truthful else fake_code(state, sender, console)
    listeners = tuple(state.in_zone(ZONE_OF_CONSOLE[console]))
    state.radios.append(Radio(state.turn, sender, console, code, truthful, listeners))
    for listener in listeners:
        state.inbox[listener].append(Received(code, console, sender, state.turn))
    # Une réplique (type « line ») : la page l'affiche avec le portrait de celui qui parle.
    data = {"console": console, "mood": "neutral", "radio": True}
    event = Event("line", sender, text=narrative.radio(code), data=data)
    return [Heard(event, frozenset({sender, *listeners}))]


def _activate(state: FloorFiveState, who: str, console: str, code: str) -> list[Heard]:
    zone_people = frozenset(state.in_zone(ZONE_OF_CONSOLE[console])) | {who}
    if code == state.config.code_of(console):
        state.lit[console] = state.turn
        for received in state.inbox[who]:
            if received.console == console and received.code == code:
                received.status = "accepted"
        text = narrative.console_lit(console, state.turn)
        return [Heard(Event("console_lit", who, text=text, data={"console": console}))]
    heard = [
        Heard(
            Event("console_refused", who, text=narrative.refused(code), data={"console": console}),
            zone_people,
        )
    ]
    liars = []
    for received in state.inbox[who]:
        if received.console == console and received.code == code:
            received.status = "refused"
            if received.sender not in liars:
                liars.append(received.sender)
    for liar in liars:
        if (liar, who) not in state.lies:
            state.lies.append((liar, who))
        text = narrative.lie_found(liar)
        heard.append(Heard(Event("lie_discovered", liar, who, text=text), frozenset({who})))
    return heard


def succeeded(state: FloorFiveState) -> bool:
    a, b = state.lit["console_a"], state.lit["console_b"]
    return a is not None and b is not None and abs(a - b) <= state.window


def end_of_turn(state: FloorFiveState) -> list[Heard]:
    """Réussite, expiration (-25 INT à tous, sortie de secours), ou tour suivant."""
    if succeeded(state):
        state.success = True
        state.phase = Phase.FINISHED
        return [Heard(Event("doors_open", text=narrative.DOORS_OPEN))]
    if state.turn >= state.config.max_turns:
        return _timeout(state)
    state.turn += 1
    return [Heard(Event("turn_started", data={"turn": state.turn}))]


def _timeout(state: FloorFiveState) -> list[Heard]:
    state.success = False
    state.emergency_exit = True
    state.phase = Phase.FINISHED
    heard = [Heard(Event("timeout", text=narrative.TIMEOUT))]
    loss = state.config.timeout_integrity_loss
    for who in list(state.survivors):
        member = state.members[who]
        member.integrity = max(0, member.integrity - loss)
        heard.append(Heard(Event("integrity_lost", who, data={"amount": loss})))
    # INT = 0 : élimination irréversible en fin de résolution (GDD).
    for who in list(state.survivors):
        if state.members[who].integrity == 0:
            state.members[who].eliminated = True
            state.eliminated_here.append(who)
            heard.append(Heard(Event("eliminated", who, text=narrative.eliminated(who))))
    return heard
