"""Seuls le verdict et la personne condamnée s'ajoutent aux drapeaux entrants."""

from copy import deepcopy

import pytest

from axiome.features.challenges_floors.floor_07.handoff import carry_to_floor_eight

from .helpers import CHARACTERS, game, quiet_agents, to_ballot


@pytest.mark.parametrize("convicted", [False, True])
def test_handoff_preserves_previous_flags_resources_and_relations_without_ballots(
    monkeypatch, convicted
):
    quiet_agents(
        monkeypatch,
        votes={w: "accuse:emma:f5el" for w in CHARACTERS if w != "emma"} if convicted else {},
    )
    g = game(lies=(("emma", "lena"),), integrity=30)
    old_flags = deepcopy(g.state.flags)
    old_relations = {w: deepcopy(m.relations) for w, m in g.state.members.items()}
    g.play("present_evidence:f5el")
    to_ballot(g)
    g.play("abstain")
    outgoing = carry_to_floor_eight(g.state)
    assert outgoing["flags"] == {
        **old_flags,
        "f07.verdict": "convicted" if convicted else "no_verdict",
        "f07.convicted": "emma" if convicted else None,
    }
    for who, m in g.state.members.items():
        got = outgoing["characters"][who]
        assert got["integrity"] == m.integrity and got["credits"] == m.credits
        assert got["eliminated"] == m.eliminated and got["inventory"] == m.inventory
        assert got["relations"] == {w: vars(r) for w, r in old_relations[who].items()}
    assert "votes" not in str(outgoing) and "tally" not in str(outgoing)
    outgoing["flags"]["f05.lies"].clear()
    outgoing["characters"]["emma"]["inventory"].clear()
    assert g.state.flags == old_flags and g.state.members["emma"].inventory
