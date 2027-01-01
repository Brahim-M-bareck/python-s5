"""F07 : preuve publique, scrutin secret, majorité absolue, pénalité individuelle."""

from collections import Counter

from . import actions, narrative
from .state import Event, FloorSevenState, Heard, Phase


def legal_actions(state: FloorSevenState, who: str) -> list[str]:
    if state.phase is Phase.FINISHED or who not in state.survivors:
        return []
    if state.ballot:
        return [actions.ABSTAIN] + [
            actions.accuse(e.target, e.id)
            for e in state.evidence.values()
            if e.id in state.public_evidence_ids and e.target in state.survivors and e.target != who
        ]
    return [actions.WAIT] + [
        actions.present(e.id)
        for e in state.evidence.values()
        if who in e.knowers and e.id not in state.public_evidence_ids
    ]


def resolve_turn(state: FloorSevenState, choices: dict[str, str]) -> list[Heard]:
    """Les choix sont validés sur le même état avant toute publication."""
    heard = []
    for who in state.survivors:
        action = choices[who]
        if state.ballot:
            vote = {"option_id": actions.ABSTAIN}
            if action.startswith(actions.ACCUSE + ":"):
                _, target, key = action.split(":")
                vote = {"option_id": actions.ACCUSE, "target_id": target, "evidence_id": key}
            state.votes[who] = vote
            # Aucun événement de vote, même privé : ni choix ni décompte vers le client.
        elif action.startswith(actions.PRESENT + ":"):
            key = action.split(":")[1]
            if key in state.public_evidence_ids:
                continue  # deux connaisseurs peuvent présenter la même preuve simultanément
            state.public_evidence_ids.add(key)
            evidence = state.evidence[key]
            heard.append(
                Heard(
                    Event(
                        "evidence_presented",
                        who,
                        evidence.target,
                        text=narrative.evidence_text(evidence),
                        data={"evidence_id": key},
                    )
                )
            )
    return heard


def end_of_turn(state: FloorSevenState) -> list[Heard]:
    if not state.ballot:
        state.turn += 1
        return [Heard(Event("turn_started", data={"turn": state.turn}))]
    survivors = state.survivors
    threshold = len(survivors) // 2 + 1
    tally = Counter(
        v["target_id"] for v in state.votes.values() if v["option_id"] == actions.ACCUSE
    )
    state.convicted = next((who for who in survivors if tally[who] >= threshold), None)
    state.resolved = True
    state.phase = Phase.FINISHED
    heard = [
        Heard(
            Event(
                "verdict",
                target=state.convicted,
                text=narrative.verdict(state),
                data={"convicted": state.convicted},
            )
        )
    ]
    if state.convicted is not None:
        who = state.convicted
        member = state.members[who]
        member.integrity = max(0, member.integrity - state.config.convicted_integrity_loss)
        member.credits -= min(state.config.convicted_credits_loss, member.credits)
        if member.integrity == 0:
            member.eliminated = True
            state.eliminated_here.append(who)
            heard.append(Heard(Event("eliminated", who, text=narrative.eliminated(who))))
    heard.append(Heard(Event("doors_open", text=narrative.exit_text())))
    return heard
