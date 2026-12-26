"""Décisions des personnages contrôlés par l'ordinateur.

Chaque caractère du scénario devient quelques règles simples et déterministes : pas de
hasard, pas d'appel à un modèle de langage. Un agent propose une action, le moteur
vérifie toujours qu'elle est permise.

Important : un agent ne lit jamais ce que son personnage ne peut pas savoir (la nature
d'un fragment qu'il n'a pas examiné, un mensonge non prouvé, le choix en cours du joueur).
"""

from . import actions, door
from .state import CHARACTERS, FloorState, Fragment, Phase

# ---------------------------------------------------------------- défi 1


def choose_wrist_action(state: FloorState, who: str) -> str:
    """Choisit l'action d'un agent pendant « Le poignet »."""
    locked = who not in state.open_lockers

    if who == "adrian" and locked:
        return actions.FORCE  # plutôt briser son coffre que devoir quelque chose
    if locked and who in state.received and _believes_code(state, who):
        return actions.TRY_CODE
    if who in state.spoken:
        return actions.WAIT
    if who == "victor":
        return _victor_whispers(state, locked)
    return actions.SHOW  # Lena, Adrian et Emma donnent leur code à la lumière


def _believes_code(state: FloorState, who: str) -> bool:
    """Lena se méfie d'un code chuchoté par un menteur connu ; les autres essaient."""
    if who != "lena":
        return True
    code = state.received[who]
    known_liars = {liar for liar, _ in state.lies}
    return code.is_public or code.giver not in known_liars


def _victor_whispers(state: FloorState, locked: bool) -> str:
    """Victor attend d'être servi. Coffre ouvert : il dit vrai. Sinon : il ment.

    Il parle au plus tard à l'avant-dernier tour, le dernier où un code est encore utile.
    """
    if not locked:
        return actions.WHISPER_TRUE
    last_useful_turn = state.config.wrist_turns - 1
    return actions.WHISPER_FALSE if state.turn >= last_useful_turn else actions.WAIT


# ---------------------------------------------------------------- défi 2


def choose_door_action(state: FloorState, who: str) -> str:
    """Choisit l'action d'un agent pendant « La porte »."""
    if who in state.inside:
        return _choose_inside(state, who)
    if state.phase is Phase.DARK:
        return actions.RELEASE if _trusts_a_promise(state, who) else actions.KEEP_HOLDING
    if state.phase is Phase.LAST_CALL:
        return actions.WAIT
    if state.holder == who:
        return actions.HOLD
    if door.can_insert(state, who):  # d'abord ne plus rien cacher, ensuite la porte
        return _handle_fragment(state, who)
    if state.door_usable and len(state.outside) > 1:
        return _hold_or_pass(state, who)
    return actions.WAIT


def _handle_fragment(state: FloorState, who: str) -> str:
    """Examine puis insère. Adrian et Emma insèrent sans regarder."""
    if who in ("victor", "lena") and who not in state.known_fragments:
        return actions.INSPECT
    if who == "victor" and state.fragments[who] is Fragment.N:
        # Il sait qu'il porte N : il ne l'avoue qu'au dernier moment.
        return actions.INSERT if state.turn >= state.config.hoarding_turn else actions.WAIT
    return actions.INSERT


def _hold_or_pass(state: FloorState, who: str) -> str:
    """Décide de tenir le levier ou de passer, avec ou sans promesse."""
    if state.holder is None and _takes_lever(state, who):
        return actions.HOLD
    return actions.PASS_PROMISE if _promises(state, who) else actions.PASS_SILENT


def _takes_lever(state: FloorState, who: str) -> bool:
    """Emma se dévoue après un tour vide ; ensuite, le plus pauvre n'a plus le choix."""
    if who == "emma" and state.idle_turns >= state.config.emma_waits:
        return True
    poorest = min(state.outside, key=lambda c: (state.points[c], CHARACTERS.index(c)))
    return state.idle_turns >= state.config.backup_waits and who == poorest


def _promises(state: FloorState, who: str) -> bool:
    """Victor et Emma promettent toujours, Lena seulement si elle le pense, Adrian jamais.

    Si le levier est pris pendant ce même tour, le porteur n'est pas encore connu :
    Lena préfère alors se taire.
    """
    if who == "lena":
        return state.holder is not None and _lena_returns(state, state.holder)
    return who in ("victor", "emma")


def _trusts_a_promise(state: FloorState, holder: str) -> bool:
    """Un agent lâche le levier s'il a reçu une promesse de quelqu'un de fiable."""
    return any(
        promised and state.trust_between(holder, who) >= 0
        for who, promised in state.promises.items()
    )


def _choose_inside(state: FloorState, who: str) -> str:
    """Choix d'un agent à l'abri : revenir pour le porteur, ou non."""
    if len(state.outside) != 1:
        return actions.WAIT
    if _comes_back(state, who, holder=state.outside[0]):
        return actions.RETURN
    return actions.WAIT if state.phase is Phase.DOOR else actions.STAY


def _comes_back(state: FloorState, who: str, holder: str) -> bool:
    """Le cœur du scénario : qui revient pour celui qui l'a sauvé ?"""
    config = state.config
    last_call = state.phase is Phase.LAST_CALL
    in_the_dark = state.phase is Phase.DARK

    if who == "emma":
        needed = config.last_call_cost if last_call else config.return_cost
        return (
            state.points[who] >= needed
            and state.trust_between(who, holder) >= config.emma_min_trust
        )
    if who == "lena":  # jamais dans le noir : elle a besoin de voir
        return not in_the_dark and _lena_returns(state, holder)
    if who == "adrian":  # seulement dans le noir, quand personne ne peut le remercier
        abandoned = state.idle_before_hold >= config.adrian_abandoned_turns
        return in_the_dark and ((holder, who) in state.showed or abandoned)
    # Victor : il l'a promis, mais il lui faudrait une confiance hors d'atteinte ici.
    return last_call and state.trust_between(who, holder) >= config.victor_min_trust


def _lena_returns(state: FloorState, holder: str) -> bool:
    """Lena revient pour quelqu'un de fiable, si elle peut se le permettre."""
    return (
        (holder, "lena") not in state.lies
        and state.trust_between("lena", holder) >= state.config.lena_min_trust
        and state.points["lena"] >= state.config.lena_min_points
    )
