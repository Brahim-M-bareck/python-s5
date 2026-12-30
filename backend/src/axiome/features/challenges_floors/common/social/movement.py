"""Server-authoritative tactical movement on the tile grid (D10, simplified slice rule).

At most six cardinal steps, x first then y, clamped to the grid. Recomputed on the server from the
requested destination; the client never moves a character itself.
"""

from __future__ import annotations

from .models import GRID_H, GRID_W, CharacterState

MAX_STEPS = 6


def apply_movement(
    chars: dict[str, CharacterState],
    actor: str,
    destination,
    events: list[dict],
    audience: list[str],
) -> None:
    if not destination:
        return
    character = chars[actor]
    tx = max(0, min(GRID_W - 1, int(destination[0])))
    ty = max(0, min(GRID_H - 1, int(destination[1])))
    x, y = character.pos
    for _ in range(MAX_STEPS):
        if x == tx and y == ty:
            break
        if x != tx:
            x += 1 if tx > x else -1
        elif y != ty:
            y += 1 if ty > y else -1
    if (x, y) != character.pos:
        events.append({
            "type": "MOVEMENT",
            "actor": actor,
            "from": list(character.pos),
            "to": [x, y],
            "audience": sorted(audience),
        })
        character.pos = (x, y)
