"""Textes français du Tribunal. Événements : intro, evidence_presented, verdict,
eliminated, doors_open, turn_started, floor_finished. Aucun texte ne révèle le scrutin.
"""

from ..common.characters import first_name
from ..common.text import tr
from . import actions
from .state import Event, Evidence, FloorSevenState

RULE = (
    "Tours 1 à {last} : présenter une preuve connue. Tour {turn} : accuser sur preuve publique "
    "ou s'abstenir. Une voix par survivant ; la majorité absolue décide."
)
STAKES = (
    "La personne condamnée perd {integrity} d'intégrité et jusqu'à {credits} crédits. "
    "Sans majorité, aucune sanction. Les votes et leur décompte restent secrets."
)
OPENING = "Le Tribunal. « Vos actes ont laissé des traces. »"
EVIDENCE = "À l'étage 5, {name} a transmis à {victim} un faux code, refusé par la console."
PRESENT = "Présenter la preuve concernant {name}"
ACCUSE = "Accuser {name} sur cette preuve publique"
WAIT = "Attendre"
WAIT_HINT = "Ne rien faire ce tour-ci."
ABSTAIN = "S'abstenir"
ABSTAIN_HINT = "Ne désigner personne. Votre vote reste secret."
CONVICTED = "Verdict : {name} est [name:condamné|condamnée]."
NO_VERDICT = "Aucun verdict. Personne n'est condamné."
ELIMINATED = "{name} quitte l'expérience : [name:il est éliminé|elle est éliminée]."
EXIT = "Le scrutin est clos. La sortie est ouverte."


def rule(state: FloorSevenState) -> str:
    return tr(RULE, last=state.config.max_turns - 1, turn=state.config.max_turns)


def stakes(state: FloorSevenState) -> str:
    return tr(
        STAKES,
        integrity=state.config.convicted_integrity_loss,
        credits=state.config.convicted_credits_loss,
    )


def evidence_text(evidence: Evidence) -> str:
    return tr(EVIDENCE, name=first_name(evidence.target), victim=first_name(evidence.victim))


def option_text(state: FloorSevenState, action: str) -> tuple[str, str]:
    if action == actions.WAIT:
        return tr(WAIT), tr(WAIT_HINT)
    if action == actions.ABSTAIN:
        return tr(ABSTAIN), tr(ABSTAIN_HINT)
    evidence = state.evidence[action.split(":")[-1]]
    label = PRESENT if action.startswith(actions.PRESENT + ":") else ACCUSE
    return tr(label, name=first_name(evidence.target)), evidence_text(evidence)


def verdict(state: FloorSevenState) -> str:
    return tr(CONVICTED, name=first_name(state.convicted)) if state.convicted else tr(NO_VERDICT)


def eliminated(who: str) -> str:
    return tr(ELIMINATED, name=first_name(who))


def exit_text() -> str:
    return tr(EXIT)


def opening(state: FloorSevenState) -> list[Event]:
    return [
        Event("intro", text=tr(OPENING)),
        Event("intro", text=rule(state)),
        Event("intro", text=stakes(state)),
    ]
