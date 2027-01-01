"""Fabriques F07 : toutes les combinaisons de survivants et preuves issues du contrat."""

from itertools import combinations
from typing import Any

from axiome.features.challenges_floors.common.characters import CHARACTERS
from axiome.features.challenges_floors.floor_07 import FloorSevenGame, agents

SURVIVOR_SETS = {n: list(combinations(CHARACTERS, n)) for n in range(1, 5)}


def carry(
    survivors: tuple[str, ...] = CHARACTERS,
    lies: tuple[tuple[str, str], ...] = (),
    integrity: int = 100,
    credits: int = 5,
) -> dict[str, Any]:
    return {
        "characters": {
            who: {
                "integrity": integrity,
                "credits": credits,
                "inventory": {"protection_token": 1},
                "eliminated": who not in survivors,
                "relations": {
                    other: {"trust": 50, "affinity": 50, "suspicion": 0, "hostility": 0}
                    for other in CHARACTERS
                    if other != who
                },
            }
            for who in CHARACTERS
        },
        "flags": {
            "f05.lies": [list(pair) for pair in lies],
            "f05.all_reached": True,
            "f06.rescues": ["lena"],
            "f06.emergency_exit": False,
        },
    }


def game(player: str = "emma", survivors: tuple[str, ...] = CHARACTERS, **kw) -> FloorSevenGame:
    return FloorSevenGame(player, 17, carry(survivors, **kw), base_version=70)


def quiet_agents(monkeypatch, votes=None, presents=None):
    def choose(state, who):
        if state.ballot:
            return (votes or {}).get(who, "abstain")
        return (presents or {}).get((state.turn, who), "wait")

    monkeypatch.setattr(agents, "choose", choose)


def to_ballot(g):
    while not g.state.ballot:
        g.play("wait")
