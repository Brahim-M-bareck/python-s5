"""Moteur de l'étage 1 : propose les actions, vérifie, joue le tour, change de phase.

C'est le seul fichier qui connaît l'enchaînement complet. Boucle d'utilisation :

    game = FloorOneGame("emma", seed=42)
    game.start()                    # événements de la scène d'ouverture
    while not game.finished:
        actions = game.options()    # ce que le joueur peut faire
        events = game.play(actions[0].id)
"""

from collections.abc import Callable

from ..common.options import IllegalAction, Option
from . import actions, agents, door, narrative, wrist
from .config import DEFAULT_CONFIG, FloorConfig
from .state import CHARACTERS, Event, FloorState, Phase, new_state

# Endroit de la carte où se joue chaque action. Une action absente se fait sur place.
PLACES = {
    actions.SHOW: "character",
    actions.WHISPER_TRUE: "character",
    actions.WHISPER_FALSE: "character",
    actions.TRY_CODE: "locker",
    actions.FORCE: "locker",
    actions.INSPECT: "table",
    actions.INSERT: "lock",
    actions.HOLD: "lever",
    actions.RELEASE: "lever",
    actions.KEEP_HOLDING: "lever",
    actions.PASS_PROMISE: "door",
    actions.PASS_SILENT: "door",
    actions.INSPECT_LEVER: "threshold",
    actions.RETURN: "threshold",
}


class FloorOneGame:
    """Une partie de l'étage 1, du réveil jusqu'à l'escalier."""

    number = 1

    def __init__(self, player: str, seed: int, config: FloorConfig = DEFAULT_CONFIG) -> None:
        self.state: FloorState = new_state(player, seed, config)

    @property
    def finished(self) -> bool:
        """Vrai quand il n'y a plus rien à jouer."""
        return self.state.phase is Phase.FINISHED

    @property
    def version(self) -> int:
        """Numéro du dernier tour accepté."""
        return self.state.version

    def start(self) -> list[Event]:
        """Retourne la scène d'ouverture. Ne modifie rien."""
        return narrative.opening_scene(self.state.player)

    # ------------------------------------------------------------ côté joueur

    def legal_actions(self, who: str) -> list[str]:
        """Actions permises à un personnage, quelle que soit la phase."""
        phase = self.state.phase
        if phase is Phase.FINISHED:
            return []
        if phase is Phase.REVEAL:
            return [actions.CONFESS_LETTER, actions.HIDE_LETTER]
        rules = wrist if phase is Phase.WRIST else door
        return rules.legal_actions(self.state, who)

    def options(self) -> list[Option]:
        """Actions du joueur avec leur texte et l'endroit où les faire."""
        legal = self.legal_actions(self.state.player)
        # Attendre ou tenir sans autre choix n'est pas une décision. « Frapper à la vitre »
        # reste au joueur : c'est son dernier geste.
        automatic = (
            legal in ([actions.WAIT], [actions.HOLD]) and self.state.phase is not Phase.LAST_CALL
        )
        return [self._describe(action, automatic) for action in legal]

    def play(self, action: str) -> list[Event]:
        """Joue l'action du joueur et celles des trois agents, puis avance d'un tour.

        Les agents choisissent AVANT que l'action du joueur soit appliquée : personne ne
        réagit à un choix qu'il ne peut pas encore connaître.
        """
        state = self.state
        if action not in self.legal_actions(state.player):
            raise IllegalAction(f"Action impossible maintenant : {action}")
        label = self._describe(action).label  # à lire avant que la situation ne change
        was_outside = state.player in state.outside
        was_holder = state.holder == state.player
        state.version += 1
        events = self._resolve(action)
        if self._really_happened(action, was_outside, was_holder):
            state.decisions.append(label)
        return events

    def _resolve(self, action: str) -> list[Event]:
        """Applique les choix du tour selon la phase, puis enchaîne."""
        state = self.state
        if state.phase is Phase.REVEAL:
            confess = action == actions.CONFESS_LETTER
            return narrative.emma_choice(state, confess) + self._finish()

        choices = self._collect_choices(action)
        if state.phase is Phase.WRIST:
            return wrist.resolve_turn(state, choices) + self._after_wrist_turn()
        if state.phase is Phase.LAST_CALL:
            return door.resolve_last_call(state, choices) + self._conclude()
        if state.phase is Phase.DARK:
            # Adrian qui refuse de lâcher trahit son passé : Lena, si elle est là, l'entend.
            # C'est un dialogue seulement, la règle est la même pour tous les porteurs.
            adrian_refuses = choices["adrian"] == actions.KEEP_HOLDING and "lena" in state.inside
            events = narrative.adrian_holds_scene() if adrian_refuses else []
            events += door.resolve_dark_turn(state, choices)
            state.phase = Phase.DOOR  # la lanterne ne s'éteint qu'une seule fois
            return events + self._after_door_turn()
        return door.resolve_turn(state, choices) + self._after_door_turn()

    def _really_happened(self, action: str, was_outside: bool, was_holder: bool) -> bool:
        """Vrai si l'action mérite d'être retenue dans le bilan.

        Vouloir passer ou tenir ne suffit pas : quelqu'un d'autre a pu être servi avant.
        Attendre et continuer à tenir ne sont pas des décisions.
        """
        state = self.state
        if action == actions.WAIT:
            return False
        if action == actions.HOLD:
            return state.holder == state.player and not was_holder
        if action in actions.PASSES:
            return was_outside and state.player in state.promises
        return True

    def _collect_choices(self, player_action: str) -> dict[str, str]:
        """Réunit les quatre choix du tour et vérifie aussi ceux des agents."""
        state = self.state
        choose: Callable[[FloorState, str], str] = (
            agents.choose_wrist_action if state.phase is Phase.WRIST else agents.choose_door_action
        )
        choices = {}
        for who in CHARACTERS:
            choice = player_action if who == state.player else choose(state, who)
            if choice not in self.legal_actions(who):
                raise IllegalAction(f"{who} ne peut pas faire : {choice}")
            choices[who] = choice
        return choices

    # ------------------------------------------------------------ enchaînement

    def _after_wrist_turn(self) -> list[Event]:
        """Passe au tour suivant, ou au défi 2 après le quatrième tour."""
        state = self.state
        if state.turn < state.config.wrist_turns:
            state.turn += 1
            return [Event("turn_started", data={"turn": state.turn})]
        events = wrist.open_remaining_lockers(state)
        state.phase = Phase.DOOR
        state.turn = 1
        return events + narrative.door_scene(state.config)

    def _after_door_turn(self) -> list[Event]:
        """Termine l'étage, lance le noir, ou ouvre simplement le tour suivant."""
        state = self.state
        if state.success:
            return self._conclude()

        if state.turn >= state.config.door_turns:
            if len(state.outside) == 1:
                state.phase = Phase.LAST_CALL
                return [Event("last_call", state.outside[0])]
            return self._conclude()

        state.turn += 1
        events = [Event("turn_started", data={"turn": state.turn})]
        if door.should_go_dark(state):
            state.already_dark = True
            state.phase = Phase.DARK
            events.append(Event("darkness", state.outside[0]))
        return events

    def _conclude(self) -> list[Event]:
        """Règle les conséquences puis joue la révélation du fragment N."""
        state = self.state
        events = door.settle(state)
        reveal = narrative.reveal_scene(state)
        if state.eliminated == "emma":  # ses derniers mots viennent avant la descente
            fall = next(i for i, event in enumerate(events) if event.type == "eliminated")
            events[fall:fall] = reveal
        else:
            events += reveal
        if state.player == "emma" and state.eliminated != "emma":
            state.phase = Phase.REVEAL
            return events
        return events + self._finish()

    def _finish(self) -> list[Event]:
        """Rend un souvenir au joueur et ferme l'étage."""
        self.state.phase = Phase.FINISHED
        return [
            Event("memory", self.state.player, text=narrative.MEMORIES[self.state.player]),
            Event("floor_finished", data={"success": bool(self.state.success)}),
        ]

    def _describe(self, action: str, automatic: bool = False) -> Option:
        """Réunit le texte d'une action, son lieu sur la carte et la personne concernée."""
        state = self.state
        price = door.return_price(state, state.player)
        label, hint = narrative.option_text(state, action, price)
        place = PLACES.get(action, "none")
        if action == actions.WAIT and state.phase is Phase.LAST_CALL:
            place = "door"  # on frappe contre la vitre
        target = {"character": state.next_of[state.player], "locker": state.player}.get(place)
        return Option(action, label, hint, place, target, automatic=automatic)
