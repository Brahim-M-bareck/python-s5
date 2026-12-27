"""Les trois langues du jeu : français, anglais et arabe.

Le français est la langue d'origine : chaque phrase française sert de clé dans le
dossier `translations`, et donne ses versions anglaise et arabe.
Rien n'est traduit pendant un tour : le router appelle `localize_all` juste avant l'envoi.

Chaque phrase part dans les trois langues à la fois : {"fr": …, "en": …, "ar": …}. La page peut
donc changer de langue au milieu d'un dialogue, sans rien demander au serveur et sans que
celui-ci ait à connaître la langue du joueur.
"""

from collections.abc import Mapping
from typing import Any

from .text import Message, fill, typeset

Translations = Mapping[str, tuple[str, str]]  # français -> (anglais, arabe)
LANGUAGES = ("en", "ar")


class Translator:
    """Traduit tout ce qui part au navigateur, à partir des dictionnaires des étages."""

    def __init__(self, *dictionaries: Translations) -> None:
        """Réunit les dictionnaires. Les clés reçoivent la même typographie que les phrases."""
        self._texts = {
            typeset(key): value for texts in dictionaries for key, value in texts.items()
        }

    def knows(self, text: str) -> bool:
        """Vrai si cette phrase a une traduction."""
        return _key(text) in self._texts

    def localize_all(self, value: Any, **context: str) -> Any:
        """Traduit chaque phrase d'une réponse, à toutes les profondeurs.

        Un identifiant n'est dans aucun dictionnaire : il reste un simple texte. `context`
        donne les valeurs communes, comme `you`, le prénom de la personne à qui l'on parle :
        l'arabe accorde les verbes avec elle.
        """
        if isinstance(value, str):
            if not self.knows(value):
                return typeset(str(value))
            return {
                "fr": str(value) if isinstance(value, Message) else typeset(value),
                **{language: self._write(value, language, context) for language in LANGUAGES},
            }
        if isinstance(value, dict):
            return {key: self.localize_all(item, **context) for key, item in value.items()}
        if isinstance(value, list | tuple):
            return [self.localize_all(item, **context) for item in value]
        return value

    def _write(self, value: Any, language: str, context: dict[str, str]) -> str:
        """Écrit une phrase dans une langue. Les valeurs de ses trous sont traduites aussi."""
        if not isinstance(value, str) or not self.knows(value):
            return str(value)
        translation = self._texts[_key(value)][LANGUAGES.index(language)]
        params = context | (value.params if isinstance(value, Message) else {})
        return fill(translation, params, lambda item: self._write(item, language, context))


def _key(text: str) -> str:
    """Clé d'une phrase : son modèle si elle a des trous, sinon la phrase entière."""
    return typeset(text.template if isinstance(text, Message) else text)
