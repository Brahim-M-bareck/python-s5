"""Les six documents du bureau : quatre vrais et deux faux choisis par la graine.

Leurs titres et leurs contenus sont écrits dans `narrative.py`.
"""

from dataclasses import dataclass
from random import Random

from . import narrative

# Chaque vérité touche une personne précise.
OWNERS = {"register": "adrian", "plan": "victor", "report": "lena", "photo": "emma"}
KIND_OF = {owner: kind for kind, owner in OWNERS.items()}

LETTERS = ("resignation", "death")  # premier faux : n'accuse personne, donc très tentant
COPIED = ("register", "plan", "report")  # second faux : la copie modifiée d'un vrai


@dataclass(frozen=True)
class Document:
    """Un document. Seuls `id` et `title` sont visibles sans l'examiner."""

    id: str  # « doc_1 » à « doc_6 », tirés au sort : l'identifiant ne trahit rien
    title: str
    kind: str  # se devine au titre, mais n'est jamais envoyé
    is_true: bool  # SECRET
    owner: str | None  # SECRET tant qu'on ne l'a pas examiné
    text: str  # SECRET tant qu'on ne l'a pas examiné


def deal_documents(rng: Random) -> list[Document]:
    """Fabrique les quatre vrais documents et les deux faux, puis les mélange.

    La copie modifiée porte le même titre que son original : une lettre, A ou B, distingue
    les deux exemplaires sans dire lequel est le bon.
    """
    letter = rng.choice(LETTERS)
    copied = rng.choice(COPIED)
    drafts = [(kind, True) for kind in OWNERS] + [(letter, False), (copied, False)]
    rng.shuffle(drafts)

    documents: list[Document] = []
    for number, (kind, is_true) in enumerate(drafts, start=1):
        title = narrative.TITLES[kind]
        if kind == copied:
            is_first = all(document.kind != kind for document in documents)
            title = narrative.copy_title(kind, "A" if is_first else "B")
        text = narrative.document_text(kind, is_true)
        documents.append(Document(f"doc_{number}", title, kind, is_true, OWNERS.get(kind), text))
    return documents
