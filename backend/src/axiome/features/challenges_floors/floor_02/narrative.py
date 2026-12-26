"""Textes affichés par l'écran à l'étage 2 : règles, documents, actions et bilan.

Les répliques des personnages sont dans `lines.py` et les scènes dans `scenes.py`. Les
nombres viennent de `config.py` : changer un prix change aussi la phrase.

    1. souvenirs                3. documents et actions
    2. règles affichées         4. actions perdues et points

Les mots entre accolades, comme « {Celui} », sont expliqués dans `grammar.py`.
"""

from typing import TYPE_CHECKING

from ..common.characters import FEMININE, first_name
from ..common.text import amount, signed, typeset
from . import actions
from .config import FloorTwoConfig
from .grammar import agree

if TYPE_CHECKING:  # évite un import circulaire : seuls les types sont nécessaires
    from .documents import Document
    from .state import FloorTwoState

# ---------------------------------------------------------------- 1. souvenirs

# Souvenir rendu en fin d'étage : seul le joueur lit celui de SON personnage.
MEMORIES = {
    "victor": "Vous dessinez une cinquième chaise sur le plan. Puis vous l'effacez.",
    "lena": "La case du témoin est vide. Vous signez seule.",
    "adrian": "Cinq sont entrés. Vous en comptez quatre qui sortent.",
    "emma": "Vous redressez le col de quelqu'un sans visage. « Souris, c'est pour nous. »",
}


def memory(who: str) -> str:
    """Souvenir de ce personnage, prêt à être affiché."""
    return typeset(MEMORIES[who])


# ---------------------------------------------------------------- 2. règles affichées

FINISHED_RULE = typeset("L'étage est terminé.")


def file_rule() -> str:
    """Règle du défi 1. Elle ne parle pas du vote, que le joueur ne connaît pas encore."""
    return typeset(
        "Vous avez trouvé un dossier scellé sur quelqu'un d'autre. Le lire donne un indice, "
        "mais brise le sceau. Le rendre scellé, ou le détruire, vous vaut la confiance de "
        "cette personne, et sa parole de vous épargner."
    )


def desk_rule(state: "FloorTwoState") -> str:
    """Règle du défi 2, avec ses deux façons d'échouer : un faux, ou le temps écoulé."""
    goal = f"Faites archiver trois documents authentiques en {state.last_turn} tours."
    if state.is_pair:  # ni signature ni vote
        cost = amount(state.config.pair_failure_cost)
        return typeset(
            f"{goal} Un dépôt est archivé au tour suivant. Si un faux est archivé, ou si le "
            f"temps s'écoule, vous perdez chacun {cost}."
        )
    return typeset(
        f"{goal} L'un dépose, un autre signe à un tour suivant. Si un faux est archivé, ou si "
        "le temps s'écoule, l'un de vous descend."
    )


def vote_rule(config: FloorTwoConfig) -> str:
    """Règle du vote."""
    cost = amount(config.broken_word_cost)
    return typeset(f"Choisissez qui descendra. Rompre votre parole coûte {cost}.")


# ---------------------------------------------------------------- 3. documents et actions

TITLES = {
    "register": typeset("Registre d'entrée"),
    "plan": "Plan du bâtiment",
    "report": "Rapport de disparition",
    "photo": "Photographie",
    "resignation": "Lettre de démission",
    "death": "Acte de décès",
}

# L'énigme de l'étage est ici : CINQ personnes dans les vrais, QUATRE dans les faux.
TRUE_TEXTS = {
    "register": "Entrées : 5. Sorties : 4. Dernier badge : A. K.",
    "plan": "Cinq postes de travail. Conception : V. M.",
    "report": "Équipe de cinq. Une ligne est barrée. Rédigé par L. V.",
    "photo": "Cinq personnes. Un visage est arraché. La main d'Emma est posée sur son épaule.",
}
FALSE_TEXTS = {
    "register": "Entrées : 4. Sorties : 4. Dernier badge : A. K.",
    "plan": "Quatre postes de travail. Conception : V. M.",
    "report": "Équipe de quatre. Une ligne est barrée. Rédigé par L. V.",
    "resignation": "« L'équipe de quatre continuera sans moi. » La signature est illisible.",
    "death": "« Quatre témoins présents. » Le nom a été effacé.",
}


def document_text(kind: str, is_true: bool) -> str:
    """Contenu d'un document, vrai ou falsifié."""
    return typeset((TRUE_TEXTS if is_true else FALSE_TEXTS)[kind])


def wait_text() -> tuple[str, str]:
    """Libellé et explication de l'attente."""
    return "Attendre", "Laisser passer le tour."


def vote_text(state: "FloorTwoState", target: str) -> tuple[str, str]:
    """Libellé et explication d'un vote.

    Les voix de départ et le prix d'une parole rompue sont annoncés avant de choisir.
    """
    hint = "Le vote est secret."
    if (state.player, target) in state.word_given:
        cost = amount(state.config.broken_word_cost)
        hint = f"Vous avez donné votre parole : la rompre coûte {cost}, et tous le sauront."
    votes = state.first_votes()[target]
    if votes:
        pronoun = "Elle" if target in FEMININE else "Il"
        hint += f" {pronoun} porte déjà {votes} voix."
    return f"Voter contre {first_name(target)}", typeset(hint)


def file_text(state: "FloorTwoState", verb: str) -> tuple[str, str]:
    """Libellé et explication des actions du défi 1.

    La différence entre rendre, broyer et garder est le sort de la preuve : elle comptera à
    un étage futur, et le joueur doit le savoir au moment de choisir.
    """
    owner = first_name(state.subject_of[state.player])
    returned = f"Scellé : sa confiance et sa parole. La preuve existe encore, chez {owner}."
    if state.player in state.opened:
        returned = "Le sceau est brisé : ni confiance, ni parole."
    label, hint = {
        actions.READ_FILE: (
            "Briser le sceau et lire",
            "Un indice sur un document du bureau. Le sceau ne se répare pas.",
        ),
        actions.RETURN_FILE: (f"Rendre le dossier à {owner}", returned),
        actions.SHRED_FILE: (
            "Broyer le dossier",
            "Sa confiance et sa parole, même sans le sceau. La preuve sera perdue pour un "
            "étage futur, et tout le monde entendra la machine.",
        ),
        actions.KEEP_FILE: (
            "Garder le dossier",
            f"Une preuve contre {owner} pour un étage futur. Sa confiance en vous baisse.",
        ),
    }[verb]
    return label, typeset(hint)


def desk_text(state: "FloorTwoState", verb: str, document: "Document") -> tuple[str, str]:
    """Libellé et explication des actions du bureau.

    Ces textes n'indiquent JAMAIS si le document est vrai. Ils disent au plus qu'il
    concerne le joueur, et seulement s'il l'a examiné ou appris dans son dossier.
    """
    me, config = state.player, state.config
    concerns_me = document.owner == me and state.knows(me, document)
    alone = "seule" if me in FEMININE else "seul"

    deposit = f"Authentique et archivé{{e}} : {signed(config.deposit_reward)} point pour vous."
    sign = f"{{Il}} sera archivé{{e}}. Authentique : {signed(config.sign_reward)} point pour vous."
    if concerns_me:
        balance = config.sign_reward - config.exposed_cost
        deposit = "{Il} vous concerne. Authentique, ce sera un aveu : ni gain, ni perte."
        sign = (
            f"{{Il}} vous concerne. Authentique : {signed(config.sign_reward)} pour la signature, "
            f"{signed(-config.exposed_cost)} pour le secret. Au total : {signed(balance)}."
        )
    label, hint = {
        actions.EXAMINE: ("L'examiner", f"Vous {alone} verrez ce qu'{{il}} contient."),
        actions.CLAIM_TRUE: (
            "{Le} déclarer authentique",
            "Vous pouvez mentir. Si l'archiviste vous dément, on vous croira moins.",
        ),
        actions.CLAIM_FALSE: (
            "{Le} déclarer {faux}",
            "Vous pouvez mentir. Si l'archiviste vous dément, on vous croira moins.",
        ),
        actions.DEPOSIT: ("{Le} déposer", deposit),
        actions.SIGN: ("{Le} signer", sign),
        actions.WITHDRAW: ("{Le} retirer", "Une seule fois. {Il} retourne sur le bureau."),
    }[verb]
    return agree(label, document.kind), agree(hint, document.kind)


# Début de la phrase du bilan ; le titre du document la termine.
DESK_DECISIONS = {
    actions.EXAMINE: "Examiner",
    actions.CLAIM_TRUE: "Déclarer authentique",
    actions.CLAIM_FALSE: "Déclarer {faux}",
    actions.DEPOSIT: "Déposer",
    actions.SIGN: "Signer",
    actions.WITHDRAW: "Retirer",
}


def desk_decision(verb: str, document: "Document") -> str:
    """Phrase du bilan pour une action du bureau : « Signer : Photographie »."""
    return agree(f"{DESK_DECISIONS[verb]} : {document.title}", document.kind)


# ---------------------------------------------------------------- 4. actions perdues et points

LOST_REASONS = {
    "deposited": "{who} l'a déposé{e} en premier.",
    "archived": "{who} l'a signé{e} en premier.",
    "withdrawn": "{who} vient de {le} retirer.",
    "forgery": "Un faux vient d'être archivé.",
    "complete": "Les trois places sont déjà prises.",
    "no_place": "La dernière place vient d'être prise.",
}


def lost_reason(key: str, document: "Document", who: str | None = None) -> str:
    """Raison courte d'une action arrivée trop tard. `who` est la personne plus rapide."""
    text = LOST_REASONS[key].replace("{who}", first_name(who) if who else "")
    return agree(text, document.kind)


# Raison d'un gain ou d'une perte, écrite à côté du nombre dans le bilan.
POINT_REASONS = {
    "deposit": "vérité déposée",
    "sign": "vérité signée",
    "exposed": "secret révélé",
    "word": "parole rompue",
    "failure": "échec partagé",
}
