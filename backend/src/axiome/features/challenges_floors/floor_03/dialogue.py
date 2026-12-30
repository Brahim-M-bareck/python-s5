"""Floor-3 topics of the talk action: offer one's own clue, or ask for another's.

Each function changes the table and returns `(answer, text, clue)`: the answer recorded in both
memories, the line the target says, and the clue payload sent to the player (never the deception
flag, which stays in `PuzzleState.deceptive_givers`).
"""

from __future__ import annotations

from ..common.social.models import impression
from ..common.social.table import SocialTable
from .rules import CHARACTER_AR, CHARACTER_CLUE, COOPERATE, Floor3State, evaluate_clue_exchange

Reply = tuple[str, str, dict | None]


def offer_clue(table: SocialTable, state: Floor3State, target: str) -> Reply:
    player = table.player_role
    pname = CHARACTER_AR.get(player, player)
    if target in state.puzzle.shared_clue_with:
        return (
            "already_shared",
            "سبق أن شاركتني هذا التلميح. إن كنتَ تريد شيئاً مقابله، اطلبه مباشرة.",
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
    if target == "lena":
        text = f"أحسنتَ بتقديم الدليل أولاً يا {pname}. هذا ما كنتُ أنتظره — يمكنك الآن سؤالي عن معلومتي."
    elif target == "emma":
        text = f"شكراً لثقتك يا {pname}! سأخذ هذا بعين الاعتبار عند تبادل المعلومات."
    else:
        text = f"معلومة مثيرة للاهتمام يا {pname}. لن أضمن لك شيئاً بعد، لكنك كسبتَ انتباهي."
    return "accepted", text, {"shared_with": target, "hint": CHARACTER_CLUE[player]}


def request_clue(table: SocialTable, state: Floor3State, target: str) -> Reply:
    player = table.player_role
    pname = CHARACTER_AR.get(player, player)
    already = state.puzzle.clues_received.get(target)
    if already:
        return "repeated", f"سبق وأعطيتك معلومتي: «{already}».", {"from": target, "text": already}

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
        intro = {
            "lena": "أثبتَّ حسن نيتك، لذا سأشاركك ما لديّ بدقة: ",
            "emma": "بما أننا نتصرف بإنصاف، إليك تلميحي: ",
        }.get(target, "تفضّل هذه المعلومة — استخدمها بحكمة: ")
        return "shared", intro + clue_text, {"from": target, "text": clue_text}

    refusal = {
        "lena": "لن أعطيك معلومتي بلا مقابل أو دليل. شاركني تلميحك أولاً أو أثبت التزامك.",
        "emma": "لا أستطيع المجازفة الآن. أظهر تعاوناً حقيقياً وسأشاركك ما أعرف.",
    }.get(target, f"معلوماتي ليست مجانية يا {pname}. أثبت لي أولاً لماذا يجب أن أساعدك.")
    return "refused", refusal, None
