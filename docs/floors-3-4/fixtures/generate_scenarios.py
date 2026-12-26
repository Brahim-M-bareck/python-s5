#!/usr/bin/env python3
"""Generate the 10 floor-2 -> floor-3 transition TEST fixtures.

Each file is a neighbour-contract payload (see LOCAL-RULES.md) explicitly
labelled as test data: floor 2 is not implemented in this branch.
Run: python3 docs/floors-3-4/fixtures/generate_scenarios.py
"""

import copy
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BASE = json.loads((HERE / "floor2-output.fixture.json").read_text())


def char(cid, integrity=100, credits=5, relations=None, inventory=None):
    return {"id": cid, "integrity": integrity, "credits": credits, "energy_cells": 0,
            "inventory": inventory or {}, "eliminated": False, "relations": relations or {}}


def all_chars(victor_cr=8, victor_int=92, lena_cr=3, adrian_cr=11, adrian_int=88, emma_cr=6):
    return [
        char("victor", victor_int, victor_cr, {"lena": {"trust": 72, "suspicion": 5},
                                               "adrian": {"trust": 30, "suspicion": 45},
                                               "emma": {"trust": 58}}),
        char("lena", 100, lena_cr, {"victor": {"trust": 41, "suspicion": 20},
                                    "adrian": {"trust": 25, "suspicion": 35},
                                    "emma": {"trust": 60}}),
        char("adrian", adrian_int, adrian_cr, {"victor": {"trust": 48},
                                               "lena": {"trust": 52}, "emma": {"trust": 44}}),
        char("emma", 100, emma_cr, {"victor": {"trust": 64}, "lena": {"trust": 66},
                                    "adrian": {"trust": 38, "suspicion": 25}}),
    ]


def mem(fulfilled=None, betrayed=None, suffered=0):
    return {"fulfilled_by": fulfilled or {}, "betrayed_by": betrayed or {},
            "betrayals_suffered": suffered}


SCENARIOS = {
    "s01-rich": dict(chars=all_chars(victor_cr=14),
                     memories={"victor": mem({"emma": 2}), "lena": mem({"emma": 1}, {"adrian": 1}, 1),
                               "adrian": mem(), "emma": mem({"victor": 1})}),
    "s02-poor": dict(chars=all_chars(victor_cr=0, victor_int=61, lena_cr=1, adrian_cr=2, emma_cr=1),
                     memories={"victor": mem(), "lena": mem(), "adrian": mem(), "emma": mem()}),
    "s03-alliance": dict(
        chars=all_chars(),
        memories={"victor": mem({"emma": 1}), "lena": mem({"emma": 3}),
                  "adrian": mem(), "emma": mem({"lena": 2, "victor": 1})}),
    "s04-betrayal": dict(
        chars=all_chars(),
        memories={"victor": mem({}, {"adrian": 2}, 2), "lena": mem({}, {"adrian": 1}, 1),
                  "adrian": mem(), "emma": mem({}, {"adrian": 1}, 1)}),
    "s05-secret-info": dict(
        chars=all_chars(),
        memories={"victor": mem({"emma": 1}), "lena": mem(), "adrian": mem(),
                  "emma": mem({"victor": 1})},
        private_notes={"emma": "Emma connait seule le code d'un terminal de l'etage 2 (TEST)."}),
    "s06-conflict": dict(
        chars=all_chars(),
        memories={"victor": mem({}, {"adrian": 2}, 2), "lena": mem({}, {"victor": 1}, 1),
                  "adrian": mem({}, {"emma": 1}, 1), "emma": mem({}, {"lena": 1}, 1)}),
    "s07-broken-promise": dict(
        chars=all_chars(),
        memories={"victor": mem({}, {"lena": 1}, 1), "lena": mem({"emma": 2}),
                  "adrian": mem(), "emma": mem({"victor": 2})}),
    "s08-unbalanced": dict(chars=all_chars(victor_cr=13, lena_cr=2, adrian_cr=4, emma_cr=9),
                           memories={"victor": mem(), "lena": mem(), "adrian": mem(), "emma": mem()}),
    "s09-favorable": dict(
        chars=all_chars(victor_cr=10, lena_cr=7, adrian_cr=8, emma_cr=9),
        memories={"victor": mem({"emma": 2, "lena": 1}), "lena": mem({"emma": 2, "victor": 1}),
                  "adrian": mem({"victor": 1}), "emma": mem({"victor": 1, "lena": 1})}),

    "s10-unfavorable": dict(
        chars=all_chars(victor_cr=1, victor_int=70, lena_cr=0, adrian_cr=1, adrian_int=75, emma_cr=0),
        memories={"victor": mem({}, {"adrian": 1, "lena": 1}, 2),
                  "lena": mem({}, {"victor": 1, "adrian": 1}, 2),
                  "adrian": mem({}, {"emma": 1}, 1), "emma": mem({}, {"adrian": 1}, 1)}),
}


def main() -> None:
    out = HERE / "scenarios"
    out.mkdir(exist_ok=True)
    for slug, spec in SCENARIOS.items():
        payload = copy.deepcopy(BASE)
        payload["_fixture"] = (f"TEST DATA ONLY - transition scenario '{slug}' (floor 2 not "
                               "implemented in this branch; values are not official results).")
        payload["characters"] = spec["chars"]
        payload["memories"] = spec["memories"]
        # Every character carries a DISTINCT private note from floors 1-2:
        # it must reach only that agent's observation, never the others'.
        defaults = {
            "victor": f"[{slug}] Victor connait seul un raccourci de l'etage 1 (TEST).",
            "lena": f"[{slug}] Lena a archive un document de l'etage 2 que personne d'autre n'a lu (TEST).",
            "adrian": f"[{slug}] Adrian a secretement promis une faveur a un contact (TEST).",
            "emma": f"[{slug}] Emma a entendu un aveu qu'elle n'a partage avec personne (TEST).",
        }
        defaults.update(spec.get("private_notes") or {})
        payload["private_notes"] = defaults
        (out / f"{slug}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1))
        print(slug)


if __name__ == "__main__":
    main()
