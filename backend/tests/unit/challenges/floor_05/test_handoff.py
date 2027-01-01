"""Ce que l'étage 5 laisse à l'étage 6 : D11, intégrité, inventaire et drapeaux `f05.*`."""

from axiome.features.challenges_floors.floor_05.handoff import carry_to_floor_six

from .helpers import cooperative_action, game


def test_carry_keeps_integrity_inventory_relations_and_flags():
    g = game("lena", relations={"lena": {"adrian": {"trust": 20, "hostility": 70}}})
    while not g.finished:
        g.play(cooperative_action(g))
    carry = carry_to_floor_six(g.state)
    lena = carry["characters"]["lena"]
    assert lena["relations"]["adrian"]["hostility"] == 70
    assert carry["characters"]["emma"]["inventory"] == {"protection_token": 1}
    assert carry["flags"]["f05.all_reached"] is True
    assert carry["flags"]["f05.emergency_exit"] is False
    assert carry["flags"]["f05.lies"]  # Victor a menti à la zone B


def test_carry_after_timeout_marks_the_emergency_exit():
    g = game("emma", ("lena", "emma"))
    g.state.config = type(g.state.config)(max_turns=1)
    g.play("wait")
    carry = carry_to_floor_six(g.state)
    assert carry["flags"]["f05.emergency_exit"] is True
    assert carry["flags"]["f05.all_reached"] is False
    assert carry["characters"]["victor"]["eliminated"] is True
    assert carry["characters"]["emma"]["integrity"] == 75
