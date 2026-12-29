"""AXIOME.

Floors 3-4 challenge feature (branch etage-3-4): pure handlers + campaign
slice service + FastAPI adapter. See docs/floors-3-4/LOCAL-RULES.md for the
local provisional rules and the integration contracts with neighbour floors.
"""

from .service import CampaignService, InMemoryRepository, SqliteRepository

__all__ = ["CampaignService", "InMemoryRepository", "SqliteRepository"]
