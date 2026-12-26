"""Mise en forme des textes français.

Dans le code, on tape l'apostrophe droite et l'espace ordinaire du clavier. La mise en
forme se fait à la sortie : `typeset_all` traite d'un coup tout ce qui part au navigateur.
"""

import re
from typing import Any

NO_BREAK = "\u00a0"  # espace insécable : le signe ne passe jamais seul à la ligne


def typeset(text: str) -> str:
    """Applique la typographie française à une phrase tapée simplement.

    L'apostrophe devient courbe, et l'espace devient insécable avant « ? ! : ; » et à
    l'intérieur des guillemets. Une heure comme 03:17 n'a pas d'espace : elle ne change pas.
    """
    text = text.replace("'", "’").replace("« ", f"«{NO_BREAK}")
    return re.sub(r" ([?!:;»])", rf"{NO_BREAK}\1", text)


def typeset_all(value: Any) -> Any:
    """Met en forme chaque texte d'une réponse, à toutes les profondeurs.

    Les identifiants n'ont ni apostrophe ni espace : ils ne changent jamais.
    """
    if isinstance(value, str):
        return typeset(value)
    if isinstance(value, dict):
        return {key: typeset_all(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [typeset_all(item) for item in value]
    return value


def amount(number: int) -> str:
    """Écrit « 1 point » ou « 3 points »."""
    return f"{number} point{'s' if number > 1 else ''}"


def signed(number: int) -> str:
    """Écrit « +1 », « 0 » ou « −1 », avec un vrai signe moins."""
    return f"{number:+d}".replace("-", "−") if number else "0"
