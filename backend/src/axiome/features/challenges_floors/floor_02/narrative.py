"""Textes affichés par l'écran à l'étage 2 : règles, documents, actions et bilan.

Les répliques des personnages sont dans `lines.py` et les scènes dans `scenes.py`. Les
nombres viennent de `config.py` : changer un prix change aussi la phrase.

    1. souvenirs                3. documents et actions
    2. règles affichées         4. actions perdues et points

Les mots entre accolades, comme « {Celui} », sont expliqués dans `grammar.py`.
"""

from typing import TYPE_CHECKING

from ..common.characters import first_name
from ..common.text import amount, signed, tr, typeset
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
    goal = tr(
        "Faites archiver trois documents authentiques en {turns} tours.", turns=state.last_turn
    )
    if state.is_pair:  # ni signature ni vote
        return tr(
            "{goal} Un dépôt est archivé au tour suivant. Si un faux est archivé, ou si le "
            "temps s'écoule, vous perdez chacun {cost}.",
            goal=goal,
            cost=amount(state.config.pair_failure_cost),
        )
    return tr(
        "{goal} L'un dépose, un autre signe à un tour suivant. Si un faux est archivé, ou si "
        "le temps s'écoule, l'un de vous descend.",
        goal=goal,
    )


def vote_rule(config: FloorTwoConfig) -> str:
    """Règle du vote."""
    return tr(
        "Choisissez qui descendra. Rompre votre parole coûte {cost}.",
        cost=amount(config.broken_word_cost),
    )


# ---------------------------------------------------------------- 3. documents et actions

TITLES = {
    "register": typeset("Registre d'entrée"),
    "plan": "Plan du bâtiment",
    "report": "Rapport de disparition",
    "photo": "Photographie",
    "resignation": "Lettre de démission",
    "death": "Acte de décès",
}

COPY_TITLES = {"A": "{title} A", "B": "{title} B"}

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


def copy_title(kind: str, letter: str) -> str:
    """Titre d'un document présent en deux exemplaires, A et B."""
    return tr(COPY_TITLES[letter], title=TITLES[kind])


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
    name = first_name(target)
    hint = "Le vote est secret."
    if (state.player, target) in state.word_given:
        hint = tr(
            "Vous avez donné votre parole : la rompre coûte {cost}, et tous le sauront.",
            cost=amount(state.config.broken_word_cost),
        )
    votes = state.first_votes()[target]
    if votes:
        hint = tr(
            "{hint} [name:Il|Elle] porte déjà {votes} voix.", hint=hint, name=name, votes=votes
        )
    return tr("Voter contre {name}", name=name), typeset(hint)


def file_text(state: "FloorTwoState", verb: str) -> tuple[str, str]:
    """Libellé et explication des actions du défi 1.

    La différence entre rendre, broyer et garder est le sort de la preuve : elle comptera à
    un étage futur, et le joueur doit le savoir au moment de choisir.
    """
    owner = first_name(state.subject_of[state.player])
    returned = tr(
        "Scellé : sa confiance et sa parole. La preuve existe encore, chez {name}.", name=owner
    )
    if state.player in state.opened:
        returned = "Le sceau est brisé : ni confiance, ni parole."
    label, hint = {
        actions.READ_FILE: (
            "Briser le sceau et lire",
            "Un indice sur un document du bureau. Le sceau ne se répare pas.",
        ),
        actions.RETURN_FILE: (tr("Rendre le dossier à {name}", name=owner), returned),
        actions.SHRED_FILE: (
            "Broyer le dossier",
            "Sa confiance et sa parole, même sans le sceau. La preuve sera perdue pour un "
            "étage futur, et tout le monde entendra la machine.",
        ),
        actions.KEEP_FILE: (
            "Garder le dossier",
            tr(
                "Une preuve contre {name} pour un étage futur. Sa confiance en vous baisse.",
                name=owner,
            ),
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
    numbers = {
        "gain": signed(config.deposit_reward),
        "reward": signed(config.sign_reward),
        "loss": signed(-config.exposed_cost),
        "total": signed(config.sign_reward - config.exposed_cost),
    }

    deposit = "Authentique et archivé{e} : {gain} point pour vous."
    sign = "{Il} sera archivé{e}. Authentique : {reward} point pour vous."
    if concerns_me:
        deposit = "{Il} vous concerne. Authentique, ce sera un aveu : ni gain, ni perte."
        sign = (
            "{Il} vous concerne. Authentique : {reward} pour la signature, {loss} pour le "
            "secret. Au total : {total}."
        )
    label, hint = {
        actions.EXAMINE: ("L'examiner", "Vous [you:seul|seule] verrez ce qu'{il} contient."),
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
    return (
        agree(label, document.kind),
        agree(hint, document.kind, you=first_name(me), **numbers),
    )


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
    decision = agree(DESK_DECISIONS[verb], document.kind)
    return tr("{verb} : {title}", verb=decision, title=document.title)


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
    return agree(LOST_REASONS[key], document.kind, who=first_name(who) if who else "")


# Raison d'un gain ou d'une perte, écrite à côté du nombre dans le bilan.
POINT_REASONS = {
    "deposit": "vérité déposée",
    "sign": "vérité signée",
    "exposed": "secret révélé",
    "word": "parole rompue",
    "failure": "échec partagé",
}
