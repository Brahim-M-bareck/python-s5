"""Outils communs aux étages : typographie, points et confiance."""

from dataclasses import dataclass, field
from random import Random

import pytest

from axiome.features.challenges_floors.common.bonds import Bonds, PointChange, impression
from axiome.features.challenges_floors.common.characters import of
from axiome.features.challenges_floors.common.text import amount, signed, typeset, typeset_all


@dataclass
class Limits:
    """Configuration minimale."""

    trust_min: int = -3
    trust_max: int = 3


@dataclass
class Group(Bonds):
    """Trois personnages, sans aucun étage autour."""

    config: Limits = field(default_factory=Limits)
    rng: Random = field(default_factory=lambda: Random(1))
    points: dict[str, int] = field(default_factory=lambda: {"a": 1, "b": 5, "c": 1})
    ledger: list[PointChange] = field(default_factory=list)
    trust: dict[frozenset[str], int] = field(
        default_factory=lambda: {frozenset("ab"): 2, frozenset("ac"): -1, frozenset("bc"): 0}
    )


def test_typeset_uses_french_typography_and_keeps_hours_and_ids() -> None:
    assert typeset("« L'heure ? » 03:17 !") == "«\u00a0L’heure\u00a0?\u00a0» 03:17\u00a0!"
    assert typeset_all({"id": "deposit:doc_1", "list": ["d'ici", 3, None, True]}) == {
        "id": "deposit:doc_1",
        "list": ["d’ici", 3, None, True],
    }


def test_numbers_are_written_in_french() -> None:
    assert (amount(1), amount(2)) == ("1 point", "2 points")
    assert (signed(1), signed(0), signed(-1)) == ("+1", "0", "−1")


def test_points_never_go_below_zero_and_report_the_real_loss() -> None:
    group = Group()
    event = group.change_points("a", -3, "test")
    assert group.points["a"] == 0
    assert (event.data["delta"], event.data["total"]) == (-1, 0)


def test_account_explains_every_real_change() -> None:
    group = Group()
    for delta in (2, -9, -1):  # la dernière ne retire rien : elle n'est pas notée
        group.change_points("b", delta, "why")
    account = group.points_account("b", before=5, reasons={"why": "parce que"})
    assert account == {
        "before": 5,
        "after": 0,
        "changes": [{"delta": 2, "reason": "parce que"}, {"delta": -7, "reason": "parce que"}],
    }


def test_elision_before_a_vowel() -> None:
    assert [of(who) for who in ("victor", "adrian", "emma")] == ["de Victor", "d'Adrian", "d'Emma"]


def test_trust_is_symmetric_and_bounded() -> None:
    group = Group()
    group.change_trust("b", "a", 9)
    assert group.trust_between("a", "b") == group.trust_between("b", "a") == 3
    assert group.total_trust("a") == 2


def test_pick_lowest_applies_each_criterion_in_order() -> None:
    group = Group()
    assert group.pick_lowest("abc", group.points.__getitem__, group.total_trust) == "c"


@pytest.mark.parametrize(
    ("trust", "expected"),
    [(3, "ALLY"), (1, "ALLY"), (0, "NEUTRAL"), (-1, "WARY"), (-2, "HOSTILE"), (-3, "HOSTILE")],
)
def test_only_an_impression_leaves_the_server(trust: int, expected: str) -> None:
    assert impression(trust) == expected
