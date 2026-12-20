"""Tests for the brief v2 section 5 twin fixes (cache key, corner contact, convergence, spec regeneration)."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.paths import PRESETS_DIR, SNAPSHOTS_DIR
from px2_twin.sims.latch_contact import profile_spec as PS
from px2_twin.sims.latch_contact.sim import CORNER_CONTACT_MIN_MM, convex_corner_points


def _baseline_spec(design, cad) -> dict:
    lc = cad.latch
    return {
        "pivots_B": {"nut": list(design.latch.nut_pivot_B), "sear": list(lc.sear_pivot_B), "trigger": list(lc.trigger_pivot_B)},
        "profiles_rel_B": {"nut": lc.nut_poly_rel, "sear": lc.sear_poly_rel, "trigger": lc.trigger_poly_rel},
    }


# ---- 5.1 cache key hashes the spec CONTENTS ----

def test_cache_invalidates_when_profile_spec_contents_change(tmp_path):
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    design.solver.latch_convergence_check = False
    spec = _baseline_spec(design, cad)
    p = tmp_path / "spec.json"
    p.write_text(json.dumps(spec))
    design.latch.profile_spec_file = str(p)

    eng = TwinEngine()
    r1 = eng.run(design, cad=cad, targets=["latch_contact"])
    assert r1.cache_hits["latch_contact"] is False

    r1b = eng.run(design, cad=cad, targets=["latch_contact"])
    assert r1b.cache_hits["latch_contact"] is True  # same contents -> cache hit is fine

    # Same file NAME, different contents: must re-run, and the result must follow the new geometry.
    spec["pivots_B"]["sear"] = [spec["pivots_B"]["sear"][0], spec["pivots_B"]["sear"][1] - 0.3]
    p.write_text(json.dumps(spec))
    r2 = eng.run(design, cad=cad, targets=["latch_contact"])
    assert r2.cache_hits["latch_contact"] is False
    assert r2.sims["latch_contact"]["sear_pivot_B"][1] == pytest.approx(r1.sims["latch_contact"]["sear_pivot_B"][1] - 0.3)


# ---- 5.2 corner-contact check ----

def _rounded_square(side: float, r: float, seg_deg: float = 10.0) -> np.ndarray:
    pts = []
    h = side / 2 - r
    for cx, cz, a0 in ((h, h, 0), (-h, h, 90), (-h, -h, 180), (h, -h, 270)):
        for a in np.arange(a0, a0 + 90 + 1e-9, seg_deg):
            pts.append((cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))))
    return np.asarray(pts)


def test_convex_corner_detection():
    sharp = np.array([[0, 0], [4, 0], [4, 4], [0, 4]], dtype=float)
    assert len(convex_corner_points(sharp)) == 4

    # A 0.1 mm edge break (discretised) is still a corner: contact on it must count as corner contact.
    eb = convex_corner_points(_rounded_square(4.0, 0.1))
    assert len(eb) >= 4
    assert np.min(np.hypot(eb[:, 0] - 2.0, eb[:, 1] - 2.0)) < 0.2
    # Mid-face is far from any corner.
    assert np.min(np.hypot(eb[:, 0] - 2.0, eb[:, 1] - 0.0)) > 1.5

    # A large crown (R5) is a face, not a corner.
    assert len(convex_corner_points(_rounded_square(12.0, 5.0, 2.0))) == 0

    # Concave vertices are never corners.
    notch = np.array([[0, 0], [4, 0], [4, 4], [2, 2], [0, 4]], dtype=float)
    cp = convex_corner_points(notch)
    assert not np.any(np.all(np.isclose(cp, [2, 2]), axis=1))


def test_baseline_corner_contact_fails():
    """Brief v2 section 0: baseline sear nose corner is ~0.0 mm from the nut contact and ~0.013 mm from the trigger."""
    eng = TwinEngine()
    d = load_preset("frozen_2026_11_29")
    d.solver.latch_convergence_check = False
    chk = {c.id: c for c in eng.run(d, targets=["latch_contact"]).checks}
    c = chk["latch_corner_contact"]
    assert c.status == "FAIL"
    assert c.value < CORNER_CONTACT_MIN_MM["st"]
    assert c.limit in CORNER_CONTACT_MIN_MM.values()
    assert chk["latch_nut_sear_stress"].validation_level == "assumed"


# ---- 5.3 convergence at two solver steps ----

def test_convergence_check_runs_at_half_step():
    eng = TwinEngine()
    res = eng.run(load_preset("frozen_2026_11_29"), targets=["latch_contact"])
    c = {c.id: c for c in res.checks}["latch_convergence"]
    assert "0.05 mm / 0.25 deg vs half" in c.note
    assert c.status == "PASS", c.note


def test_convergence_break_allows_one_bisection_tick():
    # R14: half-step break <= full-step break + one tick of the break bisection (Gabriel 12-20 ~14:55, "don't get hung
    # up on a decimal approximation, if tests become obsolete tweak them"); two ticks still fail
    from px2_twin.sims.latch_contact.sim import _LatchSim, _convergence_report

    tick = _LatchSim.BREAK_LATTICE_DEG
    fi = {"N_ns": 589.5, "N_st": 211.2, "neutral_deg": -4.5}
    base = {"captured": True, "released": True, "latchT": 1.0, "thLatched": 0.0, "maxInterf": 0.0, "minPush": 35.8,
            "latched_fi": fi, "peak_trigger_pull": 12.3, "sear_break_deg": 3.552490234375}
    for n, ok in ((0, True), (1, True), (2, False)):
        half = {**base, "sear_break_deg": base["sear_break_deg"] + n * tick}
        assert (not _convergence_report(base, half, {}, {}, 0.025, 0.0625)["fails"]) is ok, n


def test_trigger_step_is_a_solver_parameter():
    eng = TwinEngine()
    n = {}
    for step in (0.25, 0.125):
        d = load_preset("frozen_2026_11_29")
        d.solver.latch_convergence_check = False
        d.solver.latch_trigger_step_deg = step
        n[step] = len(eng.run(d, targets=["latch_contact"]).sims["latch_contact"]["trigger_curve"])
    # Held samples up to the break roughly double when the trigger increment halves.
    assert n[0.125] >= 2 * n[0.25] - 2


# ---- 5.4 geometry regenerates from parameters ----

def _latch_spec_files():
    out = []
    for p in sorted(SNAPSHOTS_DIR.glob("*.json")):
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if PS.is_latch_profile_spec(raw):
            out.append(p)
    return out


@pytest.mark.parametrize("path", _latch_spec_files(), ids=lambda p: p.name)
def test_committed_latch_specs_regenerate_from_parameters(path):
    diffs = PS.verify_file(path)
    assert not diffs, f"{path.name}: committed contours differ from regenerated ones: {diffs}"


def test_presets_only_use_generator_backed_specs():
    for p in sorted(PRESETS_DIR.glob("*.json")):
        raw = json.loads(p.read_text(encoding="utf-8"))
        spec_file = (raw.get("latch") or {}).get("profile_spec_file")
        if not spec_file:
            continue
        from px2_twin.sims.latch_contact.sim import resolve_profile_spec_path

        spec = json.loads(resolve_profile_spec_path(spec_file).read_text(encoding="utf-8"))
        assert "generator" in spec and "parameters" in spec, f"{p.name}: {spec_file} is not generator-backed"


def _toy_generator(params: dict) -> dict:
    w = params["w"]
    sq = [[0, 0], [w, 0], [w, w], [0, w]]
    return {"pivots_B": {"nut": [0, 0], "sear": [1, 1], "trigger": [2, 2]},
            "profiles_rel_B": {"nut": sq, "sear": sq, "trigger": sq}}


def test_regeneration_detects_drift(monkeypatch):
    import sys
    import types

    mod = types.ModuleType("px2_twin._toy_gen")
    mod.gen = _toy_generator
    monkeypatch.setitem(sys.modules, "px2_twin._toy_gen", mod)
    spec = {"generator": "px2_twin._toy_gen:gen", "parameters": {"w": 2.0}, **_toy_generator({"w": 2.0})}
    assert PS.compare(spec, PS.regenerate(spec)) == []
    spec["profiles_rel_B"]["sear"] = [[0, 0], [2.001, 0], [2, 2], [0, 2]]
    assert PS.compare(spec, PS.regenerate(spec))
    with pytest.raises(ValueError):
        PS.regenerate({"profiles_rel_B": {}, "pivots_B": {}})
    with pytest.raises(ValueError):
        PS.load_generator("os:system")


# ---- layered parts (forked sear): the nut meets only the sear's rings seen by the nut ----

def test_sear_vs_nut_layer_is_used_only_when_specified():
    from px2_twin.sims.latch_contact.sim import _LatchSim, _build_latch_cfg

    cad = load_snapshot()
    base = _LatchSim(_build_latch_cfg(load_preset("frozen_2026_11_29"), cad))
    assert base.searB.alt == {}
    cand = _LatchSim(_build_latch_cfg(load_preset("trigger_v3_candidate"), cad))
    assert "nut" in cand.searB.alt
    assert len(cand.searB.alt["nut"][0].rings) == 2  # centre plate + cross dowel


def test_multi_ring_polyprep_matches_union_of_rings():
    from px2_twin.sims.latch_contact.sim import _PolyPrep

    a = np.array([[0, 0], [2, 0], [2, 2], [0, 2]], float)
    b = a + [5.0, 0.0]
    g = _PolyPrep([a, b])
    x = np.array([1.0, 6.0, 3.5])
    y = np.array([1.0, 1.0, 1.0])
    assert list(g.inside_batch(x, y)) == [True, True, False]
    sd, _, _ = g.sd_batch(x, y)
    assert sd[2] == pytest.approx(1.5)  # gap point: 1.5 mm to either square, never "inside" a bridging edge
