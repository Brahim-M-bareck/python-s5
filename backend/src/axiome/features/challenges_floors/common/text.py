"""Les phrases du jeu : mise en forme française et phrases traduisibles.

Dans le code, on tape l'apostrophe droite et l'espace ordinaire du clavier ; `typeset` met en
forme. Une phrase fixe reste un simple texte. Une phrase à trous est fabriquée par `tr` : elle
garde son modèle et ses valeurs, ce qui permet à `translate.py` de la réécrire en anglais ou en
arabe au moment de l'envoyer. Les règles du jeu, elles, ne connaissent que le français.

Un modèle contient deux sortes de trous :

- « {nom} » est remplacé par une valeur, et « {gain#} » par le seul nombre d'un montant ;
- « [nom:venu|venue] » choisit le premier mot pour un homme, le second pour une femme.
  « [count=2:deux|plusieurs] » choisit le premier mot si la valeur est égale à 2.
"""

import re
from collections.abc import Callable
from typing import Any

NO_BREAK = "\u00a0"  # espace insécable : le signe ne passe jamais seul à la ligne

# Valeurs féminines : deux prénoms, puis les documents dont le nom arabe est féminin.
FEMININE_VALUES = ("Lena", "Emma", "photo", "resignation", "death")

_CHOICE = re.compile(r"\[(\w+)(?:=(\w+))?:([^|\]]*)\|([^\]]*)\]")
_BLANK = re.compile(r"\{(\w+)(#?)\}")


class Message(str):
    """Une phrase à trous. Elle s'utilise partout comme le texte français qu'elle contient."""

    template: str
    params: dict[str, Any]

    def __new__(cls, template: str, params: dict[str, Any]) -> "Message":
        """Écrit la phrase française, et retient de quoi l'écrire dans une autre langue."""
        message = super().__new__(cls, typeset(fill(template, params)))
        message.template = template
        message.params = params
        return message


def tr(template: str, **params: Any) -> Message:
    """Fabrique une phrase traduisible : `tr("Voter contre {name}", name="Emma")`."""
    return Message(template, params)


def fill(template: str, params: dict[str, Any], write: Callable[[Any], str] = str) -> str:
    """Remplit les trous d'un modèle. `write` transforme chaque valeur en texte."""

    def choose(match: re.Match[str]) -> str:
        key, expected, first, second = match.groups()
        value = str(params.get(key, ""))
        return (
            first if (value == expected if expected else value not in FEMININE_VALUES) else second
        )

    def insert(match: re.Match[str]) -> str:
        value = params[match[1]]
        return str(value.params["count"]) if match[2] else write(value)

    return _BLANK.sub(insert, _CHOICE.sub(choose, template))


def typeset(text: str) -> str:
    """Applique la typographie française à une phrase tapée simplement.

    L'apostrophe devient courbe, et l'espace devient insécable avant « ? ! : ; » et à
    l'intérieur des guillemets. Une heure comme 03:17 n'a pas d'espace : elle ne change pas.
    Une phrase traduisible est déjà en forme : elle est rendue telle quelle.
    """
    if isinstance(text, Message):
        return text
    text = text.replace("'", "’").replace("« ", f"«{NO_BREAK}")
    return re.sub(r" ([?!:;»])", rf"{NO_BREAK}\1", text)


def amount(number: int) -> Message:
    """Écrit « 1 point » ou « 3 points »."""
    return tr("{count} points" if number > 1 else "{count} point", count=number)


def signed(number: int) -> str:
    """Écrit « +1 », « 0 » ou « −1 », avec un vrai signe moins."""
    return f"{number:+d}".replace("-", "−") if number else "0"
