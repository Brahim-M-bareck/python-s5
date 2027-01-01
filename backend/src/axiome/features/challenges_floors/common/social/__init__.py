"""Social layer shared by floors 3 and up: D11 directional relations, memories, commitments,
deterministic agent policies, tactical movement and private agent observations.

Pure code: no FastAPI, no database, no network. Floors 1-2 still use `common/bonds.py`; task R-05
moves them onto this model so the whole campaign has one relationship scale.
"""
