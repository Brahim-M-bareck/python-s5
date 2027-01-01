"""Politique déterministe, distincte des règles ; uniquement des options autorisées.

Personne ne publie contre soi. Victor et Adrian ménagent leurs alliés ; Lena choisit la cible
la plus fragile ; Emma s'abstient si la sanction éliminerait la cible. À égalité, ordre canonique.
Ni le choix du joueur ni les preuves privées d'autrui ne servent à décider.
"""

from ..common.social.models import ALLIED, impression
from . import actions
from .rules import legal_actions
from .state import FloorSevenState


def choose(state: FloorSevenState, who: str) -> str:
    legal = legal_actions(state, who)
    fallback = actions.ABSTAIN if state.ballot else actions.WAIT
    candidates = []
    for action in legal:
        if action in (actions.WAIT, actions.ABSTAIN):
            continue
        evidence = state.evidence[action.split(":")[-1]]
        target = evidence.target
        if target == who:
            continue
        if who in ("victor", "adrian"):
            if impression(state.members[who].relation_to(target)) == ALLIED:
                continue
        if state.ballot and who == "emma":
            if state.members[target].integrity <= state.config.convicted_integrity_loss:
                continue
        candidates.append(action)
    if who == "lena":
        candidates.sort(
            key=lambda a: state.members[state.evidence[a.split(":")[-1]].target].integrity
        )
    return candidates[0] if candidates else fallback
