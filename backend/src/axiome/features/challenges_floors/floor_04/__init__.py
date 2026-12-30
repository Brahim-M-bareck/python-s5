"""Floor 4 — « Le Marché » (market_deposit).

    rules.py        pure rules: market, deposits, repair kits, documents, pledges, expiry
    turn.py         one turn: agent actions (validated LLM proposals), movement, then the rules
    projection.py   what the player may see of the market and reactor
    handoff.py      individual clearance and the result handed to floor 5
    persistence.py  state <-> JSON snapshot
"""
