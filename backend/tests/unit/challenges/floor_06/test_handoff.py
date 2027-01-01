"""Ce que l'étage 6 laisse à l'étage 7."""

from axiome.features.challenges_floors.floor_06.handoff import carry_to_floor_seven

from .helpers import game, quiet_agents


def test_protection_does_not_cross_floors_but_tokens_and_flags_do(monkeypatch):
    quiet_agents(monkeypatch)
    g = game("emma", integrity={"adrian": 30}, tokens={"emma": 2})
    g.play("token:adrian")
    while not g.finished:
        g.play("wait")
    carry = carry_to_floor_seven(g.state)
    emma = carry["characters"]["emma"]
    assert emma["inventory"] == {"protection_token": 1} and emma["integrity"] == 65
    assert "protection" not in str(carry["characters"]).replace("protection_token", "")
    assert carry["flags"]["f05.all_reached"] is True
    assert carry["flags"]["f06.rescues"] == ["adrian"]
    assert carry["flags"]["f06.emergency_exit"] is True
