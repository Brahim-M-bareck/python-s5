"""Décisions des personnages non joués à l'étage 6 : une politique de caractère, pas une règle.

Tirée des profils publics (`AXIOME-docs/content/characters/*.yaml`) ; le moteur revérifie tout
et remplace un choix impossible par une attente.

  * Exposé, chacun utilise d'abord son jeton sur lui-même, sinon prend une unité s'il en reste
    (Emma la donne à la personne la plus fragile, elle-même comprise), sinon paie le fonds.
  * Au dernier tour, Emma protégée cède sa protection à quelqu'un que la pénalité tuerait, si
    elle y survit.
  * Lena et Emma aident ceux qu'elles ne tiennent ni pour méfiants ni pour hostiles : jeton,
    attribution, fonds.
  * Adrian paie sa part au fonds mais n'offre une unité qu'à un allié.
  * Victor ne donne rien à personne, sauf à un allié ; il paie le fonds s'il est lui-même exposé.
"""

from ..common.social.models import ALLIED, HOSTILE, WARY, impression
from . import actions
from .rules import fund_amounts
from .state import FloorSixState

HELPERS = ("emma", "lena")


def choose(state: FloorSixState, who: str) -> str:
    """Choix d'un agent pour ce tour, d'après l'état au début du tour."""
    me = state.members[who]
    exposed = who not in state.protections
    others = [o for o in state.unprotected if o != who]
    if exposed:
        if state.tokens(who) > 0:
            return actions.make(actions.TOKEN, who)
        if state.available > 0 and who not in state.claimed:
            target = _fragile(state, state.unprotected) if who == "emma" else who
            return actions.make(actions.CLAIM, target)
        return _fund(state, who)
    if who == "emma" and state.turn >= state.config.max_turns:
        loss = state.config.timeout_integrity_loss
        dying = [o for o in others if state.members[o].integrity <= loss]
        if dying and me.integrity > loss and state.available == 0:
            return actions.make(actions.GIVE, _fragile(state, dying))
    helped = [o for o in others if _would_help(state, who, o)]
    if who == "adrian" and others and state.available == 0:
        return _fund(state, who)  # il paie sa part, il ne veut rien devoir
    if not helped:
        return actions.WAIT
    target = _fragile(state, helped)
    if state.tokens(who) > 0:
        return actions.make(actions.TOKEN, target)
    if state.available > 0 and who not in state.claimed:
        return actions.make(actions.CLAIM, target)
    if state.available == 0:
        return _fund(state, who)
    return actions.WAIT


def _would_help(state: FloorSixState, who: str, other: str) -> bool:
    feeling = impression(state.members[who].relation_to(other))
    if who in HELPERS:
        return feeling not in (WARY, HOSTILE)
    return feeling == ALLIED


def _fund(state: FloorSixState, who: str) -> str:
    amounts = fund_amounts(state, who)
    return actions.make(actions.FUND, amounts[-1]) if amounts else actions.WAIT


def _fragile(state: FloorSixState, people: list[str]) -> str:
    """La personne la plus exposée : intégrité la plus basse, puis l'ordre des rôles."""
    return min(people, key=lambda o: (state.members[o].integrity, state.survivors.index(o)))
