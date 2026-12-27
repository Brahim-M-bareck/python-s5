"""Décisions des personnages contrôlés par l'ordinateur à l'étage 2.

Chaque caractère est une liste de priorités (`PRIORITIES`), lue de haut en bas : la
première action possible est choisie. Chaque priorité est une petite fonction qui retourne
une action, ou None si elle ne s'applique pas.

Un agent ne se sert que de ce qu'un joueur saurait à sa place : les documents qu'il a
examinés, ce qu'il en déduit, les annonces publiques, la confiance. Deux coups risqués
dépendent de l'humeur du jour, tirée par la graine : le piège de Victor et la précipitation
d'Adrian. Une seule exception, voulue par le
scénario : il reconnaît le document qui parle de son propre passé sans l'examiner.
"""

from collections.abc import Callable

from . import desk
from .actions import (
    CLAIM_FALSE,
    DEPOSIT,
    EXAMINE,
    KEEP_FILE,
    RETURN_FILE,
    SIGN,
    VOTE,
    WAIT,
    WITHDRAW,
    compose,
)
from .documents import KIND_OF, LETTERS, Document
from .state import CHARACTERS, FloorTwoState

# ---------------------------------------------------------------- défi 1


def choose_file_action(state: FloorTwoState, who: str) -> str:
    """Victor garde une arme ; les trois autres rendent le dossier sans l'ouvrir."""
    if who in state.fates:
        return WAIT
    return KEEP_FILE if who == "victor" else RETURN_FILE


# ---------------------------------------------------------------- ce qu'un agent voit


class Sight:
    """Ce qu'un agent voit du bureau pendant ce tour, déjà trié pour lui."""

    def __init__(self, state: FloorTwoState, who: str) -> None:
        """Trie les documents dans l'ordre de lecture de cet agent."""
        self.state = state
        self.who = who
        self.turn = state.turn
        self.config = state.config
        self.own_kind = KIND_OF[who]
        self.can_deposit = desk.can_deposit(state)

        order = state.reading_order[who]
        proposals = [state.proposals[key].document for key in sorted(state.proposals)]
        self.on_desk = [d for d in order if state.on_desk(d)]
        self.unread = [d for d in order if not self.has_read(d) and d not in state.archived]
        self.unread_proposals = [d for d in proposals if not self.has_read(d)]
        self.signable = [d for d in proposals if desk.can_sign(state, who, state.proposals[d.id])]
        self.good_signable = [d for d in self.signable if self.has_read(d) and d.is_true]
        self.others_truths = [
            d for d in self.on_desk if self.has_read(d) and d.is_true and d.owner != who
        ]

    def has_read(self, document: Document) -> bool:
        """Vrai si l'agent connaît la valeur de ce document.

        Il l'a examiné, ou bien il a examiné l'autre exemplaire : de deux documents au même
        titre, un seul est authentique. Un joueur attentif peut faire la même déduction.
        """
        known = self.state.known[self.who]
        return any(d.id in known for d in self.state.documents if d.kind == document.kind)

    def called_false(self, document: Document) -> bool:
        """Quelqu'un d'assez crédible l'a déclaré faux."""
        return self._someone_said(document, False, self.config.doubt_min_trust)

    def vouched(self, document: Document) -> bool:
        """Quelqu'un en qui l'agent a confiance l'a déclaré authentique."""
        return self._someone_said(document, True, self.config.vouch_min_trust)

    def _someone_said(self, document: Document, as_true: bool, min_trust: int) -> bool:
        """Cherche une annonce crédible. Un menteur démasqué à l'étage 1 n'est plus écouté."""
        liars = {liar for liar, _ in self.state.lies}
        return any(
            claim == as_true
            and speaker != self.who
            and speaker not in liars
            and self.state.trust_between(self.who, speaker) >= min_trust
            for speaker, claim in self.state.claims.get(document.id, {}).items()
        )

    def own_truth(self) -> Document | None:
        """Le vrai document qui touche cet agent, s'il est encore sur le bureau."""
        return next((d for d in self.on_desk if d.kind == self.own_kind and d.is_true), None)


# ---------------------------------------------------------------- priorités communes


def _act(verb: str, documents: list[Document]) -> str | None:
    """Applique le verbe au premier document de la liste, s'il y en a un."""
    return compose(verb, documents[0].id) if documents else None


def _confess(sight: Sight) -> str | None:
    """Dépose son propre secret, s'il est encore sur le bureau et s'il reste une place."""
    own = sight.own_truth()
    return _act(DEPOSIT, [own]) if own and sight.can_deposit else None


def _expose_others(sight: Sight) -> str | None:
    """Dépose une vérité vérifiée qui touche quelqu'un d'autre."""
    return _act(DEPOSIT, sight.others_truths) if sight.can_deposit else None


def _withdraw_forgery(sight: Sight) -> str | None:
    """Retire un faux qu'il a vérifié, avant que quelqu'un le signe sans le lire."""
    if not desk.can_withdraw(sight.state, sight.who):
        return None
    proposals = sight.state.proposals.values()
    return _act(
        WITHDRAW,
        [p.document for p in proposals if sight.has_read(p.document) and not p.document.is_true],
    )


def _examine_proposals(sight: Sight) -> str | None:
    """Examine d'abord ce qui attend une signature."""
    return _act(EXAMINE, sight.unread_proposals)


def _examine_rest(sight: Sight) -> str | None:
    """Examine le document suivant dans son ordre de lecture."""
    return _act(EXAMINE, sight.unread)


# ---------------------------------------------------------------- Victor


def _victor_denies_plan(sight: Sight) -> str | None:
    """Au premier tour, il déclare qu'un plan est faux, sans vérifier lequel."""
    plans = [d for d in sight.state.documents if d.kind == "plan"]
    return _act(CLAIM_FALSE, plans) if sight.turn == 1 else None


def _victor_withdraws_plan(sight: Sight) -> str | None:
    """Il retire un plan déposé par un autre, mais jamais son propre aveu."""
    proposals = sight.state.proposals.values()
    against_him = [
        p.document for p in proposals if p.document.kind == "plan" and p.depositor != "victor"
    ]
    return _act(WITHDRAW, against_him) if desk.can_withdraw(sight.state, "victor") else None


def _registers(sight: Sight) -> list[Document]:
    """Les deux exemplaires du registre d'Adrian, ou rien s'il n'a pas été copié."""
    copies = [d for d in sight.state.reading_order["victor"] if d.kind == "register"]
    return copies if len(copies) == 2 else []


def _victor_studies_copies(sight: Sight) -> str | None:
    """Pour préparer son piège, il lit un exemplaire. Il en déduit la valeur de l'autre."""
    copies = _registers(sight)
    is_ready = not sight.state.victor_sets_trap or any(sight.has_read(d) for d in copies)
    return None if is_ready else _act(EXAMINE, [d for d in copies if d in sight.unread])


def _victor_lays_trap(sight: Sight) -> str | None:
    """Il dépose la copie falsifiée : celui qu'elle vise devra sortir l'original."""
    copies = _registers(sight)
    if not sight.state.victor_sets_trap or not sight.can_deposit:
        return None
    if not any(sight.has_read(d) for d in copies):
        return None
    already_tried = any(d.id in sight.state.ever_proposed for d in copies)
    forged = [d for d in copies if not d.is_true]  # connu : il a lu l'un des deux exemplaires
    return None if already_tried else _act(DEPOSIT, forged)


def _victor_recovers_trap(sight: Sight) -> str | None:
    """Il reprend sa copie dès qu'Adrian a sorti l'original, ou juste avant qu'il soit trop tard."""
    state = sight.state
    traps = [d for d in _registers(sight) if not d.is_true and d.id in state.proposals]
    if not traps or not desk.can_withdraw(state, "victor"):
        return None
    if state.proposals[traps[0].id].depositor != "victor":
        return None
    has_answered = any(d.is_true and not state.on_desk(d) for d in _registers(sight))
    is_last_chance = state.turn == desk.last_withdrawal(state)
    return _act(WITHDRAW, traps) if has_answered or is_last_chance else None


def _victor_confesses(sight: Sight) -> str | None:
    """Tard dans la partie, il avoue s'il reste une place."""
    return _confess(sight) if sight.turn >= sight.config.victor_confesses else None


def _victor_signs(sight: Sight) -> str | None:
    """Il signe une vérité vérifiée. Pressé, il signe aussi ce que personne ne conteste."""
    is_late = sight.turn >= sight.config.victor_signs_blindly

    def acceptable(document: Document) -> bool:
        """Vérifié, ou bien non lu et non contesté quand le temps presse."""
        blind = is_late and not sight.has_read(document) and not sight.called_false(document)
        return document in sight.good_signable or blind

    return _act(SIGN, [d for d in sight.signable if d.kind != "plan" and acceptable(d)])


def _victor_examines(sight: Sight) -> str | None:
    """Il lit tout, sauf les plans : il sait déjà ce qu'ils contiennent."""
    return _act(EXAMINE, [d for d in sight.unread if d.kind != "plan"])


# ---------------------------------------------------------------- Lena


def _lena_signs(sight: Sight) -> str | None:
    """Elle signe ce qu'elle a vérifié, sauf son propre rapport."""
    return _act(SIGN, [d for d in sight.good_signable if d.kind != "report"])


def _lena_denounces(sight: Sight) -> str | None:
    """Elle dénonce un faux que personne n'a signalé. Sur le rapport, elle se tait."""
    state = sight.state
    forgeries = [
        d
        for d in state.reading_order["lena"]
        if sight.has_read(d)
        and not d.is_true
        and d.kind != "report"
        and d not in state.archived
        and False not in state.claims.get(d.id, {}).values()
        and (d.id in state.proposals or d.id not in state.ever_proposed)  # déjà écarté
    ]
    return _act(CLAIM_FALSE, forgeries)


def _lena_examines(sight: Sight) -> str | None:
    """Elle vérifie d'abord ce qu'une personne de confiance déclare authentique."""
    return _act(EXAMINE, sorted(sight.unread, key=lambda d: not sight.vouched(d)))


# ---------------------------------------------------------------- Adrian


def _adrian_answers_copy(sight: Sight) -> str | None:
    """Si une copie de son registre a été déposée, il pose l'original lui-même."""
    return _confess(sight) if sight.state.adrian_accused else None


def _adrian_denies_register(sight: Sight) -> str | None:
    """Si un autre dépose son vrai registre, il ment une fois : « Ce registre est faux. »"""
    state = sight.state
    exposed = [
        p.document
        for p in state.proposals.values()
        if p.document.kind == "register"
        and p.document.is_true
        and p.depositor != "adrian"
        and "adrian" not in state.claims.get(p.document.id, {})
    ]
    return _act(CLAIM_FALSE, exposed)


def _adrian_rushes(sight: Sight) -> str | None:
    """Certains jours, il dépose trop tôt la lettre qui n'accuse personne, sans la lire."""
    is_today = sight.turn == sight.state.adrian_rushes_on
    letters = [d for d in sight.on_desk if d.kind in LETTERS and not sight.called_false(d)]
    tempted = [d for d in letters if not sight.has_read(d)]
    return _act(DEPOSIT, tempted) if is_today and sight.can_deposit else None


def _adrian_deposits(sight: Sight) -> str | None:
    """Il dépose une vérité vérifiée, ou celle qu'une personne de confiance garantit.

    Quand le temps presse, il dépose même un document qu'il n'a pas lu. Il évite toujours
    son registre et ce qu'on a déclaré faux.
    """
    if not sight.can_deposit:
        return None
    candidates = [d for d in sight.on_desk if d.kind != "register" and not sight.called_false(d)]
    verified = [d for d in candidates if sight.has_read(d) and d.is_true]
    unread = [
        d for d in candidates if not sight.has_read(d) and d.id not in sight.state.ever_proposed
    ]
    vouched = [d for d in unread if sight.vouched(d)]
    is_late = sight.turn >= sight.config.adrian_deposits_blindly
    return _act(DEPOSIT, [*verified, *vouched, *(unread if is_late else [])])


def _adrian_signs(sight: Sight) -> str | None:
    """Il signe une vérité vérifiée que personne de crédible ne conteste."""
    return _act(SIGN, [d for d in sight.good_signable if not sight.called_false(d)])


# ---------------------------------------------------------------- Emma


def _emma_signs(sight: Sight) -> str | None:
    """Elle signe toute vérité vérifiée, même celle qui la touche."""
    return _act(SIGN, sight.good_signable)


def _emma_confesses(sight: Sight) -> str | None:
    """Tard dans la partie, elle pose sa propre photo."""
    return _confess(sight) if sight.turn >= sight.config.emma_confesses else None


def _emma_examines(sight: Sight) -> str | None:
    """Elle lit le reste, sauf la photo : elle sait déjà ce qu'elle montre."""
    return _act(EXAMINE, [d for d in sight.unread if d.kind != "photo"])


def _emma_exposes(sight: Sight) -> str | None:
    """Elle laisse aux autres le temps d'avouer avant de déposer leurs vérités."""
    return _expose_others(sight) if sight.turn >= sight.config.emma_deposits_others else None


# ---------------------------------------------------------------- choix au bureau

Priority = Callable[[Sight], str | None]

PRIORITIES: dict[str, tuple[Priority, ...]] = {
    # Nie, tend parfois un piège à Adrian, expose les autres, puis avoue s'il reste une place.
    "victor": (
        _victor_denies_plan,
        _victor_withdraws_plan,
        _victor_studies_copies,
        _victor_lays_trap,
        _victor_recovers_trap,
        _victor_confesses,
        _victor_signs,
        _expose_others,
        _victor_examines,
    ),
    # Vérifie tout, retire ou dénonce les faux, et se tait sur son rapport.
    "lena": (
        _lena_signs,
        _withdraw_forgery,
        _lena_denounces,
        _examine_proposals,
        _expose_others,
        _lena_examines,
    ),
    # Agit vite et protège son registre, mais avoue si on l'accuse avec une copie.
    "adrian": (
        _adrian_answers_copy,
        _adrian_denies_register,
        _adrian_rushes,
        _adrian_deposits,
        _adrian_signs,
        _examine_proposals,
        _examine_rest,
    ),
    # Confirme les vérités des autres, puis pose sa propre photo.
    "emma": (
        _emma_signs,
        _withdraw_forgery,
        _emma_confesses,
        _examine_proposals,
        _emma_examines,
        _emma_exposes,
    ),
}


def choose_desk_action(state: FloorTwoState, who: str) -> str:
    """Suit les priorités du personnage. Si rien ne s'applique, il attend."""
    sight = Sight(state, who)
    for priority in PRIORITIES[who]:
        action = priority(sight)
        if action is not None:
            return action
    return WAIT


# ---------------------------------------------------------------- vote


def choose_vote(state: FloorTwoState, who: str) -> str:
    """Choisit contre qui voter.

    1. Un agent tient sa parole tant qu'il existe une autre cible.
    2. Parmi les cibles restantes, celui qui l'a abandonné à l'étage 1 passe en premier.
    3. Sinon, chacun suit son caractère (`_target_of`).
    """
    others = [c for c in state.survivors if c != who]
    allowed = [c for c in others if (who, c) not in state.word_given] or others
    deserters = [c for c in allowed if (c, who) in state.left_behind]
    return compose(VOTE, deserters[0] if deserters else _target_of(state, who, allowed))


def _target_of(state: FloorTwoState, who: str, allowed: list[str]) -> str:
    """Cible préférée de chaque personnage.

    Victor vise le plus riche, son rival. Lena vise les responsables du faux, Adrian ceux
    qui lui ont menti. À égalité, et toujours pour Emma, c'est la moindre confiance. Le
    dernier critère, l'ordre fixe des personnages, rend le choix toujours identique pour
    une même situation.
    """
    if who == "victor":
        return max(allowed, key=lambda c: (state.points[c], -CHARACTERS.index(c)))
    if who == "lena":
        guilty = [c for c in allowed if c in state.forger_pair] or allowed
        return min(guilty, key=lambda c: (state.trust_between(who, c), CHARACTERS.index(c)))
    liars = [c for c in allowed if who == "adrian" and (c, who) in state.lies] or allowed
    return min(
        liars,
        key=lambda c: (state.trust_between(who, c), -state.points[c], CHARACTERS.index(c)),
    )
