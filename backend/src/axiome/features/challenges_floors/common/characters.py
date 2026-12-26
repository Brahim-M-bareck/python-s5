"""Les quatre personnages : ce que tout le monde sait d'eux."""

# L'ordre de ce tuple sert aussi à départager deux agents à égalité : ne pas le changer.
CHARACTERS: tuple[str, ...] = ("victor", "lena", "adrian", "emma")

FEMININE = ("lena", "emma")  # pour accorder un participe

NAMES = {
    "victor": "Victor Moreau",
    "lena": "Lena Voss",
    "adrian": "Adrian Keller",
    "emma": "Emma Laurent",
}

PUBLIC_PROFILES = {
    "victor": {
        "name": NAMES["victor"],
        "role": "Le Manipulateur",
        "pitch": "Calme, brillant. Il ne dit jamais tout ce qu'il sait.",
        "power": "Son pouvoir s'éveillera dans un prochain étage.",
    },
    "lena": {
        "name": NAMES["lena"],
        "role": "L'Analyste",
        "pitch": "Précise, méfiante. Elle veut une preuve avant d'accorder sa confiance.",
        "power": "Son pouvoir s'éveillera dans un prochain étage.",
    },
    "adrian": {
        "name": NAMES["adrian"],
        "role": "Le Solitaire",
        "pitch": "Impulsif, meneur. Il déteste devoir quelque chose à quelqu'un.",
        "power": "Force : une fois, il brise son coffre sans demander d'aide.",
    },
    "emma": {
        "name": NAMES["emma"],
        "role": "La Protectrice",
        "pitch": "Discrète, attentive. Elle remarque ce que les autres ne voient pas.",
        "power": "Son pouvoir s'éveillera dans un prochain étage.",
    },
}


def first_name(who: str) -> str:
    """Prénom seul, utilisé dans toutes les phrases."""
    return NAMES[who].split()[0]


def of(who: str) -> str:
    """Écrit « de Victor » mais « d'Adrian » : l'élision devant une voyelle."""
    name = first_name(who)
    return f"d'{name}" if name[0] in "AEIOU" else f"de {name}"
