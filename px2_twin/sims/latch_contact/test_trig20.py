"""TRIG-20: R1 / R3 / R4 measured on the true features (Gabriel's decision A, 2026-12-01 10:29, request
SUP-1796117341, on ops/parked/TRIG-11-corner-measure.md).

latch_corner_contact measures each rule as the distance along the flat from the exact contact point to the tangent
point where the edge break starts, on the generator's true features, wherever the spec carries them; the
nearest-outline-vertex measure is kept for specs without features, and each output says which measure it used. The
limits (CORNER_CONTACT_MIN_MM), the D10 window and its edge interpolation are not changed."""
import math
import types

import numpy as np
import pytest

from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import sim as S
from px2_twin.sims.latch_contact.test_trig11 import MC777_102, _instance


def _body(px, py, deg):
    return S._Body("b", px, py, deg, np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]))


def test_limits_and_window_are_unchanged():
    """Gabriel changed how the distance is measured, not the rule: R1 1.0 mm, R4 0.3 mm, D10 window 50 %."""
    assert S.CORNER_CONTACT_MIN_MM == {"ns": 1.0, "st": 0.3}
    assert S.R4_HELD_FRACTION == 0.5


def test_flat_distance_on_a_known_chain():
    """Flat from (0, 0) to (2, 0), edge break r 0.2 centred (2, -0.2) to (2.2, -0.2): a dowel of r 1 resting on the
    flat at x = 1.3 is 0.7 from the p1 tangent point (and 1.3 from p0); past the tangent point it is on the break
    (distance 0); near p0 the p0 end governs."""
    chain = [{"type": "line", "name": "face", "p0": [0.0, 0.0], "p1": [2.0, 0.0]},
             {"type": "arc", "name": "edge_break", "c": [2.0, -0.2], "r": 0.2, "p0": [2.0, 0.0], "p1": [2.2, -0.2]},
             {"type": "line", "name": "spine", "p0": [2.2, -0.2], "p1": [2.2, -3.0]}]
    ex = S._ExactST((0.0, 0.0), 1.0, chain)
    blade = _body(0.0, 0.0, 0.0)
    r = ex.flat_distance(_body(1.3, 1.0, 0.0), blade)
    assert r["dist_mm"] == pytest.approx(0.7, abs=1e-12) and r["end"] == "p1" and r["feature"] == "face"
    assert r["gap"] == pytest.approx(0.0, abs=1e-12)
    r = ex.flat_distance(_body(0.25, 1.0, 0.0), blade)
    assert r["dist_mm"] == pytest.approx(0.25, abs=1e-12) and r["end"] == "p0"
    # dowel centre beyond the tangent point, touching the break: on the edge, 0
    a = math.radians(30.0)
    cx, cy = 2.0 + 1.2 * math.sin(a), -0.2 + 1.2 * math.cos(a)
    r = ex.flat_distance(_body(cx, cy, 0.0), blade)
    assert r["dist_mm"] == 0.0 and r["end"] == "off_flat" and r["feature"] == "edge_break"
    assert r["gap"] == pytest.approx(0.0, abs=1e-12)
    # rigid motion of both bodies changes nothing
    r = ex.flat_distance(_body(5.0 + 1.3 * math.cos(0.3) - 1.0 * math.sin(0.3),
                               -2.0 + 1.3 * math.sin(0.3) + 1.0 * math.cos(0.3), 0.0), _body(5.0, -2.0, math.degrees(0.3)))
    assert r["dist_mm"] == pytest.approx(0.7, abs=1e-12)


def _frame(deg, st, ns=1.5):
    return types.SimpleNamespace(phase="trigger_pull", trigger_deg=deg, corner_true_st_mm=st, corner_true_ns_mm=ns,
                                 corner_true_st_at="face:p1", corner_true_ns_at="catch_face:p1",
                                 contact_st_B=(0.0, 0.0), contact_ns_B=(0.0, 0.0))


def test_true_window_and_edge_interpolation():
    """Same D10 window as the vertex measure: frames up to 0.5 x break; the edge value is interpolated between the
    two frames around it, or read off a frame sampled at the edge itself (frame angles rounded to 0.001 deg)."""
    fr = [_frame(0.0, 0.9), _frame(1.0, 0.6), _frame(2.0, 0.3), _frame(3.0, 0.0)]
    w = S._worst_true_corner(fr, 3.0, 0.5)                          # edge 1.5: 0.6 + 0.5 * (0.3 - 0.6)
    assert w["st"]["dist_mm"] == pytest.approx(0.45) and w["st"]["trigger_deg"] == 1.5
    assert w["ns"]["dist_mm"] == 1.5
    fr = [_frame(0.0, 0.9), _frame(1.0, 0.6), _frame(1.8732, 0.41), _frame(2.0, 0.3)]   # exact edge sample, rounded
    w = S._worst_true_corner(fr, 3.74636, 0.5)
    assert w["st"]["dist_mm"] == pytest.approx(0.41, abs=2e-4)
    assert S._worst_true_corner([], 3.0, 0.5) == {"ns": None, "st": None}


@pytest.mark.parametrize("dev, mu, r4, status", [
    ({}, 0.15, 0.31815, "PASS"),             # nominal (TRIG-11 true-feature figure 0.3181)
    (MC777_102, 0.15, 0.29751, "FAIL"),      # the case of the parked question: 0.2975 FAIL
])
def test_check_reads_the_true_feature_figure(tmp_path, dev, mu, r4, status):
    d = _instance(dev, tmp_path, mu)
    res = TwinEngine().run(d, targets=["latch_contact"])
    lc = res.sims["latch_contact"]
    c = next(c for c in res.checks if c.id == "latch_corner_contact")
    assert lc["corner_measure_R1"] == lc["corner_measure_R3_R4"] == "true_feature"
    assert lc["corner_R4_mm"] == pytest.approx(r4, abs=5e-5)
    assert c.status == status and c.value == round(lc["corner_R4_mm"], 3) and c.limit == 0.3
    assert "true features" in c.note
    # the vertex measure is still computed and reported beside it, on the trigger and nut corners
    assert lc["corner_vertex_R4_body"] == "trigger" and lc["corner_vertex_R1_body"] == "nut"
    for k in ("R1_latch_mm", "R3_latch_mm", "R4_mm", "R1_window_mm"):
        assert abs(lc["corner_" + k] - lc["corner_vertex_" + k]) < 0.002, k
    # every held trigger-pull frame inside the window carries the true distance, on the blade's ground face
    held = [f for f in lc["frames"] if f["phase"] == "trigger_pull" and f["trigger_deg"] <= 0.5 * lc["sear_break_deg"]]
    assert held and all(f["corner_true_st_mm"] is not None and f["corner_true_st_at"] == "face:p1" for f in held)
    assert all(f["corner_true_ns_at"] == "catch_face:p1" for f in held)


def test_spec_without_features_keeps_the_vertex_measure():
    """cad_baseline / frozen presets: no generator features, the vertex measure as before, and the output says so."""
    d = load_preset("frozen_2026_11_29")
    d.solver.latch_convergence_check = False
    res = TwinEngine().run(d, targets=["latch_contact"])
    lc = res.sims["latch_contact"]
    assert lc["corner_measure_R1"] == lc["corner_measure_R3_R4"] == "vertex"
    assert lc["corner_R4_mm"] == lc["corner_vertex_R4_mm"]
    assert all(f.get("corner_true_st_mm") is None for f in lc["frames"])
    c = next(c for c in res.checks if c.id == "latch_corner_contact")
    assert "corner vertex" in c.note and c.status == "FAIL"
