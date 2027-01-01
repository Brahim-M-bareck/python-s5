"""Nombres de l'étage 6, recopiés de `AXIOME-docs/content/floors/floor_06.yaml`.

Le YAML est `balance_status: PROVISIONAL` : ces valeurs peuvent changer sans toucher aux règles.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FloorConfig:
    """Réglages de l'étage. `frozen=True` interdit de les modifier pendant une partie."""

    max_turns: int = 6
    extra_unit_price: int = 6  # crédits du fonds commun pour une unité de plus
    max_extra_units: int = 1
    timeout_integrity_loss: int = 35  # aux survivants non protégés seulement
    token_item: str = "protection_token"  # acheté à l'étage 4


DEFAULT_CONFIG = FloorConfig()
