"""Qui parle, et quelle variante : la mise en voix des textes de `lines.py`.

Les règles demandent une réplique par son nom (`speak(state, "withdraw", "emma")`) et ne
contiennent aucun texte.

    1. dire une réplique        3. le bureau
    2. le dossier               4. remarques sur le joueur

Trois principes :

- le choix d'une variante dépend seulement de la graine de la partie, jamais de `state.rng` :
  les règles donnent donc le même résultat quelles que soient les phrases ;
- une phrase n'est jamais répétée mot pour mot dans une partie ;
- le personnage du joueur ne dit que ce que le joueur sait. Quand il faut quelqu'un pour
  faire une remarque, c'est toujours un autre personnage qui parle.
"""

from collections.abc import Iterable, Sequence
from random import Random

from ..common.characters import first_name
from ..common.events import Event
from ..common.text import typeset
from .documents import Document
from .grammar import agree
from .lines import EXCHANGES, LINES, PAIR_LINES, TELL_REMARKS, Script
from .state import FloorTwoState

# ---------------------------------------------------------------- 1. dire une réplique


def say(speaker: str, text: str, mood: str = "neutral", target: str | None = None) -> Event:
    """Fabrique l'événement d'une réplique, déjà mise en forme."""
    return Event("line", speaker, target, typeset(text), {"mood": mood})


def shuffled[T](state: FloorTwoState, topic: str, items: Sequence[T]) -> list[T]:
    """Mélange une liste. Même partie et même sujet : même ordre. Ne modifie rien."""
    return Random(f"floor-2-words:{state.seed}:{topic}").sample(items, len(items))


def speak(
    state: FloorTwoState,
    key: str,
    speaker: str,
    target: str | None = None,
    kind: str | None = None,
    *,
    scripted: bool = False,
    **words: str,
) -> list[Event]:
    """Dit la prochaine variante de cette réplique, ou rien si toutes ont été dites.

    `kind` est la nature du document dont on parle, `words` les autres mots à insérer.
    `scripted` commence par la phrase du scénario au lieu de suivre l'ordre de la graine.
    """
    variants = LINES[key][speaker]
    if state.is_pair:
        variants = PAIR_LINES.get((key, speaker), variants)
    if not scripted:
        variants = shuffled(state, f"{key}:{speaker}", variants)
    listener = target
    if listener is None and state.is_pair:  # à deux, on parle forcément à l'autre
        listener = next(who for who in state.survivors if who != speaker)
    if listener:
        words["you"] = first_name(listener)
    for text, mood in variants:
        if (speaker, text) not in state.said:
            state.said.add((speaker, text))
            return [say(speaker, agree(text, kind, **words), mood, target)]
    return []


def speak_to(
    state: FloorTwoState, key: str, speaker: str, target: str, **words: str
) -> list[Event]:
    """Comme `speak`, pour une phrase qui nomme la personne à qui l'on parle : « {nom} »."""
    return speak(state, key, speaker, target, nom=first_name(target), **words)


def exchange(state: FloorTwoState, key: str, present: Iterable[str]) -> list[Event]:
    """Joue une des versions d'un échange avec les personnes présentes. Ne modifie rien."""
    return play_script(shuffled(state, key, EXCHANGES[key])[0], present)


def play_script(script: Script, present: Iterable[str]) -> list[Event]:
    """Distribue les rôles d'un échange.

    Un rôle que personne ne peut tenir est sauté. Si c'est le premier, tout l'échange
    disparaît : une réponse sans question n'aurait pas de sens.
    """
    silent = list(present)
    events: list[Event] = []
    for role in script:
        line = next((line for line in role if line[0] in silent), None)
        if line is None and not events:
            return []
        if line is not None:
            silent.remove(line[0])
            events.append(say(*line))
    return events


# ---------------------------------------------------------------- 2. le dossier


def file_returned(state: FloorTwoState, giver: str, owner: str, sealed: bool) -> list[Event]:
    """Celui qui rend un dossier s'explique. Lena, elle, pose toujours la question."""
    answer = speak(state, "return_sealed" if sealed else "return_opened", giver, target=owner)
    if owner != "lena":
        return answer
    question = speak(state, "ask_seal", "lena", target=giver)
    relief = speak(state, "trust_seal", "lena", target=giver) if sealed else []
    return [*question, *answer, *relief]


# ---------------------------------------------------------------- 3. le bureau


def claim_line(state: FloorTwoState, who: str, document: Document, as_true: bool) -> list[Event]:
    """Réplique d'une annonce. Adrian nie son registre avec ses propres mots."""
    key = "claim_true" if as_true else "claim_false"
    if who == "adrian" and document.kind == "register" and not as_true:
        key = "deny_register"
    return speak(state, key, who, kind=document.kind)


def deposit_line(state: FloorTwoState, who: str, document: Document) -> list[Event]:
    """Réplique d'un dépôt : un aveu, la tentation de la lettre, ou une phrase neutre.

    Si le joueur dépose un document qu'il n'a ni examiné ni appris dans son dossier, la
    phrase est neutre : sinon elle lui révélerait si ce document est authentique, ou qui il
    touche.
    """
    kind = document.kind
    if who == state.player and not state.knows(who, document):
        return speak(state, "deposit", who, kind=kind)
    if document.is_true and document.owner == who:
        return speak(state, "confess", who, kind=kind)
    if document.owner is None:
        return [*speak(state, "tempt", who, kind=kind), *_objection(state, who, document)]
    return speak(state, "deposit", who, kind=kind)


def _objection(state: FloorTwoState, depositor: str, document: Document) -> list[Event]:
    """Quelqu'un se méfie de la lettre : Lena, sinon Emma, sinon Victor.

    Le personnage du joueur ne la commente que si le joueur l'a lue.
    """
    for critic in LINES["object"]:
        absent = critic not in state.survivors or critic == depositor
        unread = critic == state.player and not state.knows(critic, document)
        if not absent and not unread:
            return speak(state, "object", critic, target=depositor, kind=document.kind)
    return []


def sign_confession(state: FloorTwoState, signer: str, confessor: str) -> list[Event]:
    """Signer un aveu n'est pas anodin. Emma dit toujours d'abord la phrase du scénario."""
    scripted = signer == "emma"
    return speak(state, "sign_confession", signer, target=confessor, scripted=scripted)


def last_place(state: FloorTwoState) -> list[Event]:
    """Il reste une place pour deux secrets : quelqu'un pose la question, une seule fois."""
    if "last_place" in state.beats:
        return []
    state.beats.add("last_place")
    return exchange(state, "last_place", state.survivors)


def five_chairs(state: FloorTwoState) -> list[Event]:
    """Quelqu'un compte les chaises. Le lien avec les documents reste à trouver."""
    speaker = next(who for who in LINES["five_chairs"] if who in state.others)
    return speak(state, "five_chairs", speaker)


# ---------------------------------------------------------------- 4. remarques sur le joueur


def tell_noticed(state: FloorTwoState, liar: str) -> list[Event]:
    """Quelqu'un remarque le geste de celui qui ment.

    Le joueur est repris un nombre limité de fois. Entre agents, seul le geste d'Adrian est
    relevé : la réplique du scénario apprend au joueur à lire les gestes.
    """
    remarks = TELL_REMARKS[liar]
    if liar == state.player:
        if state.tell_remarks >= state.config.tell_remarks:
            return []
        witnesses = [who for who in remarks if who in state.others]
    elif liar == "adrian":
        witnesses = [who for who in remarks if who in state.survivors]
    else:
        return []
    if liar != "adrian":
        witnesses = shuffled(state, f"tell:{liar}", witnesses)
    for witness in witnesses:
        text, mood = remarks[witness]
        if (witness, text) not in state.said:
            state.said.add((witness, text))
            state.tell_remarks += liar == state.player
            return [say(witness, text, mood, target=liar)]
    return []


def silence_noticed(state: FloorTwoState) -> list[Event]:
    """Le joueur attend depuis plusieurs tours : quelqu'un le lui dit, une seule fois."""
    if "silence" in state.beats or state.silent_turns < state.config.silence_noticed:
        return []
    state.beats.add("silence")
    speaker = shuffled(state, "silence", state.others)[0]
    return speak_to(state, "silence", speaker, state.player)
