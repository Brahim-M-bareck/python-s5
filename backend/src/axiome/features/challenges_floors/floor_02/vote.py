"""Vote secret après un échec, à trois ou quatre survivants.

Celui qui a déposé le faux et celui qui l'a signé commencent avec une voix contre eux.
Rompre la parole donnée pendant le défi 1 est possible, mais coûte un point et se voit.
"""

from . import scenes
from .actions import VOTE, compose
from .state import Event, FloorTwoState


def legal_actions(state: FloorTwoState, who: str) -> list[str]:
    """On peut voter contre n'importe quel autre survivant."""
    return [compose(VOTE, other) for other in state.survivors if other != who]


def resolve(state: FloorTwoState, ballots: dict[str, str]) -> list[Event]:
    """Compte les voix, révèle les paroles rompues et élimine une personne.

    Les paroles rompues passent avant la chute : après elle, la personne tombée ne fait plus
    rien. Le détail des votes reste secret : seuls les totaux sont annoncés.
    Égalité : la moins appréciée, puis la moins riche, puis un tirage au sort.
    """
    votes = state.first_votes()
    for target in ballots.values():
        votes[target] += 1
    state.votes_received = votes

    gone = state.pick_lowest(
        state.survivors, lambda c: -votes[c], state.total_trust, lambda c: state.points[c]
    )
    state.eliminated = gone
    events = [Event("votes_counted", data={"votes": votes})]
    for voter, target in ballots.items():
        if (voter, target) in state.word_given:
            state.word_broken.add(voter)
            events.append(Event("word_broken", voter, target))
            events.append(state.change_points(voter, -state.config.broken_word_cost, "word"))
    return events + scenes.fall_scene(state, gone)
