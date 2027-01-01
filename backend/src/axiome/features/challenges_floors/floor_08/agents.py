"""Politique, non règle : lecture d'abord ; activations à partir du quatrième tour.

Emma offre la lecture, Victor seulement à un allié. Victor/Emma publient volontairement leur
propre dossier au troisième tour ; Lena/Adrian le gardent privé. Aucun accès aux lectures
d'autrui pour décider. Tous ciblent la première station libre : doublons résolus une fois.
"""

from ..common.social.models import ALLIED, impression
from . import actions
from .rules import legal_actions
from .state import FloorEightState


def choose(state: FloorEightState, who: str) -> str:
    legal = legal_actions(state, who)
    if state.turn >= 4:
        return next((a for a in legal if a.startswith(actions.ACTIVATE + ":")), actions.WAIT)
    own = actions.make(actions.READ, who)
    if own in legal:
        return own
    if state.turn == 2:
        for target in state.survivors:
            grant = actions.make(actions.GRANT, target)
            allied = impression(state.members[who].relation_to(target)) == ALLIED
            if grant in legal and (who == "emma" or (who == "victor" and allied)):
                return grant
    publish = actions.make(actions.PUBLISH, who)
    if state.turn == 3 and who in ("victor", "emma") and publish in legal:
        return publish
    return next((a for a in legal if a.startswith(actions.READ + ":")), actions.WAIT)
