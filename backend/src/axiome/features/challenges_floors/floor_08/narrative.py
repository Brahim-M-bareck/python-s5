"""FR : intro, station_activated, file_read, file_access_granted, file_published,
timeout, eliminated, doors_open. Aucun corps de dossier dans les événements ou les options.
"""

from ..common.characters import first_name
from ..common.text import tr
from . import actions
from .content import BY_STATION, Dossier
from .state import Event, FloorEightState

OPENING = "La Vérité. « Le système ne mesurait pas votre vitesse, mais vos choix. »"
RULE = "Activer {count} stations distinctes ouvre la sortie. Les dossiers restent privés."
STAKES = "Après {turns} tours sans réussite, chaque survivant perd {loss} d'intégrité."
PRIVACY = (
    "Lire ne publie rien. Autoriser donne seulement le droit de lire. Seul le propriétaire "
    "peut publier son dossier après lecture."
)
ACTIVATE = "Activer la station de {name}"
ACTIVATE_HINT = "Rendre son fragment narratif public, sans ouvrir son dossier."
READ = "Lire le dossier de {name}"
READ_HINT = "Consulter ce dossier dans votre espace de lecture, sans le publier."
GRANT = "Autoriser {name} à lire votre dossier"
GRANT_HINT = "Accès direct et permanent ; aucune lecture ni publication automatique."
PUBLISH = "Publier votre dossier"
PUBLISH_HINT = "Rendre public votre seul dossier, déjà lu."
WAIT = "Attendre"
WAIT_HINT = "Ne rien faire ce tour-ci."
READ_NOTICE = "Le dossier est disponible dans votre espace de lecture."
GRANTED = "{name} autorise {other} à lire son dossier."
PUBLISHED = "{name} publie son dossier."
TIMEOUT = "Le temps est écoulé : chaque survivant perd {loss} d'intégrité."
ELIMINATED = "{name} quitte l'expérience : [name:il est éliminé|elle est éliminée]."
SUCCESS = "Les stations ont révélé leurs fragments. La sortie est ouverte."
RESCUE = "Après la pénalité, la sortie de secours est ouverte aux survivants."


def rule(state: FloorEightState) -> str:
    return tr(RULE, count=state.config.required_activations)


def stakes(state: FloorEightState) -> str:
    return tr(STAKES, turns=state.config.max_turns, loss=state.config.timeout_integrity_loss)


def fragment(dossier: Dossier) -> str:
    return tr(dossier.fragment)


def option_text(action: str) -> tuple[str, str]:
    if action == actions.WAIT:
        return tr(WAIT), tr(WAIT_HINT)
    kind, key = action.split(":")
    if kind == actions.ACTIVATE:
        return tr(ACTIVATE, name=first_name(BY_STATION[key].owner)), tr(ACTIVATE_HINT)
    if kind == actions.READ:
        return tr(READ, name=first_name(key)), tr(READ_HINT)
    if kind == actions.GRANT:
        return tr(GRANT, name=first_name(key)), tr(GRANT_HINT)
    return tr(PUBLISH), tr(PUBLISH_HINT)


def read_notice() -> str:
    return tr(READ_NOTICE)


def granted(owner: str, target: str) -> str:
    return tr(GRANTED, name=first_name(owner), other=first_name(target))


def published(owner: str) -> str:
    return tr(PUBLISHED, name=first_name(owner))


def timeout(state: FloorEightState) -> str:
    return tr(TIMEOUT, loss=state.config.timeout_integrity_loss)


def eliminated(who: str) -> str:
    return tr(ELIMINATED, name=first_name(who))


def exit_text(state: FloorEightState) -> str:
    return tr(SUCCESS if state.success else RESCUE)


def opening(state: FloorEightState) -> list[Event]:
    return [Event("intro", text=text)
            for text in (tr(OPENING), rule(state), stakes(state), tr(PRIVACY))]
