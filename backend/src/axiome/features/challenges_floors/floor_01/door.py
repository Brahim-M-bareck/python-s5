"""Règles du défi 2 — « La porte ».

La porte ne reste ouverte que si quelqu'un tient le levier de la salle. Celui qui sauve
les autres reste donc dehors, sauf si l'un d'eux revient tenir le levier du seuil.

Idée cachée du scénario : la tour ne punit pas celui qui PORTE le fragment N, seulement
celui qui le CACHE.
"""

from . import narrative
from .actions import (
    HOLD,
    INSERT,
    INSPECT,
    INSPECT_LEVER,
    KEEP_HOLDING,
    PASS_PROMISE,
    PASSES,
    RELEASE,
    RETURN,
    STAY,
    WAIT,
)
from .state import CHARACTERS, Event, FloorState, Fragment, Phase

# ---------------------------------------------------------------- actions permises


def legal_actions(state: FloorState, who: str) -> list[str]:
    """Liste les actions permises à `who` selon la phase et sa position."""
    is_outside = who in state.outside

    if state.phase is Phase.LAST_CALL:
        return [WAIT] if is_outside else [RETURN, STAY]
    if state.phase is Phase.DARK:
        return [RELEASE, KEEP_HOLDING] if is_outside else [RETURN, STAY]
    if not is_outside:
        return _inside_actions(state, who)
    if who == state.holder:
        return [HOLD]  # le porteur garde le levier jusqu'à rester le dernier dehors

    actions = []
    if can_insert(state, who):
        if who not in state.known_fragments:
            actions.append(INSPECT)
        actions.append(INSERT)
    if state.door_usable:
        if state.holder is None:
            actions.append(HOLD)
        if len(state.outside) > 1:
            actions += PASSES
    return [*actions, WAIT]


def _inside_actions(state: FloorState, who: str) -> list[str]:
    """Actions d'un personnage à l'abri : examiner le levier, revenir ou attendre."""
    actions = []
    if len(state.outside) == 1:  # la lumière est revenue, le porteur attend toujours
        actions.append(RETURN)
    if who not in state.lever_known:
        actions.append(INSPECT_LEVER)
    return [*actions, WAIT]


def can_insert(state: FloorState, who: str) -> bool:
    """Vrai si `who` possède un fragment qu'il n'a pas encore présenté à la serrure."""
    fragment = state.fragments[who]
    if fragment is None or who not in state.outside:
        return False
    return not (fragment is Fragment.N and state.n_shown)


def return_price(state: FloorState, who: str) -> int:
    """Prix pour revenir : gratuit pour le porteur de N, s'il l'a montré à tous."""
    if state.phase is Phase.LAST_CALL:
        return state.config.last_call_cost
    if who == state.n_holder and state.n_shown:
        return 0
    return state.config.return_cost


# ---------------------------------------------------------------- tours normaux


def resolve_turn(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Joue un tour, lumière allumée, dans l'ordre fixé par le scénario.

    1. examiner  2. insérer  3. revenir  4. tenir  5. passer  6. serrure du tour 3
    """
    events = _inspections(state, choices)
    events += _insertions(state, choices)

    if state.door_usable:
        if len(state.outside) == 1:
            events += _retake_lever(state)
            events += _returns(state, choices)
            if state.returners:
                events += _rescue_holder(state)
        else:
            events += _take_lever(state, choices)
            events += _let_one_pass(state, choices)

    if state.turn == state.config.hoarding_turn:
        events += _complete_lock(state)
    if state.inserted >= state.config.fragments_needed and state.door_ready_turn is None:
        state.door_ready_turn = state.turn + 1
        events.append(Event("lock_complete"))
    return events


def _inspections(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Examens privés : tout le monde voit le geste, seul l'auteur connaît le résultat."""
    events = []
    for who in CHARACTERS:
        if choices[who] == INSPECT:
            state.known_fragments.add(who)
            private = {"fragment": state.fragments[who]} if who == state.player else {}
            events.append(Event("inspected", who, data=private))
        elif choices[who] == INSPECT_LEVER:
            state.lever_known.add(who)
            text = narrative.LEVER_DISCOVERY if who == state.player else None
            events.append(Event("lever_inspected", who, text=text))
    return events


def _insertions(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Insertions publiques : un vrai fragment reste, N est refusé et revient."""
    events = []
    for who in CHARACTERS:
        if choices[who] != INSERT:
            continue
        state.known_fragments.add(who)
        if state.fragments[who] is Fragment.TRUE:
            state.fragments[who] = None
            state.inserted += 1
            events.append(Event("fragment_inserted", who, data={"inserted": state.inserted}))
            events.append(state.change_points(who, state.config.insert_reward, "insert"))
        else:
            state.n_shown = True  # montré à tous : son porteur ne cache plus rien
            events.append(Event("fragment_rejected", who))
            events += narrative.speak(state, "n_rejected", who)
    return events


def _take_lever(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Désigne le porteur. Si plusieurs se proposent, le moins riche l'emporte."""
    if state.holder is not None:
        return []
    volunteers = [who for who in state.outside if choices[who] == HOLD]
    if not volunteers:
        state.idle_turns += 1
        agents_outside = [who for who in state.outside if who != state.player]
        return narrative.impatience(state, agents_outside)
    holder = state.pick_lowest(volunteers, lambda c: state.points[c])
    state.holder = holder
    state.door_open = True
    state.idle_before_hold = state.idle_turns
    events = [Event("lever_taken", holder), *narrative.speak(state, "take_lever", holder)]
    if state.player in volunteers and holder != state.player:
        events.append(_beaten_by(state, "lever_refused", holder))
    return events


def _retake_lever(state: FloorState) -> list[Event]:
    """Après une porte refermée, le porteur resté seul reprend le levier au tour suivant."""
    if state.holder is None or state.door_open:
        return []
    state.door_open = True
    return [Event("lever_retaken", state.holder)]


def _let_one_pass(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Laisse passer une seule personne : la moins riche de celles qui le veulent.

    Le joueur qui n'a pas pu passer en apprend toujours la raison.
    """
    player_wants = choices[state.player] in PASSES
    if state.holder is None:
        if player_wants:
            return [Event("pass_refused", state.player, data={"reason": "nobody_holds"})]
        return []
    candidates = [c for c in state.outside if c != state.holder and choices[c] in PASSES]
    if not candidates:
        return []
    who = state.pick_lowest(candidates, lambda c: state.points[c])
    promised = choices[who] == PASS_PROMISE
    refusal = []
    if player_wants and who != state.player:
        refusal = [_beaten_by(state, "pass_refused", who)]
    state.outside.remove(who)
    state.promises[who] = promised

    events = [Event("passed", who, data={"promised": promised})]
    events += narrative.speak(state, "promise" if promised else "pass_silent", who)
    if not state.holder_rewarded:
        state.holder_rewarded = True
        events.append(state.change_points(state.holder, state.config.holder_reward, "holder"))
    return events + refusal


def _beaten_by(state: FloorState, event_type: str, winner: str) -> Event:
    """Explique au joueur pourquoi `winner` est servi avant lui : moins de points, ou le sort."""
    tie = state.points[winner] == state.points[state.player]
    return Event(event_type, state.player, winner, data={"reason": "tie" if tie else "poorer"})


def _complete_lock(state: FloorState) -> list[Event]:
    """Fin du tour 3 : la serrure se complète et celui qui cache un fragment paie.

    N montré à tous ne coûte rien : c'est toute la différence entre porter et cacher.
    """
    events = []
    for who in CHARACTERS:
        if can_insert(state, who):
            events.append(Event("fragment_hidden", who))
            events.append(state.change_points(who, -state.config.hiding_cost, "hiding"))
            state.known_fragments.add(who)
            if state.fragments[who] is Fragment.TRUE:
                state.fragments[who] = None
    state.inserted = state.config.fragments_needed
    return events


# ---------------------------------------------------------------- noir et sauvetage


def should_go_dark(state: FloorState) -> bool:
    """Vrai quand le porteur se retrouve seul, si la lanterne ne s'est pas déjà éteinte."""
    alone = len(state.outside) == 1 and state.phase is Phase.DOOR
    return alone and state.door_usable and not state.already_dark


def resolve_dark_turn(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Le tour dans le noir : lâcher ou tenir, sans savoir si quelqu'un est revenu.

    Lâcher  : sauvé si quelqu'un est revenu, sinon la porte se ferme et coûte un point.
    Tenir   : la lumière revient, mais TOUTE personne revenue repart et perd son point.
              Sans cette règle, ne jamais faire confiance serait toujours le meilleur choix.
    """
    holder = state.outside[0]
    return_events = _returns(state, choices)
    someone_came = bool(state.returners)

    if choices[holder] == RELEASE:
        events = [Event("lever_released", holder)]
        if someone_came:
            return events + return_events + _rescue_holder(state)
        state.door_open = False
        events.append(Event("door_shut", holder))
        events.append(state.change_points(holder, -state.config.shut_cost, "door_shut"))
        return [*events, Event("light_back")]

    events = [Event("lever_kept", holder), Event("light_back"), *return_events]
    if not someone_came:
        return [*events, Event("nobody_came", holder)]
    events += [Event("returner_refused", who, holder) for who in _in_order(state.returners)]
    state.refused |= state.returners
    state.returners.clear()
    return events


def resolve_last_call(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Dernier appel : chacun choisit devant tous de revenir ou de rester."""
    events = _returns(state, choices)
    for who in state.inside:
        if who not in state.returners:
            events.append(Event("stayed", who))
    if state.returners:
        events += _rescue_holder(state)
    return events


def _returns(state: FloorState, choices: dict[str, str]) -> list[Event]:
    """Fait revenir les volontaires. Chacun paie, même si un seul suffisait."""
    events: list[Event] = []
    if len(state.outside) != 1:
        return events
    holder = state.outside[0]
    for who in state.inside:
        if choices[who] != RETURN:
            continue
        price = return_price(state, who)
        with_n = who == state.n_holder and price == 0
        state.returners.add(who)
        state.came_back.add(who)
        events.append(Event("came_back", who, holder, data={"with_n": with_n}))
        if price:
            events.append(state.change_points(who, -price, "return"))
        events += narrative.speak(state, "come_back", who, target=holder)
    return events


def _rescue_holder(state: FloorState) -> list[Event]:
    """Le levier du seuil est tenu : le porteur traverse et l'étage est réussi."""
    holder = state.outside.pop()
    state.success = True
    state.door_open = False  # la porte retombe derrière lui
    return [Event("holder_saved", holder, data={"by": _in_order(state.returners)})]


def _in_order(people: set[str]) -> list[str]:
    """Range un ensemble dans l'ordre fixe des personnages : le récit reste reproductible."""
    return [who for who in CHARACTERS if who in people]


# ---------------------------------------------------------------- conséquences


def settle(state: FloorState) -> list[Event]:
    """Applique la fin de l'étage : promesses, puis descente si personne n'a été sauvé."""
    events: list[Event] = []
    # On ne juge les promesses que si les trois autres étaient passés : tant que deux
    # personnes restent dehors, « Revenir » n'est jamais proposé, donc personne n'a trahi.
    everyone_else_passed = len(state.promises) == len(CHARACTERS) - 1
    if state.holder is not None and everyone_else_passed:
        events += _settle_promises(state, state.holder)
    if not state.success:
        events += _lower_the_poorest(state)
    return events


def _settle_promises(state: FloorState, holder: str) -> list[Event]:
    """Retient qui a abandonné le porteur ; ces traces serviront aux étages suivants.

    Une main refusée dans le noir compte comme une promesse tenue. Rompre sa promesse ne
    coûte un point de plus que si le porteur est réellement tombé.
    """
    failed = not state.success
    events = []
    for who, promised in state.promises.items():
        if not promised:
            continue
        if who in state.came_back:
            state.promises_kept.append(who)
            events.append(Event("promise_kept", who, holder))
            continue
        state.promises_broken.append(who)
        state.left_behind.add((who, holder))
        events.append(Event("promise_broken", who, holder))
        if failed:
            cost = state.config.broken_promise_cost
            events.append(state.change_points(who, -cost, "broken_promise"))

    # Personne n'avait rien promis et le porteur est tombé : le silence ne protège pas,
    # tous ceux qui ne sont jamais revenus l'ont abandonné.
    if failed and not any(state.promises.values()):
        state.left_behind |= {(who, holder) for who in state.promises if who not in state.came_back}
    return events


def _lower_the_poorest(state: FloorState) -> list[Event]:
    """La vitre descend avec le moins riche, puis le moins aimé, de ceux restés dehors."""
    state.success = False
    state.door_open = False
    gone = state.pick_lowest(state.outside, lambda c: state.points[c], state.total_trust)
    state.eliminated = gone
    survivors = [who for who in CHARACTERS if who != gone]
    cost = state.config.failure_cost
    return [
        Event("eliminated", gone),
        *[state.change_points(who, -cost, "failure") for who in survivors],
    ]
