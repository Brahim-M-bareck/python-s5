"""Fixtures de campagne F08, sans secret embarqué dans le client."""

from itertools import combinations

from axiome.features.challenges_floors.common.characters import CHARACTERS
from axiome.features.challenges_floors.floor_08 import FloorEightGame, agents

SURVIVOR_SETS = {n: list(combinations(CHARACTERS, n)) for n in range(1, 5)}


def carry(survivors=CHARACTERS, integrity=100, credits=5):
    return {
        "characters": {
            who: {
                "integrity": integrity, "credits": credits,
                "inventory": {"energy_cell": 2, "protection_token": 1},
                "eliminated": who not in survivors,
                "relations": {other: {"trust": 50, "affinity": 50, "suspicion": 0, "hostility": 0}
                              for other in CHARACTERS if other != who},
            } for who in CHARACTERS
        },
        "flags": {"f05.lies": [["lena", "adrian"]], "f06.rescues": ["lena"],
                  "f07.verdict": "no_verdict", "f07.convicted": None},
    }


def game(player="emma", survivors=CHARACTERS, **kwargs):
    return FloorEightGame(player, 17, carry(survivors, **kwargs), base_version=76)


def quiet_agents(monkeypatch, choices=None):
    monkeypatch.setattr(agents, "choose",
                        lambda state, who: (choices or {}).get((state.turn, who), "wait"))
