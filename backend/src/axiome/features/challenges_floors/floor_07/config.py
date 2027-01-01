"""Valeurs de `floor_07.yaml` : cinq tours de délibération, puis le scrutin."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FloorConfig:
    max_turns: int = 6
    convicted_integrity_loss: int = 30
    convicted_credits_loss: int = 3


DEFAULT_CONFIG = FloorConfig()
