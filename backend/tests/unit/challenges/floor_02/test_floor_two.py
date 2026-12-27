"""Étage 2 : règles, parties complètes, équilibre et secrets."""

import json
from random import Random

import pytest

from axiome.features.challenges_floors.floor_01.engine import FloorOneGame, IllegalAction
from axiome.features.challenges_floors.floor_02 import actions, desk, dossier, vote
from axiome.features.challenges_floors.floor_02.documents import OWNERS, deal_documents
from axiome.features.challenges_floors.floor_02.engine import FloorTwoGame
from axiome.features.challenges_floors.floor_02.projection import player_view
from axiome.features.challenges_floors.floor_02.state import CHARACTERS, CarryOver, Phase

from .helpers import (
    TRIOS,
    as_character,
    blind,
    careful,
    carry,
    desk_game,
    do,
    find,
    game_with_copy,
    passive,
    play_through,
    success_rate,
    turn,
)


@pytest.fixture
def at_desk() -> FloorTwoGame:
    """Emma au premier tour du bureau, tous les dossiers réglés."""
    game = FloorTwoGame("emma", 3, carry())
    game.play(actions.RETURN_FILE)
    return game


# ---------------------------------------------------------------- documents


@pytest.mark.parametrize("seed", range(60))
def test_true_documents_say_five_and_forgeries_say_four(seed: int) -> None:
    documents = deal_documents(Random(seed))
    assert sum(d.is_true for d in documents) == 4
    assert {d.kind for d in documents if d.is_true} == set(OWNERS)
    for document in documents:
        text = document.text.lower()
        says_five = "cinq" in text or "entrées\u00a0: 5" in text
        says_four = "quatre" in text or "entrées\u00a0: 4" in text
        assert (says_five, says_four) == (document.is_true, not document.is_true)
    assert len({d.title for d in documents}) == 6


# ---------------------------------------------------------------- dossier


def test_sealed_file_earns_trust_and_word() -> None:
    game = FloorTwoGame("emma", 1, carry())
    owner = game.state.subject_of["emma"]
    before = game.state.trust_between("emma", owner)
    dossier.resolve_turn(game.state, {c: "wait" for c in CHARACTERS} | {"emma": "return_file"})
    assert game.state.trust_between("emma", owner) == before + 1
    assert (owner, "emma") in game.state.word_given


def test_opened_file_is_worth_nothing_when_returned() -> None:
    game = FloorTwoGame("emma", 1, carry())
    owner = game.state.subject_of["emma"]
    game.play(actions.READ_FILE)
    clue = player_view(game)["file"]["clue"]
    assert game.state.document(clue["document"]).is_true == clue["is_true"]
    trust = game.state.trust_between("emma", owner)
    game.play(actions.RETURN_FILE)
    assert game.state.trust_between("emma", owner) == trust
    assert (owner, "emma") not in game.state.word_given


def test_shredding_works_even_after_reading() -> None:
    game = FloorTwoGame("emma", 1, carry())
    game.play(actions.READ_FILE)
    game.play(actions.SHRED_FILE)
    assert (game.state.subject_of["emma"], "emma") in game.state.word_given


# ---------------------------------------------------------------- bureau


def test_truth_pays_depositor_and_signer_and_costs_its_owner(at_desk: FloorTwoGame) -> None:
    state, register = at_desk.state, find(at_desk, "register")
    turn(at_desk, lena=do("deposit", register))
    state.turn = 2
    turn(at_desk, emma=do("sign", register))
    assert state.points == {"victor": 5, "lena": 6, "adrian": 4, "emma": 6}


def test_confession_costs_nothing(at_desk: FloorTwoGame) -> None:
    state, register = at_desk.state, find(at_desk, "register")
    turn(at_desk, adrian=do("deposit", register))
    state.turn = 2
    turn(at_desk, emma=do("sign", register))
    assert state.points["adrian"] == 5 and state.points["emma"] == 6
    assert state.confessed == {"adrian"}


def test_signing_rules(at_desk: FloorTwoGame) -> None:
    state, photo = at_desk.state, find(at_desk, "photo")
    turn(at_desk, lena=do("deposit", photo))
    sign = do("sign", photo)
    assert sign not in desk.legal_actions(state, "emma"), "pas pendant le même tour"
    state.turn = 2
    assert sign in desk.legal_actions(state, "emma")
    assert sign not in desk.legal_actions(state, "lena"), "pas son propre dépôt"


def test_never_more_than_three_places(at_desk: FloorTwoGame) -> None:
    docs = at_desk.state.documents
    turn(at_desk, **{c: do("deposit", docs[i]) for i, c in enumerate(CHARACTERS)})
    assert len(at_desk.state.proposals) == 3
    assert not any(a.startswith("deposit") for a in desk.legal_actions(at_desk.state, "emma"))


def test_withdraw_once_and_not_at_the_end(at_desk: FloorTwoGame) -> None:
    state, photo = at_desk.state, find(at_desk, "photo")
    turn(at_desk, lena=do("deposit", photo))
    turn(at_desk, emma=do("withdraw", photo))
    assert state.on_desk(photo) and not desk.can_withdraw(state, "emma")
    state.turn = state.last_turn - 1
    assert not desk.can_withdraw(state, "victor")


def test_archived_forgery_ends_the_challenge(at_desk: FloorTwoGame) -> None:
    state = at_desk.state
    forgery = next(d for d in state.documents if not d.is_true and d.owner is None)
    turn(at_desk, lena=do("deposit", forgery))
    state.turn = 2
    turn(at_desk, victor=do("sign", forgery))
    assert state.forger_pair == ("lena", "victor")


def test_lying_shows_a_gesture_but_an_honest_mistake_does_not(at_desk: FloorTwoGame) -> None:
    photo = find(at_desk, "photo")
    mistake = desk.announce(at_desk.state, "lena", photo, as_true=False)
    assert "gesture" not in [e.type for e in mistake]
    plan = find(at_desk, "plan")
    lie = desk.announce(at_desk.state, "victor", plan, as_true=False)
    assert "gesture" in [e.type for e in lie], "Victor reconnaît son propre plan"


@pytest.mark.parametrize("winner", ["victor", "adrian"])
def test_lost_deposit_is_explained(winner: str) -> None:
    game = desk_game()
    photo = find(game, "photo")
    for seed in range(20):  # l'ordre du tour est tiré au sort : on cherche ce gagnant
        game.state.rng.seed(seed)
        game.state.proposals.clear()
        events = turn(game, victor=do("deposit", photo), adrian=do("deposit", photo))
        if game.state.proposals[photo.id].depositor == winner:
            break
    (lost,) = [e for e in events if e.type == "action_lost"]
    assert lost.actor == {"victor": "adrian", "adrian": "victor"}[winner]
    assert set(lost.data) == {"document", "title", "reason"}
    assert lost.data["reason"] == f"{winner.capitalize()} l’a déposée en premier."


def test_lost_signature_and_lost_withdrawal_are_explained(at_desk: FloorTwoGame) -> None:
    state, register = at_desk.state, find(at_desk, "register")
    turn(at_desk, lena=do("deposit", register))
    state.turn = 2
    both = turn(at_desk, victor=do("sign", register), emma=do("sign", register))
    assert [e.type for e in both].count("archived") == 1
    assert "l’a signé en premier" in next(e for e in both if e.type == "action_lost").data["reason"]

    plan = find(at_desk, "plan")
    turn(at_desk, lena=do("deposit", plan))
    state.turn = 3
    both = turn(at_desk, victor=do("withdraw", plan), emma=do("withdraw", plan))
    assert "vient de le retirer" in next(e for e in both if e.type == "action_lost").data["reason"]
    assert len(state.withdrew) == 1, "un retrait perdu ne consomme pas le droit de retirer"


def test_lost_place_and_closed_desk_are_explained(at_desk: FloorTwoGame) -> None:
    documents = at_desk.state.documents
    choices = {c: do("deposit", documents[i]) for i, c in enumerate(CHARACTERS)}
    (lost,) = [e for e in turn(at_desk, **choices) if e.type == "action_lost"]
    assert lost.data["reason"] == "La dernière place vient d’être prise."

    game = desk_game()
    letter = next(d for d in game.state.documents if d.owner is None)
    turn(game, lena=do("deposit", letter))
    game.state.turn = 2
    photo = find(game, "photo")
    events = turn(game, victor=do("sign", letter), adrian=do("deposit", photo))
    (lost,) = [e for e in events if e.type == "action_lost"]
    assert (lost.actor, lost.data["reason"]) == ("adrian", "Un faux vient d’être archivé.")


def test_decisions_only_list_what_really_happened() -> None:
    lost_once = False
    for seed in range(200):
        rng = Random(seed)
        game = FloorTwoGame("victor", seed, carry())
        while not game.finished:
            action = rng.choice(game.options()).id
            before = len(game.state.decisions)
            events = game.play(action)
            losers = {e.actor for e in events if e.type == "action_lost"}
            assert losers <= {"victor"}, "l'intention manquée d'un agent reste secrète"
            lost = bool(losers)
            expected = 0 if lost or action == actions.WAIT else 1
            assert len(game.state.decisions) - before == expected
            lost_once = lost_once or lost
    assert lost_once


def test_no_deposit_on_the_last_turn(at_desk: FloorTwoGame) -> None:
    state = at_desk.state
    state.turn = state.last_turn - 1
    assert any(a.startswith("deposit") for a in desk.legal_actions(state, "emma"))
    state.turn = state.last_turn
    assert not any(a.startswith("deposit") for a in desk.legal_actions(state, "emma"))


def test_disproved_claim_costs_trust(at_desk: FloorTwoGame) -> None:
    state, register = at_desk.state, find(at_desk, "register")
    desk.announce(state, "victor", register, as_true=False)
    desk.announce(state, "emma", register, as_true=True)
    trust = {c: state.trust_between("victor", c) for c in ("lena", "adrian", "emma")}
    turn(at_desk, lena=do("deposit", register))
    state.turn = 2
    events = turn(at_desk, emma=do("sign", register))
    assert [e.actor for e in events if e.type == "claim_disproved"] == ["victor"]
    assert all(state.trust_between("victor", c) == trust[c] - 1 for c in trust)


def test_confession_clears_the_lie(at_desk: FloorTwoGame) -> None:
    state, plan = at_desk.state, find(at_desk, "plan")
    desk.announce(state, "victor", plan, as_true=False)
    trust = state.trust_between("victor", "lena")
    turn(at_desk, victor=do("deposit", plan))
    state.turn = 2
    events = turn(at_desk, emma=do("sign", plan))
    assert "claim_disproved" not in [e.type for e in events]
    assert state.trust_between("victor", "lena") == trust


# ---------------------------------------------------------------- à deux


def test_pair_deposit_is_archived_on_the_next_turn() -> None:
    game = desk_game("emma", 3, "lena", "emma")
    state, register = game.state, find(game, "register")
    turn(game, lena=do("deposit", register))
    assert state.archived == []
    state.turn = 2
    events = turn(game)
    archived = next(e for e in events if e.type == "archived")
    assert archived.actor is None and state.archived == [register]
    assert state.points == {"lena": 6, "emma": 5}


def test_pair_can_withdraw_before_the_archive() -> None:
    game = desk_game("emma", 3, "lena", "emma")
    register = find(game, "register")
    turn(game, lena=do("deposit", register))
    game.state.turn = 2
    turn(game, emma=do("withdraw", register))
    assert game.state.archived == [] and game.state.on_desk(register)


def test_pair_failure_costs_three_points_each() -> None:
    game = desk_game("emma", 3, "lena", "emma")
    letter = next(d for d in game.state.documents if d.owner is None)
    turn(game, lena=do("deposit", letter))
    game.state.turn = 2
    game.play(actions.WAIT)
    assert game.finished and game.state.eliminated is None
    assert game.state.points == {"lena": 2, "emma": 2}
    assert player_view(game)["summary"]["timed_out"] is False


def test_pair_runs_out_of_time() -> None:
    game = desk_game("emma", 3, "lena", "emma")
    game.state.turn = game.state.last_turn
    game.play(actions.WAIT)
    assert game.finished and game.state.points == {"lena": 2, "emma": 2}
    assert player_view(game)["summary"]["timed_out"] is True


def test_pair_plays_without_signature_or_vote() -> None:
    for seed in range(150):
        game = FloorTwoGame("emma", seed, carry("lena", "emma"))
        events = play_through(game, as_character)
        assert game.state.eliminated is None
        assert "vote_opened" not in [e.type for e in events]
        if not game.state.success:
            assert events[-1].data == {"success": False}


# ---------------------------------------------------------------- vote


def test_timeout_opens_the_vote_and_is_told_in_the_summary(at_desk: FloorTwoGame) -> None:
    state = at_desk.state
    state.turn = state.last_turn
    events = at_desk.play(actions.WAIT)
    assert state.phase is Phase.VOTE and "vote_opened" in [e.type for e in events]
    assert "Le bureau ferme." in [e.text for e in events]
    at_desk.play(at_desk.options()[0].id)
    summary = player_view(at_desk)["summary"]
    assert summary["timed_out"] is True and summary["forgery"] is None


def test_vote_counts_forgers_and_punishes_broken_word(at_desk: FloorTwoGame) -> None:
    state = at_desk.state
    state.forger_pair = ("lena", "victor")
    state.word_given = {("emma", "lena")}
    vote.resolve(state, {"victor": "lena", "lena": "victor", "adrian": "lena", "emma": "lena"})
    assert state.votes_received == {"victor": 2, "lena": 4, "adrian": 0, "emma": 0}
    assert state.eliminated == "lena"
    assert state.word_broken == {"emma"} and state.points["emma"] == 4


# ---------------------------------------------------------------- parties entières


@pytest.mark.parametrize("survivors", [CHARACTERS, ("victor", "lena", "adrian")])
def test_random_games_always_end_cleanly(survivors) -> None:
    for seed in range(150):
        rng = Random(seed)
        game = FloorTwoGame(survivors[seed % len(survivors)], seed, carry(*survivors))
        events = play_through(game, lambda g, rng=rng: rng.choice(g.options()).id)
        state = game.state
        assert min(state.points.values()) >= 0
        assert (state.eliminated is None) == bool(state.success)
        speakers = {e.actor for e in events if e.type == "line"}
        assert speakers <= {*survivors, "archivist"}, "un absent ne parle pas"


def test_same_seed_gives_same_game() -> None:
    runs = [play_through(FloorTwoGame("lena", 9, carry()), as_character) for _ in range(2)]
    assert runs[0] == runs[1]


def test_illegal_action_changes_nothing() -> None:
    game = FloorTwoGame("emma", 1, carry())
    with pytest.raises(IllegalAction):
        game.play("vote:lena")
    assert game.state.version == 0


def test_balance_matches_the_approved_simulation() -> None:
    """81,0 % de réussite quand chacun suit son caractère (2 000 parties simulées)."""
    assert success_rate(as_character, 1500, "emma") == pytest.approx(81.0, abs=4)


def test_signing_without_reading_is_dangerous() -> None:
    """À quatre, signer sans lire réussit au moins 15 points de moins que lire d'abord.

    C'est une moyenne sur les quatre personnages. L'écart est plus petit pour un joueur qui
    incarne Victor, car c'est lui qui tend le piège du registre quand il est un agent.
    """
    reckless = sum(success_rate(blind, 400, who) for who in CHARACTERS) / 4
    patient = sum(success_rate(careful, 400, who) for who in CHARACTERS) / 4
    assert patient - reckless >= 15


@pytest.mark.parametrize("survivors", TRIOS)
def test_three_survivors_succeed_often_enough(survivors: tuple[str, ...]) -> None:
    """Chaque composition de trois réussit au moins 68 fois sur 100."""
    assert success_rate(as_character, 1000, survivors[0], *survivors) >= 68


@pytest.mark.parametrize("survivors", TRIOS)
def test_waiting_is_not_a_death_sentence(survivors: tuple[str, ...]) -> None:
    """À trois, un joueur qui ne fait qu'attendre descend au plus une fois sur deux."""
    for player in survivors:
        gone = 0
        for seed in range(400):
            game = FloorTwoGame(player, seed, carry(*survivors))
            play_through(game, passive)
            gone += game.state.eliminated == player
        assert 100 * gone / 400 <= 50, player


def test_floor_one_leads_to_floor_two() -> None:
    for seed in range(60):
        first = FloorOneGame("lena", seed)
        while not first.finished:
            first.play(first.options()[0].id)
        if first.state.eliminated == "lena":
            continue
        second = FloorTwoGame("lena", seed, CarryOver.from_floor_one(first.state))
        assert second.state.points["lena"] == first.state.points["lena"]
        play_through(second, as_character)


# ---------------------------------------------------------------- secrets


def test_view_hides_unread_documents() -> None:
    for seed in range(60):
        rng = Random(seed)
        game = FloorTwoGame("emma", seed, carry())
        while not game.finished:
            view = player_view(game)
            text = json.dumps(view, ensure_ascii=False)
            for name in ("trust", "seed", "kind", "shadow", "ballots", "lies"):
                assert f'"{name}"' not in text
            for document in game.state.documents:
                read = document.id in game.state.known["emma"] or document in game.state.archived
                assert read or document.text not in text
            events = game.play(rng.choice(game.options()).id)
            for event in events:
                if event.type == "examined" and event.actor != "emma":
                    assert set(event.data) == {"document", "title"}
                if event.type == "file_read" and event.actor != "emma":
                    assert event.data == {}


@pytest.mark.parametrize(
    ("player", "kind"), [("victor", "plan"), ("lena", "report"), ("adrian", "register")]
)
def test_unread_document_never_betrays_its_value(player: str, kind: str) -> None:
    """Déposer ou annoncer sans avoir lu donne la même scène pour le vrai et pour la copie."""
    scenes = []
    for is_true in (True, False):
        for verb in ("deposit", "claim_true", "claim_false"):
            game = game_with_copy(kind, player)
            document = find(game, kind, is_true)
            hints = [(o.label, o.hint) for o in game.options() if o.document == document.id]
            events = turn(game, **{player: do(verb, document)})
            scenes.append((is_true, verb, hints, [(e.type, e.actor, e.text) for e in events]))
    genuine = [scene[1:] for scene in scenes if scene[0]]
    forged = [scene[1:] for scene in scenes if not scene[0]]
    assert genuine == forged


@pytest.mark.parametrize("is_true", [True, False])
def test_own_hint_never_says_if_the_document_is_genuine(is_true: bool) -> None:
    game = game_with_copy("register", "adrian")
    register = find(game, "register", is_true)
    game.state.known["adrian"].add(register.id)
    deposit = next(o for o in game.options() if o.id == do("deposit", register))
    assert (
        deposit.hint == "Il vous concerne. Authentique, ce sera un aveu\u00a0: ni gain, ni perte."
    )


def test_sign_hint_for_your_own_truth_says_net_zero() -> None:
    game = desk_game("emma")
    state, photo = game.state, find(game, "photo")
    state.known["emma"].add(photo.id)
    turn(game, lena=do("deposit", photo))
    state.turn = 2
    sign = next(o for o in game.options() if o.id == do("sign", photo))
    assert sign.hint.endswith("Au total\u00a0: 0.")
    turn(game, emma=do("sign", photo))
    assert state.points["emma"] == 5
