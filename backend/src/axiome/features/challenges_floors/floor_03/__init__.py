"""Floor 3 — « Le Dilemme » (secret cooperation, D03 as ratified 2026-12-30).

    rules.py        pure rules: simultaneous choices, commitments, puzzle, expiration
    dialogue.py     clue exchange topics of the talk action (offer / request a clue)
    turn.py         one turn: agent choices, pledges, movement, then the rules
    persistence.py  state <-> JSON snapshot

The campaign-facing game object is `session/social_floors.py::Floor3Game` (shared with floor 4
through one social session); making it a self-contained engine like floors 1-2 is not scheduled yet.
"""
