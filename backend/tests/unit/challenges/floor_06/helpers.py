"""Fabriques communes aux tests de l'étage 6."""

from typing import Any

import pytest

from axiome.features.challenges_floors.common.characters import CHARACTERS
from axiome.features.challenges_floors.floor_06 import FloorSixGame, agents

# Chaque configuration n = 1..4 survivants, le joueur toujours vivant.
SURVIVOR_SETS: dict[int, list[tuple[str, ...]]] = {
    4: [CHARACTERS],
    3: [tuple(c for c in CHARACTERS if c != out) for out in CHARACTERS],
    2: [(a, b) for i, a in enumerate(CHARACTERS) for b in CHARACTERS[i + 1 :]],
    1: [(c,) for c in CHARACTERS],
}


def carry(
    survivors: tuple[str, ...] = CHARACTERS,
    integrity: int | dict[str, int] = 100,
    credits: int = 5,
    tokens: dict[str, int] | None = None,
) -> dict[str, Any]:
    def int_of(who: str) -> int:
        return integrity if isinstance(integrity, int) else integrity.get(who, 100)

    return {
        "characters": {
            who: {
                "integrity": int_of(who),
                "credits": credits,
                "inventory": {"protection_token": (tokens or {}).get(who, 0)},
                "eliminated": who not in survivors,
                "relations": {},
            }
            for who in CHARACTERS
        },
        "flags": {"f05.all_reached": len(survivors) == 4},
    }


def game(
    player: str, survivors: tuple[str, ...] = CHARACTERS, seed: int = 5, **kw: Any
) -> FloorSixGame:
    return FloorSixGame(player, seed, carry(survivors, **kw), base_version=60)


def quiet_agents(monkeypatch: pytest.MonkeyPatch, plan: dict[str, list[str]] | None = None) -> None:
    """Les agents jouent `plan[who]` tour après tour, puis attendent."""
    moves = {who: list(steps) for who, steps in (plan or {}).items()}

    def choose(state, who):
        steps = moves.get(who)
        return steps.pop(0) if steps else "wait"

    monkeypatch.setattr(agents, "choose", choose)


def good_faith(g: FloorSixGame) -> str:
    """Un joueur de bonne foi : se protéger, sinon financer l'unité qui manque, sinon attendre."""
    ids = [o.id for o in g.options()]
    me = g.state.player
    for wanted in (f"token:{me}", f"claim:{me}"):
        if wanted in ids:
            return wanted
    funds = [i for i in ids if i.startswith("fund:")]
    return funds[-1] if funds else "wait"
