"""Moteur de l'étage 2 : enchaîne le dossier, le bureau, le vote et la révélation.

Il offre exactement les mêmes méthodes que le moteur de l'étage 1 (`start`, `options`,
`play`, `finished`) : le service peut donc passer d'un étage à l'autre sans rien savoir
de leurs règles.
"""

from ..common.options import IllegalAction, Option
from . import actions, agents, desk, dialogue, dossier, narrative, scenes, vote
from .config import DEFAULT_CONFIG, FloorTwoConfig
from .state import CarryOver, Event, FloorTwoState, Phase, new_state

# Endroit de la pièce où le joueur se rend pour chaque action. Les autres se font sur place.
PLACES = {actions.RETURN_FILE: "character", actions.SHRED_FILE: "shredder"}


class FloorTwoGame:
    """Une partie de l'étage 2, des lampes jusqu'à la photographie."""

    number = 2

    def __init__(
        self,
        player: str,
        seed: int,
        carry: CarryOver,
        config: FloorTwoConfig = DEFAULT_CONFIG,
    ) -> None:
        """Prépare l'étage avec ce que l'étage 1 a laissé. La graine fixe tout le hasard."""
        self.state: FloorTwoState = new_state(player, seed, carry, config)

    @property
    def finished(self) -> bool:
        """Vrai quand il n'y a plus rien à jouer."""
        return self.state.phase is Phase.FINISHED

    @property
    def version(self) -> int:
        """Numéro du dernier tour accepté. Il prolonge celui de l'étage 1."""
        return self.state.version

    def start(self) -> list[Event]:
        """Scène d'ouverture. Elle ne change aucune règle : seules les phrases dites sont notées."""
        return scenes.opening_scene(self.state)

    # ------------------------------------------------------------ côté joueur

    def legal_actions(self, who: str) -> list[str]:
        """Actions permises selon la phase."""
        if self.finished:
            return []
        rules = {Phase.FILE: dossier, Phase.DESK: desk, Phase.VOTE: vote}[self.state.phase]
        return rules.legal_actions(self.state, who)

    def options(self) -> list[Option]:
        """Actions du joueur, avec leur texte."""
        return [self._describe(action) for action in self.legal_actions(self.state.player)]

    def play(self, action: str) -> list[Event]:
        """Joue l'action du joueur et celles des agents, choisies en même temps."""
        state = self.state
        if action not in self.legal_actions(state.player):
            raise IllegalAction(f"Action impossible maintenant : {action}")
        decision = self._decision_text(action)  # avant le tour, qui peut changer les textes
        state.version += 1
        events = self._visible(self._resolve(self._collect_choices(action)))
        was_lost = any(event.type == "action_lost" for event in events)
        if action != actions.WAIT and not was_lost:
            state.decisions.append(decision)
        return events

    def _visible(self, events: list[Event]) -> list[Event]:
        """Retire les actions manquées des agents : elles diraient ce qu'ils avaient en tête."""
        player = self.state.player
        return [e for e in events if e.type != "action_lost" or e.actor == player]

    def _resolve(self, choices: dict[str, str]) -> list[Event]:
        """Applique les règles de la phase en cours, puis enchaîne."""
        state = self.state
        if state.phase is Phase.FILE:
            return dossier.resolve_turn(state, choices) + self._after_file_turn()
        if state.phase is Phase.DESK:
            is_waiting = choices[state.player] == actions.WAIT
            state.silent_turns = state.silent_turns + 1 if is_waiting else 0
            return desk.resolve_turn(state, choices) + self._after_desk_turn()
        ballots = {who: actions.split(choice)[1] for who, choice in choices.items()}
        return vote.resolve(state, ballots) + self._finish()

    def _collect_choices(self, player_action: str) -> dict[str, str]:
        """Réunit les choix du tour. Un agent ne peut pas tricher : tout est vérifié."""
        choose = {
            Phase.FILE: agents.choose_file_action,
            Phase.DESK: agents.choose_desk_action,
            Phase.VOTE: agents.choose_vote,
        }[self.state.phase]
        choices = {}
        for who in self.state.survivors:
            choice = player_action if who == self.state.player else choose(self.state, who)
            if choice not in self.legal_actions(who):
                raise IllegalAction(f"{who} ne peut pas faire : {choice}")
            choices[who] = choice
        return choices

    # ------------------------------------------------------------ enchaînement

    def _next_turn(self) -> list[Event]:
        """Ouvre le tour suivant."""
        self.state.turn += 1
        return [Event("turn_started", data={"turn": self.state.turn})]

    def _after_file_turn(self) -> list[Event]:
        """Passe au bureau dès que chacun a décidé du sort de son dossier."""
        if not dossier.everyone_decided(self.state):
            return self._next_turn()
        self.state.phase = Phase.DESK
        self.state.turn = 1
        return scenes.desk_scene(self.state)

    def _after_desk_turn(self) -> list[Event]:
        """Termine le défi sur un succès, un faux ou la fin du temps."""
        state = self.state
        if not state.desk_closed and state.turn < state.last_turn:
            return [*dialogue.silence_noticed(state), *self._next_turn()]
        if state.desk_closed and not state.forger_pair:
            return self._succeed()
        return self._fail()

    def _succeed(self) -> list[Event]:
        """Trois vérités archivées : la quatrième tombe dans l'ombre."""
        state = self.state
        state.success = True
        state.shadow = next(d for d in state.documents if d.is_true and d not in state.archived)
        return [Event("floor_solved"), Event("shadow_box"), *self._finish()]

    def _fail(self) -> list[Event]:
        """Un faux ou la fin du temps : on vote. À deux, un vote n'aurait pas de sens."""
        state = self.state
        state.success = False
        events = [scenes.archivist("timeout")] if state.timed_out else []
        if state.is_pair:
            cost = -state.config.pair_failure_cost
            events += [state.change_points(who, cost, "failure") for who in state.survivors]
            return events + self._finish()
        state.phase = Phase.VOTE
        return [*events, *scenes.vote_scene(state)]

    def _finish(self) -> list[Event]:
        """Révélation, souvenir du joueur et fermeture de l'étage."""
        state = self.state
        state.phase = Phase.FINISHED
        return [
            *scenes.reveal_scene(state),
            Event("memory", state.player, text=narrative.memory(state.player)),
            Event("floor_finished", data={"success": bool(state.success)}),
        ]

    # ------------------------------------------------------------ textes

    def _decision_text(self, action: str) -> str:
        """Phrase du bilan : ce que le joueur a fait, et de quel document il s'agit."""
        verb, target = actions.split(action)
        if self.state.phase is Phase.DESK and target:
            return narrative.desk_decision(verb, self.state.document(target))
        return self._describe(action).label

    def _describe(self, action: str) -> Option:
        """Associe à une action son texte et son lieu. Les phrases sont dans `narrative`."""
        state = self.state
        verb, target = actions.split(action)
        if verb == actions.WAIT:
            return Option(action, *narrative.wait_text(), "none")
        if verb == actions.VOTE:
            return Option(action, *narrative.vote_text(state, target), "none", target)
        if target:
            texts = narrative.desk_text(state, verb, state.document(target))
            return Option(action, *texts, "desk", document=target)
        place = PLACES.get(verb, "none")
        owner = state.subject_of[state.player]
        return Option(action, *narrative.file_text(state, verb), place, owner)
