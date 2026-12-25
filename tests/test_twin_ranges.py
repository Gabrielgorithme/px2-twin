"""TWIN-RANGES: the ranges file is the study's own runs, no nominal value moves, and the measured-point format holds.
The page's side (nothing at rest, the note on click, readings on the draw curve) is px2_twin/web/3d/test_ranges.py."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from px2_twin.api import ranges as R

REPO = Path(__file__).resolve().parents[1]
EXAMPLE = REPO / "tests" / "data" / "measured_points_example.json"
DATA = json.loads(R.RANGES.read_text(encoding="utf-8"))
RUNS = json.loads((REPO / "docs/twin/RANGES/runs.json").read_text(encoding="utf-8"))
MAIN = {"latch_force", "stored_energy", "hand_force", "limb_strain", *(f"bolt_{k}_{g}" for k in ("speed", "energy") for g in (154, 190, 250, 400))}


def test_data_file_is_the_study_on_its_own_runs():
    from docs.twin.RANGES import study

    assert json.loads(json.dumps(study.post(RUNS["rows"], RUNS["commit"]))) == DATA
    assert re.fullmatch(r"[0-9a-f]{40}", DATA["commit"]) and DATA["command"] == study.COMMAND
    want = {("nominal", 0.0)} | {(k, d) for k, b in study.INPUTS.items() for d in b["runs"]}
    assert {(r["input"], r["change"]) for r in RUNS["rows"]} == want  # one run per input and side
    # a truncated draw curve (the limb root's table, study.py) never feeds a range: whole stroke, smooth, no solver check failed
    for r in RUNS["rows"]:
        d = [p[0] for p in r["curve"]]
        assert min(d) < 5.0 < 135.0 < max(d), (r["input"], r["change"])
        assert not {"draw_work_energy", "shot_dynamics_energy_conserved"} & set(r["not_pass"]), (r["input"], r["change"])
    # each output answers in proportion: the two sides of a two-sided band are opposite and alike
    for k in ("limb_E", "limb_t", "cable_L", "slider_mu", "tip_mass"):
        for o, v0 in DATA["outputs"].items():
            a, b = (DATA["slopes"][k][o][d] for d in sorted(DATA["slopes"][k][o], key=float))
            assert abs(a + b) < 0.25 * abs(a - b) + 1e-3 * v0["value"], (k, o, a, b)


def test_every_main_output_has_a_range_a_source_and_a_largest_contributor():
    assert set(DATA["outputs"]) == MAIN
    known = {**DATA["inputs"], **DATA["not_in_model"]}
    for k, b in known.items():
        assert b["source"] and b["label"] in ("assumed", "simulated", "measured"), k
        assert (REPO / re.match(r"[\w./-]+\.(md|json)", b["source"])[0]).exists(), k
    for k, o in DATA["outputs"].items():
        assert o["low"] < o["likely"] < o["high"], k
        wide = {c["id"]: max(c["low"], c["best"], c["high"]) - min(c["low"], c["best"], c["high"]) for c in o["contributors"]}
        assert set(wide) <= set(known) and o["largest"] == max(wide, key=wide.get), k
        assert o["label"] == "assumed", k  # a range on assumed bands is never called simulated or measured


def test_the_directions_are_the_ones_physics_gives():
    s = DATA["slopes"]
    up = lambda i, o: s[i][o][max(s[i][o], key=float)]  # noqa: E731  change at the band's upper run
    assert up("limb_E", "latch_force") > 0 > up("cable_L", "latch_force") and up("primary_L", "stored_energy") < 0
    assert up("slider_mu", "hand_force") > 0 == up("slider_mu", "latch_force") and up("cord_EA", "bolt_speed_190") > 0 > up("tip_mass", "bolt_speed_190")
    assert -2e-3 < up("limb_E", "limb_strain") < 0  # a stiffer limb pulls harder, the strings stretch more, the limb bends a little less
    # thin beam: force goes with E, and with thickness cubed
    f0 = DATA["outputs"]["latch_force"]["value"]
    assert up("limb_E", "latch_force") / f0 == pytest.approx(2 / 35, rel=0.05)
    assert up("limb_t", "latch_force") / f0 == pytest.approx(0.03, rel=0.15)


def test_the_study_feeds_no_simulation():
    for sub in ("core", "sims", "twin", "effort"):
        for p in (REPO / "px2_twin" / sub).rglob("*.py"):
            t = p.read_text(encoding="utf-8")
            assert "output_ranges" not in t and "measured_points" not in t, p


def test_measured_points_format():
    got = R.measured_points(path=EXAMPLE)
    assert not got["problems"] and [p["kind"] for p in got["points"]] == ["draw_force"] * 3 + ["bolt_speed", "hand_force"]
    assert [p["way"] for p in got["points"][:3]] == ["pull", "pull", "let_down"] and all(p["label"] == "measured" for p in got["points"])
    assert R.measured_points("p2_pick", EXAMPLE)["points"] == []  # a reading belongs to one build
    real = R.measured_points()
    assert not real["problems"], real  # the file in the repository is well formed, empty or not


@pytest.mark.parametrize("change, word", [({"kind": "speed"}, "kind"), ({"force_N": "300"}, "force_N"), ({"force_N": float("nan")}, "force_N"),
                                          ({"draw_mm": -4}, "draw_mm"), ({"date": "10/01/2027"}, "date"), ({"tool": ""}, "tool"), ({"way": "up"}, "way"), ({"draw_cm": 10}, "draw_cm")])
def test_a_bad_point_is_left_out_and_named(tmp_path, change, word):
    good = {"kind": "draw_force", "draw_mm": 100, "force_N": 300, "date": "2027-01-10", "tool": "luggage scale"}
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"points": [good, {**good, **change}]}), encoding="utf-8")
    got = R.measured_points(path=p)
    assert len(got["points"]) == 1 and len(got["problems"]) == 1 and word in got["problems"][0] and "point 2" in got["problems"][0]


def test_an_unreadable_or_missing_file_never_stops_the_page(tmp_path):
    p = tmp_path / "m.json"
    assert R.measured_points(path=p) == {"points": [], "problems": []}
    for t in ("{", "[]", '{"points": 3}'):
        p.write_text(t, encoding="utf-8")
        assert R.measured_points(path=p)["points"] == [] and "cannot be read" in R.measured_points(path=p)["problems"][0]


def test_endpoint():
    from px2_twin.api.server import twin_ranges

    a = twin_ranges("p2_sized")
    assert a["ranges"]["outputs"] == DATA["outputs"] and set(a["measured"]) == {"points", "problems"}
    assert twin_ranges("p2_pick")["ranges"] is None  # no other build borrows these ranges
