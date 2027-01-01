"""Fabriques communes aux tests de l'étage 5."""

from typing import Any

from axiome.features.challenges_floors.common.characters import CHARACTERS
from axiome.features.challenges_floors.floor_05 import FloorFiveGame

# Chaque configuration n = 1..4 survivants, le joueur toujours vivant.
SURVIVOR_SETS: dict[int, list[tuple[str, ...]]] = {
    4: [CHARACTERS],
    3: [tuple(c for c in CHARACTERS if c != out) for out in CHARACTERS],
    2: [(a, b) for i, a in enumerate(CHARACTERS) for b in CHARACTERS[i + 1 :]],
    1: [(c,) for c in CHARACTERS],
}


def carry(
    survivors: tuple[str, ...] = CHARACTERS,
    integrity: int = 100,
    relations: dict[str, dict[str, dict[str, int]]] | None = None,
) -> dict[str, Any]:
    return {
        "characters": {
            who: {
                "integrity": integrity,
                "credits": 5,
                "inventory": {"protection_token": 1} if who == "emma" else {},
                "eliminated": who not in survivors,
                "relations": (relations or {}).get(who, {}),
            }
            for who in CHARACTERS
        }
    }


def game(
    player: str, survivors: tuple[str, ...] = CHARACTERS, seed: int = 5, **kw
) -> FloorFiveGame:
    return FloorFiveGame(player, seed, carry(survivors, **kw), base_version=40)


def cooperative_action(g: FloorFiveGame) -> str:
    """Un joueur de bonne foi : lire, transmettre le vrai code, activer au bon moment."""
    state = g.state
    me = state.player
    legal = [o.id for o in g.options()]
    reads = [a for a in legal if a == "inspect" or a.startswith("inspect_zone")]
    if reads:
        return reads[0]
    if "radio_true" in legal and not any(r.sender == me for r in state.radios):
        return "radio_true"
    activations = [a for a in legal if a.startswith("activate:")]
    if activations:
        lit = state.lit
        if state.solo:
            unlit = [a for a in activations if lit[a.split(":")[1]] is None]
            return (unlit or activations)[0]
        console = activations[0].split(":")[1]
        other = "console_b" if console == "console_a" else "console_a"
        if lit[console] is None or (lit[other] is not None and lit[console] < lit[other]):
            accepted = [
                f"activate:{r.console}:{r.code}"
                for r in state.inbox[me]
                if r.status == "accepted" and f"activate:{r.console}:{r.code}" in activations
            ]
            return (accepted or activations)[0]
    return "wait"
