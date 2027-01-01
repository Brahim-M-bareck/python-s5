"""Décisions de Victor, Lena, Adrian et Emma à l'étage 5 : une politique, pas une règle.

Elles suivent leurs profils publics (`common/characters.py`) et passent par les mêmes
`legal_actions` que le joueur. Chacun, dans l'ordre :

1. lit l'indice de sa zone s'il ne l'a pas encore lu ;
2. transmet ce code par radio à l'autre zone :
   - Victor (le manipulateur) ment à sa première transmission si un autre peut aussi parler
     dans sa zone (on ne saura pas qui a menti) et si personne en face n'est son allié ;
   - Lena (l'analyste) attend d'avoir reçu un code avant de donner le sien (donnant-donnant),
     et cède à partir du tour `LENA_GIVES_IN` ;
   - Adrian (le solitaire, qui ne veut rien devoir) transmet tout de suite, sans mentir ;
   - Emma (la protectrice) transmet tout de suite, sans mentir ;
   on retransmet le vrai code si la console d'en face reste éteinte `RESEND_AFTER` tours ;
3. active la console de sa zone avec le code auquel il fait le plus confiance. Un seul agent
   par zone s'en charge ; dans la zone du joueur, la console lui est laissée jusqu'au tour
   `TAKE_OVER_TURN`. Une console déjà allumée n'est réactivée que pour se caler sur l'autre.
"""

from ..common.social.models import ALLIED, impression
from . import actions
from .rules import console_read_in, legal_actions, usable_codes
from .state import CONSOLE_OF_ZONE, OTHER_ZONE, FloorFiveState

LENA_GIVES_IN = 6
RESEND_AFTER = 3
TAKE_OVER_TURN = 8


def choose(state: FloorFiveState, who: str) -> str:
    legal = legal_actions(state, who)
    if actions.INSPECT in legal:
        return actions.INSPECT
    radio = _radio(state, who, legal)
    if radio:
        return radio
    return _activation(state, who, legal) or actions.WAIT


def _radio(state: FloorFiveState, who: str, legal: list[str]) -> str | None:
    if actions.RADIO_TRUE not in legal:
        return None
    mine = [r for r in state.radios if r.sender == who]
    if not mine:
        if who == "lena" and not state.inbox[who] and state.turn < LENA_GIVES_IN:
            return None
        return actions.RADIO_FALSE if _victor_lies(state, who) else actions.RADIO_TRUE
    target = console_read_in(state.zone_of[who])
    if state.lit[target] is None and state.turn - mine[-1].turn >= RESEND_AFTER:
        return actions.RADIO_TRUE
    return None


def _victor_lies(state: FloorFiveState, who: str) -> bool:
    if who != "victor" or not state.zone_mates(who):
        return False
    listeners = state.in_zone(OTHER_ZONE[state.zone_of[who]])
    me = state.members[who]
    return all(impression(me.relation_to(o)) != ALLIED for o in listeners)


def _activation(state: FloorFiveState, who: str, legal: list[str]) -> str | None:
    zone = state.zone_of[who]
    console = CONSOLE_OF_ZONE[zone]
    other = CONSOLE_OF_ZONE[OTHER_ZONE[zone]]
    if state.player in state.zone_mates(who) and state.turn < TAKE_OVER_TURN:
        return None
    # Un seul agent par zone : le premier, dans l'ordre stable, qui a un code à essayer.
    for mate in state.in_zone(zone):
        if mate == state.player:
            continue
        if usable_codes(state, mate, console):
            if mate != who:
                return None
            break
    mine, theirs = state.lit[console], state.lit[other]
    if mine is not None and (theirs is None or mine >= theirs):
        return None  # déjà allumée, et pas en retard sur l'autre
    code = _trusted_code(state, who, console)
    if code is None:
        return None
    action = actions.activation(console, code)
    return action if action in legal else None


def _trusted_code(state: FloorFiveState, who: str, console: str) -> str | None:
    """Le code déjà accepté, sinon celui de l'expéditeur le plus fiable (puis le plus ancien)."""
    codes = usable_codes(state, who, console)
    if not codes:
        return None
    member = state.members[who]
    best: tuple[int, int, int, str] | None = None
    for received in state.inbox[who]:
        if received.console != console or received.code not in codes:
            continue
        accepted = 0 if received.status == "accepted" else 1
        key = (accepted, -member.relation_to(received.sender).trust, received.turn, received.code)
        if best is None or key < best:
            best = key
    return best[3] if best else codes[0]
