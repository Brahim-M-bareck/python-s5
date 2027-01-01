"""Contrat serveur vers F09 : ressources, anciens faits, publications réelles et permissions.

Les noms f08.* sont documentés dans state.py. Seul `publications` atteste une publication ;
read_log/access_grants ne deviennent jamais publics. L'audience est celle du tour de publication.
"""

from copy import deepcopy
from dataclasses import asdict
from typing import Any

from ..common.characters import CHARACTERS
from .content import DOSSIERS
from .state import FloorEightState


def carry_to_floor_nine(state: FloorEightState) -> dict[str, Any]:
    return {
        "characters": {who: asdict(state.members[who]) for who in CHARACTERS},
        "flags": {
            **deepcopy(state.flags),
            "f08.activated_station_ids": [d.station_id for d in DOSSIERS
                                           if d.station_id in state.activated_station_ids],
            "f08.publications": [
                {"owner": p.owner, "content_version": p.content_version,
                 "turn": p.turn, "audience": list(p.audience)}
                for who in CHARACTERS if (p := state.publications.get(who)) is not None
            ],
            "f08.read_log": {
                who: [owner for owner in CHARACTERS if owner in state.read_log.get(who, set())]
                for who in CHARACTERS
            },
            "f08.access_grants": {owner: [who for who in CHARACTERS
                                          if who in state.access_grants.get(owner, set())]
                                  for owner in CHARACTERS},
            "f08.emergency_exit": state.emergency_exit,
        },
    }
