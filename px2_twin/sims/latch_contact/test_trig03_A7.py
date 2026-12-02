"""TRIG-03 rework 5 (SUP 2026-12-01 22:45): nut catch insert A7 = insert 1.2 / rebate 0.45 / tip 0.75, ground from
stock bought hardened; insert ground first, the 7075 step skimmed to it. SUP's root radius 0.10 fails the bond-lost root
on the FE over the chamfer / heel-edge / tip-gap bands; the candidate carries root radius 0.12-0.13 (drawn 0.12) and a
7075 chamfer 0.11-0.13 (drawn 0.12).

Loads `simulated`; stresses `assumed` (hand calcs and 2D FE, docs/trigger_v3/trig03_A7.py, tables in
trig03_A7_tables.json); nothing validated. Option A (A6) stays covered by test_trig03_rework4.py, including its strict
xfail on the bond-lost root.
"""
import json
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import Point

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G
from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR

DOCS = Path(__file__).resolve().parents[3] / "docs" / "trigger_v3"
A4, A6, A7 = "trig03_optA4_params.json", "trig03_optA6_params.json", "trig03_optA7_params.json"


def _cand():
    return json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]


def _over(f):
    return json.loads((DOCS / f).read_text(encoding="utf-8"))


def _build(over):
    p = {**G.DEFAULTS, **_cand(), **over}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    return p, L, nut, feats


def _t():
    return json.loads((DOCS / "trig03_A7_tables.json").read_text(encoding="utf-8"))


def _step_feat(over):
    return [x for x in _build(over)[3] if x["feature"] == "catch_blade_outboard_step"][0]


def test_A7_is_the_supervisors_insert_with_the_root_radius_the_fe_needs():
    o = _over(A7)
    st = o["ns_blade_end_step"]
    assert o["ns_blade_t_mm"] == 1.2 and st["h_mm"] == 0.45 and st["root_r_mm"] == 0.12
    assert st["process"] == "ground_prehardened" and st["fit"] == "insert_first"
    assert st.get("groove_r_mm", 0.0) == 0.0
    assert st["root_r_band_mm"][0] >= 0.12                  # the FE pass is at r 0.12; nothing smaller is accepted


def test_A7_spec_texts_ground_insert_first_feeler_root_check():
    f = _step_feat(_over(A7))
    b_ = f["blade"].lower()
    assert "ground" in b_ and "heat" not in b_ and "milled" not in b_ and "lapped" not in b_
    assert "0.75-0.76" in b_ and "enters between the parallel" in b_ and "0.12 feeler (or stack)" in b_
    assert "insert first" in f["seat"].lower()
    assert "0.11-0.13" in f["pocket"] and "0.13 feeler" in f["pocket"]


def test_new_fit_key_leaves_A6_texts_and_every_outline_unchanged():
    f6 = _step_feat(_over(A6))
    assert "fit" not in f6 and "Pocket first" in f6["seat"] and "0.35-0.37" in f6["pocket"]
    p, L, nut, _ = _build(_over(A4))
    assert nut.area == pytest.approx(125.63177805, abs=1e-6)


def test_A7_stays_inside_the_A4_outline_and_changes_no_contact_feature():
    """The thicker tip would put the insert's end back corner 0.033 outside the released / A4 outline; the ground
    end-back chamfer (0.20-0.25) brings it back. Nothing of A7 lies outside A4 by more than the 0.002 seam slivers."""
    _, L7, nut7, _ = _build(_over(A7))
    _, L4, nut4, _ = _build(_over(A4))
    inside = nut4.buffer(1e-9)
    out = [nut4.exterior.distance(Point(*c)) for c in nut7.exterior.coords if not inside.contains(Point(*c))]
    assert max(out, default=0.0) < 2e-3
    N = L7["N"]
    r7 = max(float(np.hypot(*(np.asarray(c) - N))) for c in L7["_nut_blade"].exterior.coords)
    r4 = max(float(np.hypot(*(np.asarray(c) - N))) for c in L4["_nut_blade"].exterior.coords)
    assert r7 <= r4
    p_no, L_no, nut_no, _ = _build({**_over(A7), "ns_blade_end_step": {**_over(A7)["ns_blade_end_step"],
                                                                       "end_back_chamfer_mm": 0.0}})
    r_no = max(float(np.hypot(*(np.asarray(c) - N))) for c in L_no["_nut_blade"].exterior.coords)
    assert r_no > r4 + 0.02                                # without the chamfer the corner is outside
    cand = _cand()
    c4, c7 = G.contact_features({**cand, **_over(A4)}), G.contact_features({**cand, **_over(A7)})
    assert json.dumps(c4, sort_keys=True, default=str) == json.dumps(c7, sort_keys=True, default=str)


def test_A7_rebate_root_radius_in_the_insert_chamfer_in_the_7075():
    p, L, nut, _ = _build(_over(A7))
    d = L["d_ns"]
    t = np.array([-d[1], d[0]])
    if np.dot(t, L["C_ns"] - L["N"]) < 0:
        t = -t
    blade, st = L["_nut_blade"], L["_nut_step"]
    corner = st["shoulder_face_pt"] - d * (1.2 - 0.45)
    assert blade.contains(Point(*(corner + t * 0.01 - d * 0.01)))
    assert not blade.contains(Point(*(corner + t * 0.05 - d * 0.05)))
    ch = L["_nut_step_chamfer"]
    assert ch["c"] == pytest.approx(0.12)


def test_A7_geometry_rules_R11_R5():
    g = _t()["fast"]["geometry"]
    assert g["R11_bore_wall_mm"] >= 1.5
    assert g["R5_backing_heel_min_mm"] >= 1.0
    assert g["insert_t"] == 1.2


def test_A7_R9b_shoulder_flat_with_the_heel_bond_line_over_every_band():
    f = _t()["fast"]["flat"]
    w = f["worst"]
    for k in ("MPa_286.8_w6.4", "MPa_295.1_w6.4", "MPa_295.6_w6.4", "MPa_517_254.3_w6.4"):
        assert w[k] <= 250.0, (k, w)
    assert f["all_pass_R9b_295.6_w6.4"]
    assert w["b"] == 0.08 and w["c"] == 0.13 and w["h"] == pytest.approx(0.42)
    poly = _t()["fast"]["flat_on_polygons_drawn"]          # drawn: h 0.45, c 0.12, e 0.01
    for b in (0.0, 0.02, 0.05, 0.08):
        assert poly[f"b{b}"] == pytest.approx(0.45 - 0.12 - b - 0.01, abs=0.006)


def test_A7_clearance_rule_agrees_with_the_polygons():
    for row in _t()["fast"]["clearance_on_polygons"]:
        assert row["penetration_polygons_mm"] == pytest.approx(row["penetration_analytic_mm"], abs=0.005), row
        if row["rule_clears"]:
            assert row["penetration_polygons_mm"] <= 1e-3, row


def test_A7_R9c_bond_alone_run_maximum():
    """Bond alone on the bonded floors (milled floor, step top and the filed reliefs), no wall credited, 600 N
    mu 0.30, at the legacy 956.0 N and the TRIG-12 run maximum 983.8 N, width 6.4."""
    r = _t()["fast"]["R9c"]
    s = r["bond_alone_strict"]
    for k in ("600", "600_runmax", "600_T12", "517_runmax"):
        assert s[k]["w6.4"] <= 10.0, (k, s[k])
    assert r["max_line_extra_strict_mm"] <= 0.05 + 1e-6    # only lines up to the relief depth are credited


def test_A7_R9c_other_readings_are_reported_not_hidden():
    """Pinned so a change shows (the report gives both): the rework 2 segment rule (a midpoint test on the outline's
    segments: it credits the whole wall-side relief and drops 0.24 of the step-side one) and the seated-only length
    both read above 10 at the run maximum, w 6.4. The R9c pass rests on the filed reliefs carrying bond shear."""
    r = _t()["fast"]["R9c"]
    assert r["segment_rule"]["600_runmax"]["w6.4"] > 10.0
    assert 0.3 * 983.8 / (r["bonded_len_seated_only_mm"] * 6.4) > 10.0


def _fe():
    return _t()["fe"]


R12 = ("A7 nominal tip 0.75, r 0.12", "A7 tip 0.74, r 0.12")
LOADS = {"517_runmax": (847.7, 763.5), "600_runmax": (983.8, 1000.0)}      # N_ns simulated; allowables assumed


def test_A7_fe_root_and_tip_pass_both_bond_states_both_loads_at_r012():
    """2D FE on the converged mesh (0.001), every combination of bond state, foundation, deep bond line, tip gap
    g 0.02 / 0.10, shoulder film, chamfer c 0.08 / 0.13 and heel edge e 0 / 0.02; nominal tip 0.75 and the thinnest
    tip the fit sequence allows (0.74), root radius 0.12 (the band's minimum). Run-maximum N_ns 847.7 / 983.8 N.
    Load positions where the insert has no equilibrium without the bond are a peel case (TRIG-21), not a stress
    result: they are listed in the tables."""
    v = _fe()["variants_h0.001"]
    for name in R12:
        for load, (_, lim) in LOADS.items():
            m = v[name]["MPa"][load]
            for k in ("root_lost", "root_intact", "tip_away_lost", "tip_away_intact"):
                assert m[k] <= lim, (name, load, k, m[k])


def test_A7_fe_two_finest_meshes_pass_and_the_governing_peaks_converge_at_r012():
    """Four mesh levels (0.004 .. 0.0005) on each variant's worst combinations. The two finest meshes pass every
    quantity at both loads, and the governing peaks (bond-lost root, bond-intact tip face) agree within 5 % on them.
    The 0.002 mesh overshoots the root (nominal tip: 904 MPa/kN, 766.6 MPa at 517 N, 0.4 % over; reported, not the
    basis). The bond-intact root scatters (non-monotone, about 10 %) and stays below 45 % of the allowable."""
    for name in R12:
        lv = _fe()["convergence_by_variant"][name]["levels"]
        assert [r["h_root"] for r in lv[-2:]] == [0.001, 0.0005]
        for row in lv[-2:]:
            for load, (P, lim) in LOADS.items():
                for k in ("root_lost_per_kN", "root_intact_per_kN", "tip_away_lost_per_kN", "tip_away_intact_per_kN"):
                    assert row[k] * P / 1000.0 <= lim, (name, row["h_root"], load, k)
        a, b = lv[-2], lv[-1]
        for k in ("root_lost_per_kN", "tip_away_intact_per_kN"):
            assert abs(a[k] - b[k]) <= 0.05 * b[k], (name, k, a[k], b[k])
        assert max(r["root_intact_per_kN"] for r in lv) * 0.8477 <= 0.45 * 763.5
