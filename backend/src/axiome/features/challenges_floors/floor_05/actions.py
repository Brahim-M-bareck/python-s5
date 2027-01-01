"""Identifiants des actions de l'étage 5 : les mots échangés entre le navigateur et le moteur.

Une activation porte sa console et le code essayé : `activate:console_a:ALPHA-7`. Seuls les codes
que le personnage connaît sont proposés ; le serveur revérifie toujours.
"""

WAIT = "wait"
INSPECT = "inspect"  # lire l'indice affiché dans sa zone (le code de l'autre console)
RADIO_TRUE = "radio_true"  # transmettre par radio le vrai code à l'autre zone
RADIO_FALSE = "radio_false"  # transmettre un faux code
ACTIVATE = "activate"  # préfixe : activate:<console>:<code>
# Un seul survivant : le passage est ouvert, il lit lui-même les deux indices.
INSPECT_ZONE = "inspect_zone"  # préfixe : inspect_zone:A ou inspect_zone:B

RADIOS = (RADIO_TRUE, RADIO_FALSE)


def activation(console: str, code: str) -> str:
    return f"{ACTIVATE}:{console}:{code}"


def parse_activation(action: str) -> tuple[str, str] | None:
    """`activate:console_a:ALPHA-7` -> ("console_a", "ALPHA-7") ; toute autre forme -> None."""
    parts = action.split(":")
    if len(parts) != 3 or parts[0] != ACTIVATE:
        return None
    return parts[1], parts[2]


def inspect_zone(zone: str) -> str:
    return f"{INSPECT_ZONE}:{zone}"
