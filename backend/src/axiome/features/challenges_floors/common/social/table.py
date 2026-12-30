"""What a floor of the social layer may read and change during a turn.

The session object of `session/social_service.py` satisfies this protocol. Floors depend on this
shape, never on the session module, so their rules stay importable without the server.
"""

from __future__ import annotations

from typing import Protocol

from .models import ROLE_ORDER, AgentMemory, CharacterState


class SocialTable(Protocol):
    player_role: str
    chars: dict[str, CharacterState]
    memories: dict[str, AgentMemory]
    events: list[dict]
    public_facts: list[str]
    private_notes: dict[str, str]
    global_turn: int


def active_roles(table: SocialTable) -> list[str]:
    """Characters still playing, in stable role order."""
    return [r for r in ROLE_ORDER if table.chars[r].active]


def visible_events(table: SocialTable) -> list[dict]:
    """Events whose frozen audience includes the player (or public ones)."""
    player = table.player_role
    return [e for e in table.events if player in e.get("audience", []) or not e.get("audience")]
