"""Étage 2 : une épreuve par priorité de chaque personnage, puis leurs votes."""

import pytest

from axiome.features.challenges_floors.floor_02 import agents, desk
from axiome.features.challenges_floors.floor_02.engine import FloorTwoGame
from axiome.features.challenges_floors.floor_02.state import CHARACTERS, Proposal

from .helpers import TRIOS, as_character, carry, desk_game, do, find, game_with_copy, play_through


def choice(game: FloorTwoGame, who: str) -> str:
    """Action choisie, toujours permise par les règles."""
    action = agents.choose_desk_action(game.state, who)
    assert action in desk.legal_actions(game.state, who)
    return action


def read(game: FloorTwoGame, who: str, *documents) -> None:
    """Ce personnage a déjà examiné ces documents."""
    game.state.known[who] |= {d.id for d in documents}


def read_all_but(game: FloorTwoGame, who: str, *documents) -> None:
    """Ce personnage a tout examiné, sauf ces documents."""
    read(game, who, *[d for d in game.state.documents if d not in documents])


def propose(game: FloorTwoGame, document, depositor: str) -> None:
    """Document déposé au tour précédent, donc prêt à être signé."""
    game.state.proposals[document.id] = Proposal(document, depositor, game.state.turn - 1)
    game.state.ever_proposed.add(document.id)


def at_turn(number: int, *survivors: str) -> FloorTwoGame:
    """Bureau au tour demandé."""
    game = desk_game("emma" if not survivors else survivors[0], 3, *survivors)
    game.state.turn = number
    return game


# ---------------------------------------------------------------- dossier


@pytest.mark.parametrize(
    ("who", "expected"),
    [
        ("victor", "keep_file"),
        ("lena", "return_file"),
        ("adrian", "return_file"),
        ("emma", "return_file"),
    ],
)
def test_file_choice(who: str, expected: str) -> None:
    game = FloorTwoGame("emma", 1, carry())
    assert agents.choose_file_action(game.state, who) == expected
    game.state.fates[who] = "kept"
    assert agents.choose_file_action(game.state, who) == "wait"


# ---------------------------------------------------------------- Victor


def test_victor_first_denies_a_plan() -> None:
    game = at_turn(1)
    first_plan = next(d for d in game.state.documents if d.kind == "plan")
    assert choice(game, "victor") == do("claim_false", first_plan)


def test_victor_withdraws_a_plan_deposited_by_someone_else() -> None:
    game = at_turn(3)
    plan = find(game, "plan")
    propose(game, plan, "lena")
    assert choice(game, "victor") == do("withdraw", plan)


def test_victor_never_withdraws_his_own_confession() -> None:
    game = at_turn(3)
    plan = find(game, "plan")
    propose(game, plan, "victor")
    assert choice(game, "victor") != do("withdraw", plan)
    for survivors in TRIOS:
        for seed in range(150):
            events = play_through(FloorTwoGame(survivors[0], seed, carry(*survivors)), as_character)
            confessions = set()
            for event in events:
                document = event.data.get("document")
                if (event.type, event.actor) == ("deposited", "victor") and str(
                    event.data["title"]
                ).startswith("Plan"):
                    confessions.add(document)
                if (event.type, event.actor) == ("withdrawn", "victor"):
                    assert document not in confessions


def trap_game() -> FloorTwoGame:
    """Partie où le registre a une copie et où Victor est d'humeur à tendre un piège."""
    game = game_with_copy("register")
    game.state.victor_sets_trap = True
    game.state.turn = 2
    return game


def test_victor_studies_one_register_then_deposits_the_forged_one() -> None:
    game = trap_game()
    copies = [d for d in game.state.reading_order["victor"] if d.kind == "register"]
    assert choice(game, "victor") == do("examine", copies[0])
    read(game, "victor", copies[0])
    forged = find(game, "register", False)
    assert choice(game, "victor") == do("deposit", forged), "il déduit la valeur de l'autre"
    game.state.ever_proposed.add(forged.id)
    assert choice(game, "victor") != do("deposit", forged), "une seule fois"


def test_victor_recovers_his_trap_in_time() -> None:
    for original_is_out in (True, False):
        game = trap_game()
        forged, original = find(game, "register", False), find(game, "register")
        read(game, "victor", forged)
        propose(game, forged, "victor")
        assert choice(game, "victor") != do("withdraw", forged), "il attend la réaction"
        if original_is_out:
            propose(game, original, "adrian")
        else:
            game.state.turn = desk.last_withdrawal(game.state)
        assert choice(game, "victor") == do("withdraw", forged)


def test_victor_confesses_late_if_a_place_is_free() -> None:
    game = at_turn(5)
    plan = find(game, "plan")
    assert choice(game, "victor") == do("deposit", plan)
    game.state.turn = 4
    assert choice(game, "victor") != do("deposit", plan)


def test_victor_signs_a_truth_he_has_read() -> None:
    game = at_turn(2)
    register = find(game, "register")
    propose(game, register, "lena")
    read(game, "victor", register)
    assert choice(game, "victor") == do("sign", register)


def test_victor_signs_blindly_when_late_unless_someone_objects() -> None:
    game = at_turn(5)
    game.state.archived.append(find(game, "plan"))  # il ne peut plus avouer
    register = find(game, "register")
    propose(game, register, "lena")
    assert choice(game, "victor") == do("sign", register)
    game.state.claims[register.id] = {"adrian": False}
    assert choice(game, "victor") != do("sign", register)


def test_victor_exposes_others() -> None:
    game = at_turn(2)
    register = find(game, "register")
    read(game, "victor", register)
    assert choice(game, "victor") == do("deposit", register)


def test_victor_examines_everything_but_the_plans() -> None:
    game = at_turn(2)
    others = [d for d in game.state.reading_order["victor"] if d.kind != "plan"]
    assert choice(game, "victor") == do("examine", others[0])
    game.state.archived += others
    assert choice(game, "victor") == "wait"


# ---------------------------------------------------------------- Lena


def test_lena_signs_what_she_verified_but_not_her_report() -> None:
    game = at_turn(2)
    report, register = find(game, "report"), find(game, "register")
    propose(game, report, "adrian")
    read(game, "lena", report, register)
    assert choice(game, "lena") != do("sign", report)
    propose(game, register, "adrian")
    assert choice(game, "lena") == do("sign", register)


def test_lena_denounces_a_forgery_once() -> None:
    game = at_turn(2)
    letter = next(d for d in game.state.documents if d.owner is None)
    read(game, "lena", letter)
    assert choice(game, "lena") == do("claim_false", letter)
    game.state.claims[letter.id] = {"emma": False}
    assert choice(game, "lena") != do("claim_false", letter)


@pytest.mark.parametrize("who", ["lena", "emma"])
def test_a_known_forgery_is_withdrawn_before_someone_signs_it(who: str) -> None:
    game = at_turn(3)
    letter = next(d for d in game.state.documents if d.owner is None)
    propose(game, letter, "adrian")
    assert choice(game, who) == do("examine", letter)
    read(game, who, letter)
    assert choice(game, who) == do("withdraw", letter)


def test_reading_one_copy_reveals_the_other() -> None:
    game = game_with_copy("plan")
    forged, original = find(game, "plan", False), find(game, "plan")
    assert not agents.Sight(game.state, "lena").has_read(original)
    read(game, "lena", forged)
    assert agents.Sight(game.state, "lena").has_read(original)


def test_lena_says_nothing_about_a_forged_report() -> None:
    game = game_with_copy("report")
    copy = find(game, "report", is_true=False)
    read(game, "lena", copy)
    assert choice(game, "lena") != do("claim_false", copy)


def test_lena_examines_proposals_before_anything_else() -> None:
    game = at_turn(2)
    register, photo = find(game, "register"), find(game, "photo")
    read(game, "lena", photo)
    propose(game, register, "adrian")
    assert choice(game, "lena") == do("examine", register)


def test_lena_deposits_the_truths_of_others() -> None:
    game = at_turn(2)
    photo = find(game, "photo")
    read(game, "lena", photo, find(game, "report"))
    assert choice(game, "lena") == do("deposit", photo)


def test_lena_checks_first_what_a_trusted_person_vouches_for() -> None:
    game = at_turn(2)
    order = game.state.reading_order["lena"]
    assert choice(game, "lena") == do("examine", order[0])
    game.state.claims[order[-1].id] = {"emma": True}
    assert choice(game, "lena") == do("examine", order[0]), "une inconnue ne suffit pas"
    game.state.change_trust("lena", "emma", 1)
    assert choice(game, "lena") == do("examine", order[-1])


# ---------------------------------------------------------------- Adrian


def test_adrian_deposits_the_original_when_a_copy_accuses_him() -> None:
    game = game_with_copy("register")
    copy, original = find(game, "register", False), find(game, "register")
    desk.resolve_turn(game.state, dict.fromkeys(CHARACTERS, "wait") | {"emma": do("deposit", copy)})
    assert choice(game, "adrian") == do("deposit", original)


def test_adrian_denies_his_register_once() -> None:
    game = at_turn(2)
    register = find(game, "register")
    propose(game, register, "lena")
    assert choice(game, "adrian") == do("claim_false", register)
    game.state.claims[register.id] = {"adrian": False}
    assert choice(game, "adrian") != do("claim_false", register)


def test_adrian_deposits_a_truth_he_has_read() -> None:
    game = at_turn(2)
    photo = find(game, "photo")
    read(game, "adrian", photo)
    assert choice(game, "adrian") == do("deposit", photo)


def test_adrian_rushes_on_his_day_only() -> None:
    game = at_turn(2)
    letter = next(d for d in game.state.documents if d.owner is None)
    game.state.adrian_rushes_on = 3
    assert choice(game, "adrian") != do("deposit", letter)
    game.state.turn = 3
    assert choice(game, "adrian") == do("deposit", letter)
    read(game, "adrian", letter)
    assert choice(game, "adrian") != do("deposit", letter), "il ne dépose pas un faux connu"


def test_adrian_trusts_the_word_of_an_ally() -> None:
    game = at_turn(2)
    photo = find(game, "photo")
    game.state.claims[photo.id] = {"emma": True}
    assert choice(game, "adrian") != do("deposit", photo), "à confiance neutre, il vérifie"
    game.state.change_trust("adrian", "emma", 1)
    assert choice(game, "adrian") == do("deposit", photo)


def test_adrian_deposits_blindly_when_late() -> None:
    game = at_turn(4)
    assert choice(game, "adrian").startswith("examine")
    game.state.turn = 5
    first = next(d for d in game.state.reading_order["adrian"] if d.kind != "register")
    assert choice(game, "adrian") == do("deposit", first)
    game.state.claims[first.id] = {"lena": False}
    assert choice(game, "adrian") != do("deposit", first), "quelqu'un l'a dit faux"


def test_adrian_signs_an_undisputed_truth() -> None:
    game = at_turn(2)
    photo = find(game, "photo")
    propose(game, photo, "lena")
    read(game, "adrian", photo)
    assert choice(game, "adrian") == do("sign", photo)
    game.state.claims[photo.id] = {"emma": False}
    assert choice(game, "adrian") != do("sign", photo)


def test_adrian_examines_proposals_then_the_rest() -> None:
    game = at_turn(2)
    assert choice(game, "adrian") == do("examine", game.state.reading_order["adrian"][0])
    photo = find(game, "photo")
    propose(game, photo, "lena")
    assert choice(game, "adrian") == do("examine", photo)


# ---------------------------------------------------------------- Emma


def test_emma_signs_any_truth_she_has_read_even_her_own() -> None:
    game = at_turn(2)
    photo = find(game, "photo")
    propose(game, photo, "lena")
    read(game, "emma", photo)
    assert choice(game, "emma") == do("sign", photo)


def test_emma_deposits_her_photo_late() -> None:
    game = at_turn(5)
    photo = find(game, "photo")
    assert choice(game, "emma") != do("deposit", photo)
    game.state.turn = 6
    assert choice(game, "emma") == do("deposit", photo)


def test_emma_examines_proposals_then_everything_but_the_photo() -> None:
    game = at_turn(2)
    order = [d for d in game.state.reading_order["emma"] if d.kind != "photo"]
    assert choice(game, "emma") == do("examine", order[0])
    propose(game, order[-1], "lena")
    assert choice(game, "emma") == do("examine", order[-1])


def test_emma_waits_before_exposing_others() -> None:
    game = at_turn(4)
    read_all_but(game, "emma")
    assert choice(game, "emma") == "wait"
    game.state.turn = 5
    truths = [d for d in game.state.reading_order["emma"] if d.is_true and d.kind != "photo"]
    assert choice(game, "emma") == do("deposit", truths[0])


# ---------------------------------------------------------------- poids des annonces


def test_a_claim_weighs_only_if_its_author_is_credible() -> None:
    game = desk_game()
    plan = find(game, "plan")
    game.state.claims[plan.id] = {"victor": False}
    assert agents.Sight(game.state, "adrian").called_false(plan)
    game.state.change_trust("adrian", "victor", -1)
    assert not agents.Sight(game.state, "adrian").called_false(plan), "il s'en méfie"

    liar = FloorTwoGame("emma", 3, carry(lies={("victor", "lena")}))
    plan = find(liar, "plan")
    liar.state.claims[plan.id] = {"victor": False}
    assert not agents.Sight(liar.state, "adrian").called_false(plan), "menteur de l'étage 1"


# ---------------------------------------------------------------- vote


def test_vote_keeps_a_given_word_even_against_a_deserter() -> None:
    game = FloorTwoGame("emma", 1, carry(left={("victor", "lena")}))
    assert agents.choose_vote(game.state, "lena") == "vote:victor"
    game.state.word_given = {("lena", "victor"), ("lena", "adrian")}
    assert agents.choose_vote(game.state, "lena") == "vote:emma"
    game.state.word_given |= {("lena", "emma")}
    assert agents.choose_vote(game.state, "lena") == "vote:victor", "plus aucune autre cible"


def test_victor_votes_against_the_richest() -> None:
    game = desk_game()
    game.state.points["adrian"] = 8
    assert agents.choose_vote(game.state, "victor") == "vote:adrian"


def test_lena_votes_against_the_forgers() -> None:
    game = desk_game()
    game.state.change_trust("lena", "emma", -2)
    assert agents.choose_vote(game.state, "lena") == "vote:emma"
    game.state.forger_pair = ("adrian", "victor")
    game.state.change_trust("lena", "adrian", -1)
    assert agents.choose_vote(game.state, "lena") == "vote:adrian"


def test_adrian_votes_against_who_lied_to_him() -> None:
    game = FloorTwoGame("emma", 1, carry(lies={("emma", "adrian")}))
    game.state.change_trust("adrian", "lena", -2)
    assert agents.choose_vote(game.state, "adrian") == "vote:emma"


def test_emma_votes_against_who_she_trusts_least() -> None:
    game = FloorTwoGame("emma", 1, carry(lies={("lena", "emma")}))
    game.state.change_trust("emma", "adrian", -1)
    assert agents.choose_vote(game.state, "emma") == "vote:adrian"
