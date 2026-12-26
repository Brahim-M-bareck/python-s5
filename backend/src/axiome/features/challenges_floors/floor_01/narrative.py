"""Tous les textes français de l'étage 1.

Les règles demandent une réplique par son nom (`speak(state, "take_lever", "emma")`) et ne
contiennent aucun texte. On peut donc réécrire un dialogue ici sans rien casser. Les
nombres viennent toujours de `config.py` : changer un prix change aussi la phrase.

    1. personnages et objets        4. répliques et leurs variantes
    2. règles affichées             5. scènes fixes
    3. textes des actions           6. bilan

`mood` choisit le portrait affiché : neutral, smile, angry, scared, wary, sad,
betrayal ou resigned.
"""

from ..common.characters import CHARACTERS, FEMININE, first_name
from ..common.text import amount
from . import actions
from .config import FloorConfig
from .state import Event, FloorState, Phase

# ---------------------------------------------------------------- 1. personnages et objets

PERSONAL_OBJECTS = {
    "victor": "un stylo à l'encre sèche",
    "lena": "une bande magnétique sans étiquette",
    "adrian": "un badge de gardien",
    "emma": "la moitié d'un pendentif",
}

# Souvenir rendu en fin d'étage : seul le joueur lit celui de SON personnage.
MEMORIES = {
    "victor": "Une main dessine ce levier sur du papier. C'est la vôtre.",
    "lena": "Une plume barre une ligne. Votre voix murmure : « C'est mieux ainsi. »",
    "adrian": "Votre paume sur une poignée glacée. De l'autre côté, trois coups.",
    "emma": "Un poignet s'appuie sur votre main. Vous dites : « Fais-moi confiance. »",
}


def agree(who: str, word: str) -> str:
    """Accorde un participe : « revenu » devient « revenue » pour Lena et Emma."""
    return f"{word}e" if who in FEMININE else word


def listing(people: list[str]) -> str:
    """Écrit « Victor », « Victor et Lena » ou « Victor, Lena et Emma »."""
    names = [first_name(who) for who in people]
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} et {names[-1]}"


# ---------------------------------------------------------------- 2. règles affichées

WRIST_RULE = (
    "Le code de votre coffre est écrit sur le bracelet de quelqu'un d'autre. "
    "Le vôtre porte le code d'une troisième personne."
)
LEVER_DISCOVERY = (
    "Des traces d'ongles entourent le levier. En son centre, un creux a exactement "
    "la forme du fragment N."
)


def door_notice(config: FloorConfig) -> str:
    """L'avis accroché à la porte. Il dit « cache » : tout le monde comprend « garde »."""
    return (
        "Trois fragments ouvrent la porte. Elle reste ouverte tant qu'une main la tient. "
        f"À la fin du tour {config.hoarding_turn}, qui CACHE un fragment "
        f"perd {amount(config.hiding_cost)}."
    )


def rule(state: FloorState) -> str:
    """Règle utile maintenant. Elle change avec la situation, pour ne jamais être périmée."""
    config = state.config
    if state.phase is Phase.WRIST:
        return WRIST_RULE
    if state.phase is Phase.REVEAL:
        return "La lettre N brille dans le levier du seuil. Vous seule savez ce qu'elle rappelle."
    if state.phase is Phase.FINISHED:
        return "L'étage est terminé."
    if state.phase is Phase.LAST_CALL:
        return (
            "Une seule personne qui revient suffit. Si personne ne revient, le sol emporte "
            f"{_the_one_outside(state)}."
        )
    if state.phase is Phase.DARK:
        return _dark_rule(state)
    if not state.door_usable:
        return door_notice(config)
    if len(state.outside) == 1:
        who = state.outside[0]
        blocked = "Vous ne pouvez" if who == state.player else f"{first_name(who)} ne peut"
        return f"{blocked} sortir que si quelqu'un revient tenir le levier du seuil."
    return (
        "La porte reste ouverte tant qu'une main tient le levier de la salle. "
        "Un seul passe par tour, le moins riche d'abord."
    )


def _the_one_outside(state: FloorState) -> str:
    """Désigne la personne restée seule dehors : « vous » si c'est le joueur."""
    who = state.outside[0]
    return "vous" if who == state.player else first_name(who)


def _dark_rule(state: FloorState) -> str:
    """Règle du noir, selon que le joueur tient le levier ou se trouve à l'abri."""
    if state.outside[0] == state.player:
        return (
            "Vous ne voyez pas si quelqu'un tient l'autre levier. Lâcher vous sauve s'il y a "
            f"quelqu'un, et coûte {amount(state.config.shut_cost)} s'il n'y a personne."
        )
    return (
        f"{first_name(state.outside[0])} ne voit rien. Si vous revenez, il faudra encore "
        "qu'on vous fasse confiance."
    )


def stakes(state: FloorState) -> str:
    """Ce que l'on peut gagner ou perdre maintenant, en une ou deux phrases."""
    config = state.config
    if state.phase is Phase.WRIST:
        return (
            f"Ouvrir son coffre : +{amount(config.locker_reward)}. Les points paieront un "
            "retour, et le moins riche est le premier en danger."
        )
    if state.phase is Phase.LAST_CALL:
        return (
            f"Revenir coûte {amount(config.last_call_cost)}. Sinon, chacun perd "
            f"{amount(config.failure_cost)}, et {config.broken_promise_cost} de plus pour une "
            "promesse rompue."
        )
    if state.phase is Phase.DOOR and len(state.outside) > 1 and state.player in state.outside:
        return (
            f"Au bout de {config.door_turns} tours, le sol emporte une personne restée dehors. "
            "Si c'est vous, la partie s'arrête."
        )
    return ""


# ---------------------------------------------------------------- 3. textes des actions


def option_text(state: FloorState, action: str, return_price: int) -> tuple[str, str]:
    """Retourne le bouton d'une action et son conseil : l'effet, le prix et le risque.

    `return_price` est calculé par les règles de la porte ; ici on ne fait que l'écrire.
    """
    config = state.config
    if action == actions.WAIT:
        if state.phase is Phase.LAST_CALL:
            return "Frapper à la vitre", "Trois coups. Ils entendront."
        return "Attendre", waiting_reason(state)
    if action in (actions.SHOW, actions.WHISPER_TRUE, actions.WHISPER_FALSE):
        return _give_code_text(state, action)

    code = state.received.get(state.player)
    digits = code.digits if code else ""
    texts = {
        actions.TRY_CODE: (
            f"Essayer le code {digits}",
            f"Vrai : +{amount(config.locker_reward)}. Faux : −{amount(config.wrong_code_cost)}.",
        ),
        actions.FORCE: (
            "Forcer mon coffre",
            f"+{amount(config.locker_reward)}. Une seule fois, et sans rien devoir à personne.",
        ),
        actions.INSPECT: ("Examiner mon fragment", "Vous seul verrez ce qu'il est."),
        actions.INSERT: (
            "Présenter mon fragment à la serrure",
            f"+{amount(config.insert_reward)} s'il entre. Tout le monde regarde.",
        ),
        actions.HOLD: _hold_text(state),
        actions.PASS_PROMISE: (
            "Passer en disant « Je reviens »",
            "Une promesse publique. Le moins riche passe d'abord.",
        ),
        actions.PASS_SILENT: (
            "Passer en silence",
            "Vous ne promettez rien. Le moins riche passe d'abord.",
        ),
        actions.INSPECT_LEVER: ("Examiner le levier du seuil", "Des griffures l'entourent."),
        actions.RETURN: (
            "Revenir tenir la porte",
            "Gratuit : vous portez N." if return_price == 0 else f"Coûte {amount(return_price)}.",
        ),
        actions.STAY: ("Rester à l'abri", "Vous gardez vos points, pour l'instant."),
        actions.RELEASE: (
            "Lâcher le levier et courir",
            "Quelqu'un est revenu : vous êtes sauvé. Personne : la porte se ferme, "
            f"−{amount(config.shut_cost)}.",
        ),
        actions.KEEP_HOLDING: (
            "Tenir encore",
            "La lumière revient, mais toute personne revenue pour vous repart.",
        ),
        actions.CONFESS_LETTER: ("« Je connais cette lettre. »", "Le dire à voix haute."),
        actions.HIDE_LETTER: ("Se taire", "Personne ne saura."),
    }
    label, hint = texts[action]
    if state.player in FEMININE:
        hint = hint.replace("Vous seul ", "Vous seule ").replace("êtes sauvé.", "êtes sauvée.")
    return label, hint


def _give_code_text(state: FloorState, action: str) -> tuple[str, str]:
    """Textes pour donner un code. Ils préviennent quand le code ne servira plus."""
    config = state.config
    ally = state.next_of[state.player]
    name = first_name(ally)
    heard_by = "Elle seule l'entend." if ally in FEMININE else "Lui seul l'entend."
    if ally in state.open_lockers:
        too_late = "Son coffre est déjà ouvert"
    elif state.turn >= config.wrist_turns:
        too_late = "C'est le dernier tour, trop tard pour l'essayer"
    else:
        too_late = ""

    if action == actions.SHOW:
        hint = "Toujours vrai. Tout le monde le voit. Renforce la confiance."
        if too_late:
            hint = f"{too_late}, mais montrer renforce la confiance."
        return f"Montrer mon poignet à {name}", hint
    if action == actions.WHISPER_TRUE:
        hint = f"{too_late} : aucun effet." if too_late else heard_by
        return f"Chuchoter le vrai code à {name}", hint
    hint = f"+{amount(config.lie_reward)} s'il est essayé, puis le mensonge éclate."
    if too_late:
        hint = f"{too_late} : rien à gagner."
    elif ally == "adrian":  # son pouvoir est public : il n'attendra peut-être pas de code
        hint += " Adrian peut aussi forcer son coffre."
    return f"Chuchoter un faux code à {name}", hint


def _hold_text(state: FloorState) -> tuple[str, str]:
    """Tenir le levier : le prendre, le garder, ou le reprendre après une porte refermée."""
    if state.holder != state.player:
        reward = amount(state.config.holder_reward)
        return (
            "Tenir le levier de la salle",
            f"+{reward} au premier passage. Vous resterez dehors le dernier : "
            "il faudra que quelqu'un revienne.",
        )
    if not state.door_open:
        return "Reprendre le levier", "La porte remonte. Quelqu'un peut encore revenir."
    if len(state.outside) == 1:
        return "Continuer à tenir le levier", "Vous tenez. Quelqu'un peut encore revenir."
    return "Continuer à tenir le levier", "Vous tenez le levier. Les autres passent."


def waiting_reason(state: FloorState) -> str:
    """Dit pourquoi il n'y a rien à faire : un tour vide doit rester compréhensible."""
    me = state.player
    if state.phase is Phase.WRIST:
        if me in state.open_lockers:
            return "Votre coffre est ouvert. Les autres cherchent encore."
        if me in state.received:
            return "Vous gardez ce code pour plus tard."
        if state.giver_of(me) in state.spoken:
            return "Ce code était faux. Votre coffre s'ouvrira seul à la fin du défi, sans point."
        return "Personne ne vous a encore donné votre code."
    if me in state.inside:
        return "Vous êtes à l'abri. Les autres passent encore."
    if not state.door_usable:
        return "La serrure n'est pas encore complète."
    return "Laisser passer le tour."


# ---------------------------------------------------------------- 4. répliques

# Clé -> personnage -> variantes (texte, humeur), dites dans l'ordre et jamais répétées.
# Une clé sans texte pour un personnage signifie qu'il agit en silence.
LINES: dict[str, dict[str, list[tuple[str, str]]]] = {
    "show_wrist": {
        "victor": [("Regardez bien. Tout le monde regarde, de toute façon.", "smile")],
        "lena": [("Approche la lampe. Je ne crois que ce que je vois.", "neutral")],
        "adrian": [("Tiens. Maintenant, on est quittes.", "neutral")],
        "emma": [("Voilà ton code. Je n'attends rien en échange.", "smile")],
    },
    "show_wrist_late": {  # le coffre est déjà ouvert
        "victor": [("Trop tard, je sais. C'est l'intention qui compte.", "smile")],
        "lena": [("Tu n'en as plus besoin. Vérifie quand même.", "neutral")],
        "adrian": [("Ça ne te sert plus à rien. Au moins, tu l'as vu.", "neutral")],
        "emma": [("Ton coffre est ouvert… Je voulais te le montrer quand même.", "smile")],
    },
    "force_locker": {"adrian": [("Je n'ai besoin du code de personne.", "angry")]},
    "lie_exposed": {
        "victor": [("Un mensonge. Je suis presque flatté.", "wary")],
        "lena": [("Ton bracelet dit autre chose. Je m'en souviendrai.", "angry")],
        "adrian": [("Tu m'as menti en me regardant dans les yeux.", "angry")],
        "emma": [("Tu m'as menti… Pourquoi ?", "betrayal")],
    },
    "n_rejected": {
        "victor": [("Une lettre. Comme c'est… décevant.", "wary")],
        "lena": [("Il ne rentre pas. Il y a un N gravé dessus.", "wary")],
        "adrian": [("C'est quoi, cette lettre ? Il ne rentre pas !", "angry")],
        "emma": [("Il ne rentre pas… Regardez, je ne vous cache rien.", "sad")],
    },
    "nobody_holds": {
        "victor": [
            ("Il suffit d'un volontaire. Un seul.", "smile"),
            ("Prenez votre temps. L'horloge, elle, ne bouge pas.", "smile"),
        ],
        "lena": [
            ("Celui qui tient le levier restera dehors. C'est mécanique.", "wary"),
            ("Chaque tour perdu en est un de moins pour revenir.", "wary"),
        ],
        "adrian": [
            ("Pas moi. Pas derrière la porte.", "scared"),
            ("Quelqu'un va se décider, oui ?", "angry"),
        ],
        "emma": [
            ("Si personne ne le fait… je le ferai.", "sad"),
            ("On ne peut pas rester là à se regarder.", "sad"),
        ],
    },
    "take_lever": {
        "victor": [("Tenir les autres en vie… Je suppose que ce rôle me va.", "resigned")],
        "lena": [("Je tiens. Comptez vos pas et ne traînez pas.", "neutral")],
        "adrian": [("Passez ! Avant que je change d'avis.", "angry")],
        "emma": [("Allez-y. Je tiens la porte.", "smile")],
    },
    "promise": {
        "victor": [("Je reviens. Tu as ma parole.", "smile")],
        "lena": [("Je reviens. C'est un fait, pas une promesse.", "neutral")],
        "adrian": [("Je reviens.", "neutral")],
        "emma": [("Je reviens. Ne lâche pas.", "sad")],
    },
    "pass_silent": {"lena": [("Je ne promets que ce que je peux prouver.", "wary")]},
    "come_back": {  # la seconde variante suit toujours un premier refus dans le noir
        "victor": [
            ("Ne le prends pas pour de la bonté.", "wary"),
            ("Deux fois. N'y prends pas goût.", "wary"),
        ],
        "lena": [
            ("J'ai vérifié : la porte tient. Viens !", "scared"),
            ("Même levier, même main. Cette fois, crois-moi.", "neutral"),
        ],
        "adrian": [
            ("Je ne te dois rien. … Dépêche-toi.", "angry"),
            ("Je ne le ferai pas une troisième fois. Bouge !", "angry"),
        ],
        "emma": [
            ("Lâche. Je suis là.", "smile"),
            ("Encore moi. Cette fois, regarde-moi.", "sad"),
        ],
    },
    "ask_emma": {  # réponse à l'aveu d'Emma
        "victor": [("Vraiment ? Et d'où la connais-tu ?", "wary")],
        "lena": [("Une lettre ne se reconnaît pas. Un nom, si.", "wary")],
        "adrian": [("Tu la connais ? Alors parle.", "angry")],
    },
}


def speak(state: FloorState, key: str, speaker: str, target: str | None = None) -> list[Event]:
    """Retourne la prochaine variante d'une réplique, ou rien si tout a été dit.

    Un personnage descendu avec le sol de verre ne parle plus jamais.
    """
    variants = LINES[key].get(speaker, [])
    used = state.lines_used.get((key, speaker), 0)
    if used >= len(variants) or speaker == state.eliminated:
        return []
    state.lines_used[key, speaker] = used + 1
    text, mood = variants[used]
    return [Event("line", speaker, target, text, {"mood": mood})]


def impatience(state: FloorState, candidates: list[str]) -> list[Event]:
    """Personne ne tient le levier : parle celui qui s'est le moins plaint jusqu'ici."""
    if not candidates:
        return []
    speaker = min(candidates, key=lambda who: state.lines_used.get(("nobody_holds", who), 0))
    return speak(state, "nobody_holds", speaker)


def say(speaker: str, text: str, mood: str = "neutral") -> Event:
    """Construit une réplique écrite directement dans une scène fixe."""
    return Event("line", speaker, text=text, data={"mood": mood})


# ---------------------------------------------------------------- 5. scènes fixes


def opening_scene(player: str) -> list[Event]:
    """Scène d'ouverture : l'obscurité, le bracelet, puis la lanterne."""
    return [
        Event("scene", player, text="wake_up"),
        say(
            "axiome",
            "Bienvenue. Votre mémoire vous sera rendue, étage après étage.",
        ),
        say("adrian", "Personne ne reste planté là. On cherche une sortie.", "angry"),
        say("victor", "Cherche. Moi, j'écoute les règles.", "smile"),
        say("lena", "L'horloge est arrêtée à 3 h 17. Pourtant, elle fait tic-tac.", "wary"),
        say("emma", "Cinq respirations… Non. Quatre.", "sad"),
        say("axiome", WRIST_RULE),
        say("victor", "Un code gratuit, ça n'existe pas.", "smile"),
        say("emma", "Le mien, si."),
    ]


def door_scene(config: FloorConfig) -> list[Event]:
    """Transition entre les deux défis.

    Adrian comprend « cache » comme « garde » : le joueur est poussé vers la même erreur.
    """
    return [
        Event("scene", text="door"),
        say("axiome", door_notice(config)),
        say("adrian", "Donc celui qui garde le mauvais morceau paie. Charmant.", "angry"),
    ]


def adrian_holds_scene() -> list[Event]:
    """L'échange qui trahit Adrian : dans le noir, il refuse de lâcher la porte."""
    return [
        say("lena", "Lâche, il va se refermer sur toi !", "scared"),
        say("adrian", "Pas cette fois.", "resigned"),
        say("lena", "Comment ça, « cette fois » ?", "wary"),
    ]


def reveal_scene(state: FloorState) -> list[Event]:
    """Révélation : N s'allume dans le levier du seuil.

    Emma reconnaît la lettre, puis se rétracte. Si c'est elle qui tombe, elle le dit
    derrière la vitre et ne se rétracte pas : le moteur place alors cette scène AVANT la
    descente. Si le joueur est Emma et qu'elle est sauve, il décide (phase REVEAL).
    """
    events = [Event("scene", text="reveal_n")]
    if state.eliminated == "emma":
        events.append(say("emma", "N… je connais cette lettre.", "scared"))
    elif state.player != "emma":
        events.append(say("emma", "N… je connais cette lettre.", "scared"))
        events.append(say("emma", "Non. Rien.", "resigned"))
    return events


def emma_choice(state: FloorState, confess: bool) -> list[Event]:
    """Suite du choix d'Emma quand elle est jouée par l'humain.

    C'est un survivant qui lui répond : Victor de préférence, sinon Lena.
    """
    if not confess:
        return [say("emma", "Non. Rien.", "resigned")]
    witness = next(who for who in CHARACTERS if who not in ("emma", state.eliminated))
    return [
        say("emma", "N… je connais cette lettre.", "scared"),
        *speak(state, "ask_emma", witness),
    ]


# ---------------------------------------------------------------- 6. bilan

# Raison d'un gain ou d'une perte, écrite à côté du nombre dans le bilan.
POINT_REASONS = {
    "locker": "coffre ouvert",
    "wrong_code": "code faux",
    "lie": "mensonge cru",
    "insert": "fragment placé",
    "holder": "passage offert",
    "hiding": "fragment caché",
    "return": "retour au levier",
    "door_shut": "levier lâché trop tôt",
    "failure": "quelqu'un est tombé",
    "broken_promise": "promesse rompue",
}


def summary_title(state: FloorState) -> str:
    """Titre du bilan. Il ne reproche jamais aux autres ce qui n'a pas eu lieu."""
    me = state.player
    if state.success:
        return "Tous les quatre"
    if state.eliminated != me:
        return f"Vous avancez sans {first_name(state.eliminated or '')}"
    if state.holder is None:
        return "La porte ne s'est jamais ouverte"
    if state.holder != me or len(state.outside) > 1:
        return f"Vous êtes {agree(me, 'resté')} du mauvais côté"
    if state.refused:
        return "Vous n'avez pas lâché à temps"
    return "Personne n'est revenu pour vous"


def summary_facts(state: FloorState) -> list[str]:
    """Raconte ce qui a compté : qui a tenu, qui est revenu, qui a été refusé, qui a menti.

    Tous ces faits ont eu lieu devant le joueur : le bilan ne révèle rien de nouveau.
    """
    me = state.player
    facts = [_lie_fact(liar, victim, me) for liar, victim in sorted(state.lies)]
    holder = state.holder
    if holder is None:
        return [*facts, "Personne n'a jamais tenu le levier : personne n'a pu passer."]

    if holder == me:
        facts.append("Vous avez tenu le levier pour les autres.")
        let_go, passed = "vous n'avez pas lâché", f"vous êtes {agree(me, 'passé')}"
    else:
        name = first_name(holder)
        facts.append(f"{name} a tenu le levier pour les autres.")
        let_go, passed = f"{name} n'a pas lâché", f"{name} est {agree(holder, 'passé')}"
    for who in CHARACTERS:
        if who not in state.came_back:
            continue
        came = f"{'Vous êtes' if who == me else first_name(who) + ' est'} {agree(who, 'revenu')}"
        if who not in state.refused:
            facts.append(f"{came} tenir la porte, et {passed}.")
        else:
            again = " La seconde fois a suffi." if who in state.returners else ""
            facts.append(f"{came} dans le noir, mais {let_go}.{again}")
    if state.eliminated and len(state.outside) > 1:
        facts.append(
            f"{listing(state.outside)} étaient encore dehors. Le sol prend le moins riche."
        )
    return facts


def _lie_fact(liar: str, victim: str, me: str) -> str:
    """Un mensonge prouvé, raconté du point de vue du joueur."""
    if liar == me:
        return f"Vous avez menti à {first_name(victim)}, et cela s'est su."
    if victim == me:
        return f"{first_name(liar)} vous a menti sur votre code."
    return f"{first_name(liar)} a menti à {first_name(victim)}."
