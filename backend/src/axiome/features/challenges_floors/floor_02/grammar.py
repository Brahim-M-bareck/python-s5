"""Accords en français : un seul endroit pour tous les textes de l'étage 2.

Deux conventions pour écrire un texte :

- on tape l'apostrophe droite et l'espace ordinaire du clavier. `typeset` met ensuite
  l'apostrophe courbe et les espaces insécables ;
- un mot entre accolades s'accorde avec le document dont on parle : « {Celui}-ci » devient
  « Celui-ci » pour un registre et « Celle-ci » pour une photographie. Une réplique peut
  aussi recevoir ses propres mots, comme « {nom} » pour la personne à qui l'on parle.
"""

from ..common.text import typeset

MASCULINE = {"le": "le", "il": "il", "celui": "celui", "faux": "faux", "e": ""}
FEMININE = {"le": "la", "il": "elle", "celui": "celle", "faux": "fausse", "e": "e"}
FEMININE_KINDS = ("photo", "resignation")

# La lettre qui n'accuse personne, nommée dans les répliques de la tentation.
LETTER_WORDS = {
    "resignation": {"lettre": "cette lettre", "mention": "Démission"},
    "death": {"lettre": "cet acte", "mention": "Décès"},
}


def agree(text: str, kind: str | None = None, **own_words: str) -> str:
    """Remplace les mots entre accolades, puis met la phrase en forme.

    `kind` est la nature du document, `own_words` les mots propres à cette phrase. Chaque
    mot existe aussi avec une majuscule : « {Le} » donne « Le » ou « La ».
    """
    words = FEMININE if kind in FEMININE_KINDS else MASCULINE
    words = words | LETTER_WORDS.get(kind or "", {}) | own_words
    capitals = {key.capitalize(): word[:1].upper() + word[1:] for key, word in words.items()}
    return typeset(text.format(**words, **capitals))
