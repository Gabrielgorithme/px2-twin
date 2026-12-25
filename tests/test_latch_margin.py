"""TWIN-TRUTH-FIX: the latch's margin at the rear stop, on the closer as drawn (docs/latch_margin/study.py)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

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
    """The pin the drift check reads in the CAD, on its slot's centre line at the stop; 0.49 mm from latch_contact's own."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg

    c = L.drawn_closer(design)
    assert math.dist(c["pin_C"], design.carriage.closer_rod_C) < 0.01
    assert design.carriage.zR + c["pin_C"][1] == pytest.approx(17.0, abs=0.01)
    x0, z0, x1, z1 = c["bush_C"].bounds
    # its flange is a plain round of 5.1 mm since CLOSER-CLEAR-CAD (12-24); it was longer along the slot, with a square corner
    assert x1 - x0 == pytest.approx(5.1, abs=0.05) and z1 - z0 == pytest.approx(5.1, abs=0.05)
    p = _build_latch_cfg(design, load_snapshot())["slider"]["pins"][2]["p"]
    assert math.dist((-p[0], p[1]), c["pin_C"]) == pytest.approx(0.49, abs=0.01)


def test_the_pinch_is_solved_again(design):
    """The nut has room for the closer at the stop since CLOSER-CLEAR-CAD trimmed its bushing: 0 mm of pinch (0.30 mm before,
    with the latch catching 0.925 mm early; now 0.45 mm). A pinch that comes back turns this red."""
    p = L.pinch(design, L.drawn_closer(design))
    assert p["short_mm"] == pytest.approx(DATA["pinch"]["as_drawn"]["short_mm"], abs=0.02) and p["short_mm"] == 0.0
    assert DATA["result"]["last_catch_mm"] > p["short_mm"]    # the latch has caught by then


@pytest.mark.slow
def test_the_margin_is_solved_again(design):
    cl = L.drawn_closer(design)
    m = L.turn_back_margin(design, load_snapshot(), lambda cfg: L.put_drawn_closer(cfg, cl))
    assert (m["last_catch_mm"], m["first_miss_mm"]) == (DATA["result"]["last_catch_mm"], DATA["result"]["first_miss_mm"])


def test_adding_the_tolerances_up_is_right():
    c = DATA["result"]["check"]
    assert c["n"] == 30 and c["same_verdict"] >= 29 and c["worst_linear_error_mm"] <= 0.1
