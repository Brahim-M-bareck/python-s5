"""Floor-3 topics of the talk action: offer one's own clue, or ask for another's.

Lines are French source text (`tr` templates); the router translates them. Each function
changes the table and returns `(answer, text, clue)`: the answer recorded in both
memories, the line the target says, and the clue payload sent to the player (never the deception
flag, which stays in `PuzzleState.deceptive_givers`).
"""

from __future__ import annotations

from ..common.characters import first_name
from ..common.social.models import impression
from ..common.social.table import SocialTable
from ..common.text import tr
from .rules import CHARACTER_CLUE, COOPERATE, Floor3State, evaluate_clue_exchange

Reply = tuple[str, str, dict | None]


def offer_clue(table: SocialTable, state: Floor3State, target: str) -> Reply:
    player = table.player_role
    name = first_name(player)
    if target in state.puzzle.shared_clue_with:
        return (
            "already_shared",
            "Tu m'as déjà donné cet indice. Si tu veux quelque chose en échange, demande-le.",
            None,
        )
    state.puzzle.shared_clue_with.add(target)
    state.puzzle.clue_conversation_topics.add(f"offered:{target}")
    relation = table.chars[target].relation_to(player)
    relation.apply(d_trust=12, d_suspicion=-6)
    # Owner-approved option 1 (LOCAL-RULES.md): offering one's own clue clears only THIS
    # character's hostility toward the player, so a HOSTILE carry-over is not a dead end.
    if impression(relation) == "HOSTILE":
        relation.hostility = 0
    table.memories[target].note_fulfilled(player)
    table.events.append({
        "type": "FLOOR3_CLUE_OFFERED",
        "from": player,
        "to": target,
        "audience": sorted({player, target}),
    })
    text = {
        "lena": tr(
            "Bien joué, {name} : la preuve d'abord. C'est ce que j'attendais. "
            "Tu peux maintenant me demander mon indice.",
            name=name,
        ),
        "emma": tr(
            "Merci de ta confiance, {name} ! J'en tiendrai compte quand on échangera nos indices.",
            name=name,
        ),
    }.get(target) or tr(
        "Information intéressante, {name}. Je ne promets rien encore, mais tu as mon attention.",
        name=name,
    )
    return "accepted", text, {"shared_with": target, "hint": CHARACTER_CLUE[player]}


def request_clue(table: SocialTable, state: Floor3State, target: str) -> Reply:
    player = table.player_role
    name = first_name(player)
    already = state.puzzle.clues_received.get(target)
    if already:
        text = tr("Je t'ai déjà donné mon indice : « {clue} »", clue=already)
        return "repeated", text, {"from": target, "text": already}

    cooperated = any(votes.get(player) == COOPERATE for votes in state.votes_by_turn.values())
    outcome, clue_text, is_deceptive, position = evaluate_clue_exchange(
        target=target,
        target_char=table.chars[target],
        target_memory=table.memories[target],
        requester_id=player,
        requester_char=table.chars[player],
        floor3_turn=state.turn,
        player_shared_clue_with=state.puzzle.shared_clue_with,
        player_cooperated_this_floor=cooperated,
    )
    if outcome in ("shared_true", "deceived") and clue_text:
        state.puzzle.clues_received[target] = clue_text
        if is_deceptive:
            state.puzzle.deceptive_givers.add(target)
        if position is not None:
            state.puzzle.known_positions.add(position)
        state.puzzle.clue_conversation_topics.add(f"clue:{target}")
        table.events.append({
            "type": "FLOOR3_CLUE_RECEIVED",
            "from": target,
            "to": player,
            "audience": [player],  # private to the receiver; never reveals a lie
        })
        line = {
            "lena": "Tu as prouvé ta bonne foi, alors voici exactement ce que je sais : {clue}",
            "emma": "Puisque nous jouons franc jeu, voici mon indice : {clue}",
        }.get(target, "Prends cette information, et sers-t'en avec prudence : {clue}")
        return "shared", tr(line, clue=clue_text), {"from": target, "text": clue_text}

    refusal = {
        "lena": "Pas d'indice sans contrepartie ni preuve. Donne d'abord le tien, ou prouve ton "
        "engagement.",
        "emma": "Je ne peux pas prendre ce risque maintenant. Montre une vraie coopération et je "
        "partagerai ce que je sais.",
    }.get(target) or tr(
        "Mes informations ne sont pas gratuites, {name}. Prouve-moi d'abord pourquoi je devrais "
        "t'aider.",
        name=name,
    )
    return "refused", refusal, None
