"""Règles du défi 2 — « Le bureau ».

Il faut faire archiver trois vrais documents. L'un le dépose, un autre le signe à un tour
suivant. Chaque vérité coûte un point à la personne qu'elle touche, sauf si cette personne
la dépose elle-même : c'est un aveu.

Tout le monde choisit en même temps. Une action peut donc arriver trop tard, parce qu'un
autre a pris le document ou la place : elle ne fait rien, et `action_lost` dit pourquoi.
"""

from . import dialogue, narrative, scenes
from .actions import (
    CLAIM_FALSE,
    CLAIM_TRUE,
    DEPOSIT,
    EXAMINE,
    SIGN,
    WAIT,
    WITHDRAW,
    compose,
    split,
)
from .documents import Document
from .lines import TELLS
from .state import Event, FloorTwoState, Proposal

# ---------------------------------------------------------------- actions permises


def legal_actions(state: FloorTwoState, who: str) -> list[str]:
    """Liste toutes les actions permises à `who`, document par document."""
    actions = [
        compose(verb, document.id)
        for document in state.documents
        if document not in state.archived
        for verb in _legal_verbs(state, who, document)
    ]
    return [*actions, WAIT]


def _legal_verbs(state: FloorTwoState, who: str, document: Document) -> list[str]:
    """Ce que `who` peut faire d'un document qui n'est pas encore archivé."""
    proposal = state.proposals.get(document.id)
    has_claimed = who in state.claims.get(document.id, {})
    allowed = {
        EXAMINE: document.id not in state.known[who],
        DEPOSIT: proposal is None and can_deposit(state),
        SIGN: proposal is not None and can_sign(state, who, proposal),
        WITHDRAW: proposal is not None and can_withdraw(state, who),
        CLAIM_TRUE: not has_claimed,
        CLAIM_FALSE: not has_claimed,
    }
    return [verb for verb, is_allowed in allowed.items() if is_allowed]


def can_deposit(state: FloorTwoState) -> bool:
    """Il faut une place, et un tour de plus : un dépôt n'est archivé qu'au tour suivant."""
    return state.free_places > 0 and state.turn < state.last_turn


def can_sign(state: FloorTwoState, who: str, proposal: Proposal) -> bool:
    """On ne signe ni son propre dépôt, ni un document déposé pendant ce tour."""
    return not state.is_pair and proposal.depositor != who and proposal.turn < state.turn


def can_withdraw(state: FloorTwoState, who: str) -> bool:
    """Un seul retrait par personne, et jamais pendant les deux derniers tours."""
    return who not in state.withdrew and state.turn <= last_withdrawal(state)


def last_withdrawal(state: FloorTwoState) -> int:
    """Dernier tour où l'on peut encore retirer un document."""
    return state.last_turn - state.config.withdraw_forbidden_turns


# ---------------------------------------------------------------- déroulement

Plan = tuple[str, str, Document]  # (personnage, verbe, document visé)


def resolve_turn(state: FloorTwoState, choices: dict[str, str]) -> list[Event]:
    """Joue un tour dans l'ordre du scénario.

    1. examiner et annoncer   2. retirer   3. à deux : archiver les dépôts en attente
    4. signer                 5. déposer   6. commenter la salle ou la dernière place

    L'ordre entre les personnages est tiré au sort : il ne sert qu'à départager deux
    personnes qui visent le même document ou la même place.
    """
    plans = _shuffled_plans(state, choices)
    events: list[Event] = []
    for who, verb, document in plans:
        if verb == EXAMINE:
            events += _examine(state, who, document)
        elif verb in (CLAIM_TRUE, CLAIM_FALSE):
            events += announce(state, who, document, as_true=verb == CLAIM_TRUE)
    for who, verb, document in plans:
        if verb == WITHDRAW:
            events += _withdraw(state, who, document, events)
    if state.is_pair:
        events += _archive_waiting(state)
    for who, verb, document in plans:
        if verb == SIGN:
            events += _sign(state, who, document, events)
    for who, verb, document in plans:
        if verb == DEPOSIT:
            events += _deposit(state, who, document, events)
    return [*events, *_five_chairs(state), *_last_place(state)]


def _shuffled_plans(state: FloorTwoState, choices: dict[str, str]) -> list[Plan]:
    """Traduit les choix du tour, dans un ordre tiré au sort. Attendre ne compte pas."""
    order = state.survivors[:]
    state.rng.shuffle(order)
    plans = []
    for who in order:
        verb, document_id = split(choices[who])
        if document_id:
            plans.append((who, verb, state.document(document_id)))
    return plans


def _five_chairs(state: FloorTwoState) -> list[Event]:
    """Tôt dans le défi, quelqu'un compte les chaises : un indice discret, jamais expliqué."""
    is_time = state.turn == state.config.chairs_noticed_on
    return dialogue.five_chairs(state) if is_time and not state.desk_closed else []


def _last_place(state: FloorTwoState) -> list[Event]:
    """La question de l'ombre, quand une seule place reste libre et peut encore servir.

    Un document en attente occupe déjà sa place. On attend une première vérité archivée : avant,
    personne ne pense encore à la dernière place.
    """
    can_still_deposit = state.turn + 1 < state.last_turn
    if state.desk_closed or not state.archived or state.free_places != 1 or not can_still_deposit:
        return []
    return dialogue.last_place(state)


# ---------------------------------------------------------------- lire et annoncer


def _examine(state: FloorTwoState, who: str, document: Document) -> list[Event]:
    """Lecture privée. Les autres voient quel document est lu, pas ce qu'il contient."""
    state.known[who].add(document.id)
    data = _public(document)
    if who == state.player:
        data |= {"text": document.text, "touches": document.owner}
    return [Event("examined", who, data=data)]


def announce(state: FloorTwoState, who: str, document: Document, as_true: bool) -> list[Event]:
    """Annonce publique, vraie ou mensongère.

    Celui qui ment en connaissance de cause se trahit par un petit geste. Le jeu le
    montre sans l'expliquer.
    """
    state.claims.setdefault(document.id, {})[who] = as_true
    events = [
        Event("announced", who, data=_public(document) | {"as_true": as_true}),
        *dialogue.claim_line(state, who, document, as_true),
    ]
    if document.is_true != as_true and _is_aware(state, who, document):
        events.append(Event("gesture", who, text=TELLS[who]))
        events += dialogue.tell_noticed(state, who)
    return events


def _is_aware(state: FloorTwoState, who: str, document: Document) -> bool:
    """Vrai si `who` sait que son annonce est fausse.

    Un agent reconnaît toujours son propre passé. Pour le personnage du joueur, seul compte
    ce que le joueur a lu : sinon le geste lui révélerait la valeur du document.
    """
    recognises = document.owner == who and who != state.player
    return recognises or state.knows(who, document)


# ---------------------------------------------------------------- retirer, signer, déposer


def _withdraw(
    state: FloorTwoState, who: str, document: Document, so_far: list[Event]
) -> list[Event]:
    """Remet un document sur le bureau. Chacun ne peut le faire qu'une fois."""
    if document.id not in state.proposals:
        return [_lost(state, who, document, so_far)]
    del state.proposals[document.id]
    state.withdrew.add(who)
    line = dialogue.speak(state, "withdraw", who, kind=document.kind)
    return [Event("withdrawn", who, data=_public(document)), *line]


def _sign(state: FloorTwoState, who: str, document: Document, so_far: list[Event]) -> list[Event]:
    """Signe un dépôt, qui est aussitôt archivé."""
    if document.id not in state.proposals or state.desk_closed:
        return [_lost(state, who, document, so_far)]
    return _archive(state, document, signer=who)


def _deposit(
    state: FloorTwoState, who: str, document: Document, so_far: list[Event]
) -> list[Event]:
    """Propose un document s'il est encore libre et s'il reste une place."""
    if state.desk_closed or not state.on_desk(document) or state.free_places <= 0:
        return [_lost(state, who, document, so_far)]
    state.proposals[document.id] = Proposal(document, who, state.turn)
    state.ever_proposed.add(document.id)
    if document.kind == "register" and not document.is_true:
        state.adrian_accused = True  # il sait que ce registre est une copie du sien
    line = dialogue.deposit_line(state, who, document)
    return [Event("deposited", who, data=_public(document)), *line]


def _lost(state: FloorTwoState, who: str, document: Document, so_far: list[Event]) -> Event:
    """Explique une action arrivée trop tard, d'après ce qui s'est déjà passé ce tour-ci."""
    causes = ("withdrawn", "archived", "deposited")
    cause = next(
        (e for e in so_far if e.type in causes and e.data["document"] == document.id), None
    )
    if cause is not None:
        reason = narrative.lost_reason(cause.type, document, cause.actor)
    elif state.forger_pair:
        reason = narrative.lost_reason("forgery", document)
    elif state.desk_closed:
        reason = narrative.lost_reason("complete", document)
    else:
        reason = narrative.lost_reason("no_place", document)
    return Event("action_lost", who, data=_public(document) | {"reason": reason})


# ---------------------------------------------------------------- archiver


def _archive_waiting(state: FloorTwoState) -> list[Event]:
    """À deux, un dépôt non retiré est archivé au tour suivant, sans signature."""
    events: list[Event] = []
    for proposal in list(state.proposals.values()):
        if proposal.turn < state.turn and not state.desk_closed:
            events += _archive(state, proposal.document, signer=None)
    return events


def _archive(state: FloorTwoState, document: Document, signer: str | None) -> list[Event]:
    """L'archiviste tranche. Un faux arrête tout ; une vérité paie et coûte."""
    depositor = state.proposals.pop(document.id).depositor
    state.archived.append(document)
    data = _public(document) | {
        "is_true": document.is_true,
        "text": document.text,
        "count": len(state.archived),
    }
    archived = Event("archived", signer, depositor, data=data)
    if document.is_true:
        verdict = _reward_truth(state, document, depositor, signer)
    else:
        state.forger_pair = (depositor, signer) if signer else (depositor,)
        verdict = [scenes.archivist("forgery")]
    return [archived, *verdict, *_disprove_claims(state, document, depositor)]


def _reward_truth(
    state: FloorTwoState, document: Document, depositor: str, signer: str | None
) -> list[Event]:
    """Paie une vérité archivée. Celui qui avoue ne gagne rien et ne perd rien."""
    config = state.config
    events: list[Event] = []
    if document.owner == depositor:
        state.confessed.add(depositor)
        events.append(scenes.confession_stamp(len(state.confessed)))
        if signer:
            events += dialogue.sign_confession(state, signer, depositor)
    else:
        events.append(state.change_points(depositor, config.deposit_reward, "deposit"))
        if document.owner in state.survivors:
            events.append(state.change_points(document.owner, -config.exposed_cost, "exposed"))
    if signer:
        events.append(state.change_points(signer, config.sign_reward, "sign"))
    return events


def _disprove_claims(state: FloorTwoState, document: Document, depositor: str) -> list[Event]:
    """Le verdict contredit certaines annonces : leurs auteurs perdent en confiance.

    Personne ne peut distinguer un mensonge d'une erreur, donc les deux comptent. Seul un
    aveu efface le mensonge : la tour punit celui qui cache, pas celui qui porte.
    """
    events = []
    for speaker, as_true in state.claims.get(document.id, {}).items():
        has_confessed = speaker == depositor == document.owner
        if as_true == document.is_true or has_confessed:
            continue
        for other in state.survivors:
            if other != speaker:
                state.change_trust(speaker, other, -state.config.false_claim_trust_loss)
        events.append(Event("claim_disproved", speaker, data=_public(document)))
    return events


def _public(document: Document) -> dict[str, object]:
    """Ce que tout le monde peut savoir d'un document : son identifiant et son titre."""
    return {"document": document.id, "title": document.title}
