"""Nombres de l'étage 5, recopiés de `AXIOME-docs/content/floors/floor_05.yaml`.

Le YAML est `balance_status: PROVISIONAL` : ces valeurs peuvent changer sans toucher aux règles.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FloorConfig:
    """Réglages de l'étage. `frozen=True` interdit de les modifier pendant une partie."""

    max_turns: int = 10
    max_turn_difference: int = 1  # |tA - tB| <= 1 : les deux consoles au même moment
    solo_max_turn_difference: int = 3  # un seul survivant : il court d'une console à l'autre
    timeout_integrity_loss: int = 25  # à tous les survivants
    # Console -> code. L'indice d'une console est affiché dans l'AUTRE zone (codes croisés).
    codes: tuple[tuple[str, str], ...] = (("console_a", "ALPHA-7"), ("console_b", "BETA-4"))

    def code_of(self, console: str) -> str:
        return dict(self.codes)[console]


DEFAULT_CONFIG = FloorConfig()
