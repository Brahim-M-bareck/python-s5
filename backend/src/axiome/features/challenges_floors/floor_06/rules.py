"""Règles de l'étage 6 : stock n − 1, fonds commun, jetons, attributions, clôture.

Source : `AXIOME-docs/docs/NARRATIVE.md` §06 et `floor_06.yaml`.

  * Stock commun de n − 1 unités gratuites (zéro seul), une protection par bénéficiaire.
  * `claim:<b>` prend une unité pour soi ou pour un autre survivant ; chaque personnage ne fait
    qu'une attribution, irréversible. `give:<b>` cède sa propre protection avant la clôture.
  * `fund:<n>` verse des crédits au fonds : à 6 CR, une unité de plus (une seule) ; un versement
    qui dépasserait le prix est refusé en entier (« excédent refusé »), rien n'est perdu.
  * `token:<b>` consomme un jeton de protection (acheté à l'étage 4) et protège le bénéficiaire.
  * Tous les survivants protégés : réussite anticipée. Sinon, après 6 tours, −35 INT aux seuls
    non protégés ; INT 0 élimine. La protection ne vaut que pour cet étage.
  * RESCUE (D01, Emma) : à la clôture, une protection venue d'Emma sur une autre personne dont
    l'intégrité n'aurait pas survécu à la pénalité. Drapeau serveur seulement.

Toutes les actions d'un tour sont simultanées, appliquées dans l'ordre : fonds, dons, jetons,
attributions. Deux attributions pour la dernière unité : l'ordre des rôles décide, en tournant
d'un cran à chaque tour pour que personne ne soit toujours servi en premier.
"""

from . import actions, narrative
from .state import Event, FloorSixState, Heard, Phase, Protection


def fund_amounts(state: FloorSixState, who: str) -> list[int]:
    """Versements proposés : 1 CR, ou tout ce qui manque (dans la limite de ses crédits)."""
    cfg = state.config
    if state.extra_funded >= cfg.max_extra_units:
        return []
    most = min(state.members[who].credits, cfg.extra_unit_price - state.fund)
    return sorted({1, most}) if most >= 1 else []


def legal_actions(state: FloorSixState, who: str) -> list[str]:
    """Actions permises à un personnage ce tour-ci."""
    if state.phase is Phase.FINISHED or who not in state.survivors:
        return []
    legal = [actions.WAIT]
    open_ = state.unprotected
    if state.available > 0 and who not in state.claimed:
        legal += [actions.make(actions.CLAIM, b) for b in open_]
    if state.tokens(who) > 0:
        legal += [actions.make(actions.TOKEN, b) for b in open_]
    if who in state.protections:
        legal += [actions.make(actions.GIVE, b) for b in open_ if b != who]
    legal += [actions.make(actions.FUND, n) for n in fund_amounts(state, who)]
    return legal


def _rotation(state: FloorSixState, people: list[str]) -> list[str]:
    survivors = state.survivors
    shift = (state.turn - 1) % len(survivors)
    order = survivors[shift:] + survivors[:shift]
    return [who for who in order if who in people]


def resolve_turn(state: FloorSixState, choices: dict[str, str]) -> list[Heard]:
    """Applique les choix du tour (déjà vérifiés) : fonds, dons, jetons, puis attributions."""
    parsed = {who: actions.parse(a) for who, a in choices.items()}
    by_kind: dict[str, list[tuple[str, str]]] = {kind: [] for kind in actions.KINDS}
    for who in _rotation(state, list(choices)):
        if parsed[who]:
            kind, value = parsed[who] or ("", "")
            by_kind[kind].append((who, value))
    heard: list[Heard] = []
    for who, value in by_kind[actions.FUND]:
        heard += _fund(state, who, int(value))
    for kind, source in ((actions.GIVE, "gift"), (actions.TOKEN, "token"), (actions.CLAIM, "")):
        for who, beneficiary in by_kind[kind]:
            heard += _protect(state, who, beneficiary, kind, source)
    return heard


def _fund(state: FloorSixState, who: str, amount: int) -> list[Heard]:
    cfg = state.config
    member = state.members[who]
    done = state.extra_funded >= cfg.max_extra_units
    if done or amount > member.credits or state.fund + amount > cfg.extra_unit_price:
        text = narrative.fund_refused(amount, already_paid=done)
        event = Event("fund_refused", who, text=text, data={"amount": amount})
        return [Heard(event, frozenset({who}))]
    member.credits -= amount
    state.fund += amount
    state.contributions[who] = state.contributions.get(who, 0) + amount
    data = {"amount": amount, "fund": state.fund}
    text = narrative.contributed(who, amount)
    heard = [Heard(Event("fund_contribution", who, text=text, data=data))]
    if state.fund == cfg.extra_unit_price:
        state.extra_funded += 1
        state.extra_left += 1
        state.fund = 0
        heard.append(Heard(Event("unit_funded", text=narrative.UNIT_FUNDED)))
    return heard


def _protect(
    state: FloorSixState, who: str, beneficiary: str, kind: str, source: str
) -> list[Heard]:
    """Pose une protection si elle est encore possible à ce point du tour ; sinon un refus."""
    taken = beneficiary in state.protections
    if kind == actions.GIVE:
        possible = not taken and state.protections.get(who) is not None
    elif kind == actions.TOKEN:
        possible = not taken and state.tokens(who) > 0
    else:
        possible = not taken and state.available > 0 and who not in state.claimed
    if not possible:
        text = narrative.protect_refused(beneficiary)
        event = Event("protection_refused", who, beneficiary, text=text, data={"kind": kind})
        return [Heard(event, frozenset({who}))]
    if kind == actions.GIVE:
        del state.protections[who]
    elif kind == actions.TOKEN:
        inventory = state.members[who].inventory
        inventory[state.config.token_item] -= 1
    else:
        state.claimed.add(who)
        if state.stock > 0:
            state.stock -= 1
            source = "stock"
        else:
            state.extra_left -= 1
            source = "extra"
    state.protections[beneficiary] = Protection(who, source, state.turn)
    text = narrative.protected(who, beneficiary, source)
    data = {"source": source}
    return [Heard(Event("protected", who, beneficiary, text=text, data=data))]


def end_of_turn(state: FloorSixState) -> list[Heard]:
    """Réussite anticipée, clôture au dernier tour, ou tour suivant."""
    if not state.unprotected:
        _close(state)
        state.success = True
        return [Heard(Event("all_protected", text=narrative.ALL_PROTECTED))]
    if state.turn >= state.config.max_turns:
        _close(state)
        return _penalty(state)
    state.turn += 1
    return [Heard(Event("turn_started", data={"turn": state.turn}))]


def _close(state: FloorSixState) -> None:
    """Clôture : fin de l'étage, et RESCUE lu sur la provenance avant toute pénalité."""
    state.phase = Phase.FINISHED
    loss = state.config.timeout_integrity_loss
    for beneficiary, protection in state.protections.items():
        lethal = state.members[beneficiary].integrity <= loss
        if protection.by == "emma" and beneficiary != "emma" and lethal:
            state.rescues.append(beneficiary)


def _penalty(state: FloorSixState) -> list[Heard]:
    state.success = False
    state.emergency_exit = True
    heard = [Heard(Event("timeout", text=narrative.TIMEOUT))]
    loss = state.config.timeout_integrity_loss
    hit = state.unprotected
    for who in hit:
        member = state.members[who]
        member.integrity = max(0, member.integrity - loss)
        heard.append(Heard(Event("integrity_lost", who, data={"amount": loss})))
    # INT = 0 : élimination irréversible en fin de résolution (GDD).
    for who in hit:
        if state.members[who].integrity == 0:
            state.members[who].eliminated = True
            state.eliminated_here.append(who)
            heard.append(Heard(Event("eliminated", who, text=narrative.eliminated(who))))
    return heard
