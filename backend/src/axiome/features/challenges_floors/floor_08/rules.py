"""F08 : autorisations sur l'état initial, résolution complète puis clôture."""

from . import actions, narrative
from .content import BY_OWNER, BY_STATION, CONTENT_VERSION, DOSSIERS
from .state import Event, FloorEightState, Heard, Phase, Publication


def can_read(state: FloorEightState, reader: str, owner: str) -> bool:
    if owner not in BY_OWNER:
        return False
    if owner in state.publications:
        return True
    return not state.members[owner].eliminated and (
        reader == owner or reader in state.access_grants.get(owner, set())
    )


def legal_actions(state: FloorEightState, who: str) -> list[str]:
    if state.phase is Phase.FINISHED or who not in state.survivors:
        return []
    legal = [actions.WAIT]
    legal += [actions.make(actions.ACTIVATE, d.station_id) for d in DOSSIERS
              if d.station_id not in state.activated_station_ids]
    legal += [actions.make(actions.READ, d.owner) for d in DOSSIERS
              if can_read(state, who, d.owner) and d.owner not in state.read_log.get(who, set())]
    if who not in state.publications:
        legal += [actions.make(actions.GRANT, target) for target in state.survivors
                  if target != who and target not in state.access_grants.get(who, set())]
        if who in state.read_log.get(who, set()):
            legal.append(actions.make(actions.PUBLISH, who))
    return legal


def resolve_turn(state: FloorEightState, choices: dict[str, str]) -> list[Heard]:
    # Toutes les validations précèdent la première mutation. Un grant ne valide pas une lecture
    # soumise simultanément, et une lecture ne valide pas une publication de ce même tour.
    accepted = {who: choice if choice in legal_actions(state, who) else actions.WAIT
                for who, choice in choices.items() if who in state.survivors}
    heard = []
    audience = tuple(state.survivors)
    for who in state.survivors:
        choice = accepted.get(who, actions.WAIT)
        if choice == actions.WAIT:
            continue
        kind, key = choice.split(":")
        if kind == actions.ACTIVATE:
            if key in state.activated_station_ids:
                continue
            state.activated_station_ids.add(key)
            heard.append(Heard(Event(
                "station_activated", who, text=narrative.fragment(BY_STATION[key]),
                data={"station_id": key},
            )))
        elif kind == actions.READ:
            state.read_log.setdefault(who, set()).add(key)
            heard.append(Heard(Event("file_read", who, text=narrative.read_notice()),
                               frozenset({who})))
        elif kind == actions.GRANT:
            state.access_grants.setdefault(who, set()).add(key)
            heard.append(Heard(Event("file_access_granted", who, key,
                                     text=narrative.granted(who, key)), frozenset({who, key})))
        elif kind == actions.PUBLISH:
            state.publications[key] = Publication(key, CONTENT_VERSION, state.turn, audience)
            # Même le corps public est rendu par projection : aucun corps de dossier ne rejoint
            # le journal d'animations/sessionStorage. L'événement annonce seulement la publication.
            heard.append(Heard(Event("file_published", who, text=narrative.published(who)),
                               frozenset(audience)))
    return heard


def end_of_turn(state: FloorEightState) -> list[Heard]:
    if state.resolved:
        return []
    state.success = len(state.activated_station_ids) >= state.config.required_activations
    if not state.success and state.turn < state.config.max_turns:
        state.turn += 1
        return [Heard(Event("turn_started", data={"turn": state.turn}))]
    state.resolved = True
    state.phase = Phase.FINISHED
    heard = []
    if not state.success:
        state.emergency_exit = True
        heard.append(Heard(Event("timeout", text=narrative.timeout(state))))
        for who in state.survivors:
            member = state.members[who]
            member.integrity = max(0, member.integrity - state.config.timeout_integrity_loss)
            heard.append(Heard(Event("integrity_lost", who,
                                     data={"amount": state.config.timeout_integrity_loss})))
            if member.integrity == 0:
                member.eliminated = True
                state.eliminated_here.append(who)
                heard.append(Heard(Event("eliminated", who, text=narrative.eliminated(who))))
    heard.append(Heard(Event("doors_open", text=narrative.exit_text(state))))
    return heard
