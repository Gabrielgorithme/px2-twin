"""TWIN-TRUTH-FIX: the latch's margin at the rear stop, on the closer as drawn (docs/latch_margin/study.py). Since
CLOSER-IN-SIM that closer, and the midarm that stops the nut, are latch_contact's own."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from shapely.geometry import Polygon

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import latch_margin as L
from px2_twin.twin.build import build_design, load_definition

REPO = Path(__file__).resolve().parents[1]
DATA = json.loads((REPO / "docs/latch_margin/margin.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def design():
    return build_design(load_definition("p2_sized"))


def test_the_study_is_of_todays_latch(design):
    """A change to the trigger, the carriage, the lever or the CAD export asks for the study again (12 min)."""
    assert L.latch_key(design, load_snapshot()) in DATA["latch_keys"]
    rows = {c.id: c for c in L.margin_checks(design, load_snapshot())}
    assert rows["latch_turn_back_margin"].value == DATA["result"]["last_catch_mm"]
    other = design.model_copy(deep=True)
    other.latch.closer_offset_B = (0.1, 0.0)
    assert {c.value for c in L.margin_checks(other, load_snapshot())} == {"not solved for this latch"}


def test_the_drawn_closer_is_the_cads(design):
    """The pin the drift check reads in the CAD, on its slot's centre line at the stop, and latch_contact's own (it was 0.49 mm
    away, with an older bushing, until CLOSER-IN-SIM)."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg

    c = L.drawn_closer(design)
    assert math.dist(c["pin_C"], design.carriage.closer_rod_C) < 0.01
    assert design.carriage.zR + c["pin_C"][1] == pytest.approx(17.0, abs=0.01)
    x0, z0, x1, z1 = c["bush_C"].bounds
    # its flange is a plain round of 5.1 mm since CLOSER-CLEAR-CAD (12-24); it was longer along the slot, with a square corner
    assert x1 - x0 == pytest.approx(5.1, abs=0.05) and z1 - z0 == pytest.approx(5.1, abs=0.05)
    cfg = _build_latch_cfg(design, load_snapshot())
    p = cfg["slider"]["pins"][2]["p"]
    assert math.dist((-p[0], p[1]), c["pin_C"]) < 0.01
    assert Polygon([(-x, z) for x, z in cfg["bushings"][0]["poly"]]).hausdorff_distance(c["bush_C"]) < 0.01


def test_the_pinch_is_solved_again(design):
    """The nut has room for the closer at the stop since CLOSER-CLEAR-CAD trimmed its bushing: 0 mm of pinch (0.30 mm before,
    with the latch catching 0.925 mm early; now 0.45 mm). A pinch that comes back turns this red."""
    p = L.pinch(design, L.drawn_closer(design))
    assert p["short_mm"] == pytest.approx(DATA["pinch"]["as_drawn"]["short_mm"], abs=0.02) and p["short_mm"] == 0.0
    assert DATA["result"]["last_catch_mm"] > p["short_mm"]    # the latch has caught by then


@pytest.mark.slow
def test_the_margin_is_solved_again(design):
    m = L.turn_back_margin(design, load_snapshot())
    assert (m["last_catch_mm"], m["first_miss_mm"]) == (DATA["result"]["last_catch_mm"], DATA["result"]["first_miss_mm"])


def test_the_midarm_stops_the_nut(design):
    """A bushing 0.2 mm proud asks for more than the midarm allows: the nut stays on the midarm and the overlap is said, at the
    bushing. Without the midarm the same bushing closes the nut 3.7 deg further and nothing shows. As drawn nothing overlaps."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim

    def at_stop(proud: float, midarm: bool = True):
        cfg = _build_latch_cfg(design, load_snapshot())
        cfg["travelMax"] = L.START_MM
        if proud:
            cfg["bushings"][0]["poly"] = [list(q) for q in Polygon(cfg["bushings"][0]["poly"]).buffer(proud, join_style=2).exterior.coords[:-1]]
        if not midarm:
            cfg.pop("midarm")
        s = _LatchSim(cfg)
        s.reset()
        s.move_to(0.0, "approach", None, travel_step=0.05)
        s.relax(60)
        return s

    drawn, proud, bare = at_stop(0.0), at_stop(0.2), at_stop(0.2, midarm=False)
    assert drawn.metrics["maxInterf"] == 0.0 and 0.0 < drawn.metrics["minMidarmGap"] < 0.05      # 0.4 deg to spare
    assert proud.metrics["minMidarmGap"] > -0.01 and proud.metrics["maxInterf"] > 0.1
    assert proud.metrics["interfWhat"] == "closer bushing into nut"
    assert bare.nut.deg < proud.nut.deg - 3.0 and bare.metrics["maxInterf"] == 0.0


def test_adding_the_tolerances_up_is_right():
    c = DATA["result"]["check"]
    assert c["n"] == 30 and c["same_verdict"] >= 29 and c["worst_linear_error_mm"] <= 0.1
