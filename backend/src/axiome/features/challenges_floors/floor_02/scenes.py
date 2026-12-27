"""Scènes de l'étage 2 : l'ouverture, l'éveil du bureau, le vote et la photographie.

Une scène est une suite d'événements écrite à l'avance, dans l'ordre où ils se jouent. Les
répliques viennent de `lines.py`, par l'intermédiaire de `dialogue.py`.

    1. l'archiviste      3. le vote
    2. l'ouverture       4. la révélation
"""

from ..common.characters import CHARACTERS, FEMININE, first_name, of
from ..common.events import Event
from ..common.text import tr, typeset
from .dialogue import exchange, say, shuffled, speak, speak_to
from .grammar import agree
from .state import Fate, FloorTwoState

# ---------------------------------------------------------------- 1. l'archiviste

ARCHIVIST = {
    "forgery": "Faux.",
    "timeout": "Le bureau ferme.",
    "photo": "Cinq entrées. Quatre sorties.",
}
AWAKENINGS = (
    "Trois documents. Authentiques.",
    "Trois places. Rien que des vérités.",
    "J'attends trois documents. Aucun faux.",
)
# Le tampon d'un aveu, pour le premier, le deuxième et le troisième de la partie.
CONFESSION_STAMPS = ("Ce sera relu.", "Cela aussi sera relu.", "Tout sera relu.")


def archivist(key: str) -> Event:
    """L'archiviste mécanique : il juge et n'explique jamais. `key` règle aussi ses braises."""
    return say("archivist", ARCHIVIST[key], key)


def confession_stamp(confessions: int) -> Event:
    """L'archiviste enregistre un aveu. `confessions` compte celui-ci."""
    return say("archivist", CONFESSION_STAMPS[confessions - 1], "confession")


def desk_scene(state: FloorTwoState) -> list[Event]:
    """L'archiviste s'éveille et présente les six documents."""
    words = shuffled(state, "awake", AWAKENINGS)[0]
    return [Event("scene", text="desk"), say("archivist", words, "awake")]


# ---------------------------------------------------------------- 2. l'ouverture

VICTOR_THOUGHT = "Tout est rangé comme vous l'auriez fait."


def opening_scene(state: FloorTwoState) -> list[Event]:
    """Les lampes s'allument rangée après rangée, puis le but de l'étage est expliqué.

    Victor remarque que tout est rangé à sa façon, mais ne le dit à personne : seul le
    joueur qui l'incarne lit cette pensée.
    """
    events = [Event("scene", text="lamps"), *exchange(state, "opening", state.survivors)]
    events += _floor_one_echo(state)
    if state.player == "victor":
        events.append(Event("thought", "victor", text=typeset(VICTOR_THOUGHT)))
    return [*events, Event("scene", text="files"), Event("caption", text=_introduction(state))]


def _introduction(state: FloorTwoState) -> str:
    """Le but de l'étage, et comment le joueur a trouvé un dossier."""
    subject = state.subject_of[state.player]
    return tr(
        "Au fond, un bureau garde la sortie : elle ne s'ouvrira que pour des documents "
        "authentiques. Sur une étagère, un dossier scellé vous attend. Il porte un nom, et "
        "ce n'est pas le vôtre : c'est celui {of_name}.",
        of_name=of(subject),
        name=first_name(subject),
    )


def _floor_one_echo(state: FloorTwoState) -> list[Event]:
    """Ce qui s'est passé à l'étage 1 laisse une trace : une seule phrase, au plus.

    S'il manque quelqu'un, sa chaise vide porte son nom, et celui qui l'a abandonné parle.
    Sinon, un abandon passe avant un mensonge. S'il ne s'est rien passé, personne ne dit rien.
    """
    missing = state.missing
    if missing:
        chair = [Event("empty_chair", target=missing)]
        guilty = [who for who in state.others if (who, missing) in state.left_behind]
        if guilty:
            speaker = shuffled(state, "empty_chair", guilty)[0]
            return [*chair, *speak_to(state, "empty_chair", speaker, missing)]
        return chair + _old_grudge(state)
    return _old_grudge(state)


def _old_grudge(state: FloorTwoState) -> list[Event]:
    """Une rancune entre deux survivants. Le personnage du joueur n'en parle jamais seul."""
    present = set(state.survivors)
    for facts, blame, apology in (
        (state.left_behind, "left_behind", "sorry_left"),
        (state.lies, "lied_to", "sorry_lied"),
    ):
        known = sorted(fact for fact in facts if present.issuperset(fact))
        if known:
            culprit, victim = shuffled(state, blame, known)[0]
            if victim == state.player:
                return speak_to(state, apology, culprit, victim)
            return speak_to(state, blame, victim, culprit)
    return []


# ---------------------------------------------------------------- 3. le vote


def vote_scene(state: FloorTwoState) -> list[Event]:
    """Avant le vote : les faits publics, puis une accusation et une réponse."""
    opened = Event("vote_opened", text=_vote_statement(state), data={"votes": state.first_votes()})
    return [opened, *_accusation(state)]


def _vote_statement(state: FloorTwoState) -> str:
    """Rappelle le faux, qui l'a déposé, qui l'a signé, et les voix que cela leur coûte."""
    must_choose = "L'un de vous doit descendre."
    if not state.forger_pair:
        return tr(
            "Aucun faux n'a été archivé, mais le temps a manqué. {must_choose}",
            must_choose=must_choose,
        )
    me, document = state.player, state.forgery
    depositor, signer = state.forger_pair
    deposited = "Vous l'avez déposé{e}" if depositor == me else "{name} l'a déposé{e}"
    signed = "vous l'avez signé{e}" if signer == me else "{name} l'a signé{e}"
    return tr(
        "{title} : c'était un faux. {deposited}, {signed}. {votes} {must_choose}",
        title=document.title,
        deposited=agree(deposited, document.kind, name=first_name(depositor)),
        signed=agree(signed, document.kind, name=first_name(signer)),
        votes=_starting_votes(state),
        must_choose=must_choose,
    )


def _starting_votes(state: FloorTwoState) -> str:
    """« Chacun des deux porte déjà une voix. »"""
    count = state.config.forger_votes
    if count == 1:
        return "Chacun des deux porte déjà une voix."
    return tr("Chacun des deux porte déjà {count} voix.", count=count)


def _accusation(state: FloorTwoState) -> list[Event]:
    """Quelqu'un accuse, à partir d'un fait connu de tous. Un autre lui répond.

    Le faux passe avant tout. Sinon, la graine choisit entre un abandon, un mensonge et un
    dossier gardé. Personne ne dit pour qui il va voter.
    """
    facts = _forgery_facts(state) or shuffled(state, "accusation", _old_facts(state))
    if not facts:
        speaker = shuffled(state, "no_culprit", state.others)[0]
        return [*speak(state, "no_culprit", speaker), *_given_word(state, speaker)]
    key, accuser, accused = facts[0]
    act = "déposé" if accused in state.forger_pair[:1] else "signé"
    feminine = "e" if accused in FEMININE else ""
    speech = speak_to(state, key, accuser, accused, acte=act, f=feminine)
    if accused == state.player:  # sa réponse sera son vote
        return [*speech, *_given_word(state, accuser)]
    answer = "answer_forger" if key == "accuse_forger" else "answer"
    return [*speech, *speak(state, answer, accused, target=accuser)]


Fact = tuple[str, str, str]  # (réplique, accusateur, accusé)


def _forgery_facts(state: FloorTwoState) -> list[Fact]:
    """Qui peut reprocher le faux à qui. D'abord ceux qui n'ont rien à se reprocher."""
    facts = [
        ("accuse_forger", accuser, forger)
        for accuser in state.others
        for forger in state.forger_pair
        if accuser != forger
    ]

    def awkward(fact: Fact) -> tuple[bool, bool]:
        """Accuser quand on est soi-même coupable, ou quand on a donné sa parole."""
        _, accuser, forger = fact
        return accuser in state.forger_pair, (accuser, forger) in state.word_given

    return sorted(shuffled(state, "forgery", facts), key=awkward)


def _old_facts(state: FloorTwoState) -> list[Fact]:
    """Les reproches possibles quand aucun faux n'a été archivé."""
    kept = [who for who, fate in state.fates.items() if fate is Fate.KEPT]
    left = [("accuse_left", victim, culprit) for culprit, victim in sorted(state.left_behind)]
    lies = [("accuse_lie", victim, culprit) for culprit, victim in sorted(state.lies)]
    files = [("accuse_kept", state.subject_of[who], who) for who in kept]
    return [
        fact
        for fact in [*left, *lies, *files]
        if fact[1] in state.others and fact[2] in state.survivors
    ]


def _given_word(state: FloorTwoState, already_spoke: str) -> list[Event]:
    """Quelqu'un rappelle au joueur la parole qu'il lui a donnée."""
    me = state.player
    loyal = [who for who in state.others if (who, me) in state.word_given and who != already_spoke]
    return speak_to(state, "keep_word", loyal[0], me) if loyal else []


def fall_scene(state: FloorTwoState, gone: str) -> list[Event]:
    """Les derniers mots de la personne qui tombe, sa chute, et une réaction."""
    witnesses = [who for who in state.others if who != gone]
    speaker = shuffled(state, "after_fall", witnesses)[0]
    return [
        *speak(state, "last_words", gone),
        Event("eliminated", gone),
        *speak_to(state, "after_fall", speaker, gone),
    ]


# ---------------------------------------------------------------- 4. la révélation

PHOTO_CAPTION = (
    "Cinq personnes. Le cinquième visage est arraché. Son poignet est tendu, comme les vôtres "
    "dans le dortoir. Derrière le groupe, une horloge : 03:17."
)


def reveal_scene(state: FloorTwoState) -> list[Event]:
    """La photo entière et son horloge, puis trois coups contre une porte, vus du côté sûr."""
    present = [who for who in CHARACTERS if who in state.survivors and who != state.eliminated]
    return [
        Event("scene", text="photo"),
        Event("caption", text=typeset(PHOTO_CAPTION)),
        archivist("photo"),
        *exchange(state, "reveal", present),
        Event("scene", text="flash"),
    ]
