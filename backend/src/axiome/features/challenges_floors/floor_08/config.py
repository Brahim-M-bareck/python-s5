"""Valeurs D12 / floor_08.yaml ; aucune règle issue du décor."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FloorConfig:
    max_turns: int = 8
    required_activations: int = 3
    timeout_integrity_loss: int = 20


DEFAULT_CONFIG = FloorConfig()
