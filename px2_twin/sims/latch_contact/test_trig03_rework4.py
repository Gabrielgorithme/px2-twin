"""TRIG-03 rework 4 (audit TRIG-03.3; SUP 2026-12-01 18:40, Gabriel request SUP-1796142134): nut catch insert A6.

Gabriel's 1.0 / 0.35 / 0.65 insert, ground from stock bought hardened (nothing milled or heat treated in it). Reliefs
in the 7075: floor reliefs in front of the step face and the inboard wall, a filed 45 deg chamfer on the step's top
inboard edge. The insert's only radius is the rebate root (dressed wheel corner, >= 0.03). Loads `simulated`; stresses
`assumed` hand calcs (docs/trigger_v3/trig03_rework4.py, tables in trig03_rework4_tables.json).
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
A4, A6 = "trig03_optA4_params.json", "trig03_optA6_params.json"


def _cand():
    return json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]


def _build(over):
    p = {**G.DEFAULTS, **_cand(), **over}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    d = L["d_ns"]
    t = np.array([-d[1], d[0]])
    if np.dot(t, L["C_ns"] - L["N"]) < 0:
        t = -t
    return p, L, nut, feats, d, t


def _over(f):
    return json.loads((DOCS / f).read_text(encoding="utf-8"))


def _tables():
    return json.loads((DOCS / "trig03_rework4_tables.json").read_text(encoding="utf-8"))


def test_released_and_A4_geometry_unchanged_by_the_new_keys():
    """top_chamfer_mm and process are opt-in: released and A4 outlines are what they were."""
    for over in ({}, _over(A4)):
        p, L, nut, *_ = _build(over)
        assert "_nut_step_chamfer" not in L and "_nut_groove" not in L
    p, L, nut, *_ = _build(_over(A4))
    assert nut.area == pytest.approx(125.63177805, abs=1e-6)


def test_A6_is_gabriels_insert_ground_with_no_groove():
    o = _over(A6)
    st = o["ns_blade_end_step"]
    assert o["ns_blade_t_mm"] == 1.0 and st["h_mm"] == 0.35
    assert st["process"] == "ground_prehardened"
    assert st.get("groove_r_mm", 0.0) == 0.0               # nothing in the insert that a wheel corner cannot make
    assert st["root_r_mm"] >= 0.03
    *_, feats, d, t = _build(o)
    f = [x for x in feats if x["feature"] == "catch_blade_outboard_step"][0]
    b_ = f["blade"].lower()
    assert "ground" in b_ and "heat" not in b_ and "before harden" not in b_ and "milled" not in b_ and "lapped" not in b_
    assert "chamfer" in f["pocket"] and "relief" in f["pocket"] and "feeler" in f["seat"]


def test_A6_root_radius_in_the_insert_and_chamfer_in_the_7075():
    p, L, nut, feats, d, t = _build(_over(A6))
    blade, st = L["_nut_blade"], L["_nut_step"]
    shp = st["shoulder_face_pt"]
    tb, h = 1.0, st["h_mm"]
    corner = shp - d * (tb - h)                            # sharp inside corner of the rebate, where it would be
    r = st["root_r_mm"]
    # insert material fills the corner (fillet) but not past the radius
    assert blade.contains(Point(*(corner + t * 0.004 - d * 0.004)))
    assert not blade.contains(Point(*(corner + t * r * 0.5 - d * r * 0.5)))
    ch = L["_nut_step_chamfer"]
    body = nut.difference(blade)
    c = ch["c"]
    P = np.asarray(ch["corner"])
    # the 7075 step corner is cut away by the chamfer, the step below it is still there
    assert not body.contains(Point(*(P + t * c * 0.3 - d * c * 0.3)))
    assert body.contains(Point(*(P + t * c * 0.3 - d * c * 1.5)))


def test_A6_outline_and_contacts_unchanged_vs_A4():
    p, L, nut, *_ = _build(_over(A6))
    _, L4, nut4, *_ = _build(_over(A4))
    far = max(nut4.exterior.distance(Point(*c)) for c in nut.exterior.coords)
    assert far < 2e-3                                      # everything that changed is under the insert
    cand = _cand()
    c4, c6 = G.contact_features({**cand, **_over(A4)}), G.contact_features({**cand, **_over(A6)})
    assert json.dumps(c4, sort_keys=True, default=str) == json.dumps(c6, sort_keys=True, default=str)


def test_F1_shoulder_flat_with_the_heel_bond_line_over_every_band():
    """R9b <= 250 on the shoulder flat, all 286.8 N (600 N mu 0.30), the 295.1 N run maximum and 295.6 N TRIG-12
    envelope, and 517 N, width 6.4, over b 0.02..0.08, step 0.34..0.38 true, fit 0..0.02, chamfer 0.02..0.05, heel
    edge 0..0.02, root radius 0.03..0.10 (fouling combinations rejected by the dry fit)."""
    f = _tables()["flat"]
    w = f["worst"]
    for k in ("MPa_286.8_w6.4", "MPa_295.1_w6.4", "MPa_295.6_w6.4", "MPa_517_254.3_w6.4"):
        assert w[k] <= 250.0
    assert w["b"] == 0.08 and w["h"] == 0.34 and w["c"] == 0.05
    # the generator's polygons agree with the analytic flat h - c - b - e (drawn: 0.35, 0.05, 0.01), within 0.006
    poly = _tables()["flat_on_polygons"]
    for b in (0.0, 0.02, 0.05, 0.08):
        assert poly[f"b{b}"] == pytest.approx(0.35 - 0.05 - b - 0.01, abs=0.006)


def test_clearance_rule_agrees_with_the_polygons():
    """Root radius r vs 7075 chamfer c with the tip bond line g: clears iff c >= r - g. The generator's polygons give
    the same penetration depth as the circle (within the chord error of the drawn arc)."""
    for row in _tables()["clearance_on_polygons"]:
        assert row["penetration_polygons_mm"] == pytest.approx(row["penetration_analytic_mm"], abs=0.005), row
        if row["rule_clears"]:
            assert row["penetration_polygons_mm"] <= 1e-3, row
        if row["rule_margin_mm"] <= -0.02:
            assert row["penetration_polygons_mm"] >= 2e-3, row


def _fe():
    return json.loads((DOCS / "trig03_root_fe_tables.json").read_text(encoding="utf-8"))


def test_F2_root_bond_intact_passes_on_the_fe():
    """Bond intact (the shear-lag share reaches the shoulder): root peak on the 2D FE, finest mesh, below the ground
    allowables at 517 N (fatigue) and 600 N (static)."""
    fe = _fe()
    a = fe["allowables"]
    rows = {r["load"]: r for r in fe["A6_levels"][-1]["rows"]}
    assert rows["517_runmax"]["root_intact"] <= a["fatigue_517_ground"]
    assert rows["600_runmax"]["root_intact"] <= a["static_600"]


def test_F2_fe_root_converged():
    """Root peak, bond lost, per kN of N_ns: the two finest meshes agree within 5 %."""
    lv = _fe()["A6_levels"]
    a, b = lv[-2]["per_kN"]["root_lost"], lv[-1]["per_kN"]["root_lost"]
    assert abs(a - b) <= 0.05 * b


@pytest.mark.xfail(strict=True, reason="TRIG-03 parked 2026-12-01: with the bond lost, the shoulder reaction sits "
                   "0.5-0.6 below the tip axis and bends the rebate root (2D FE ~1100 MPa at 600 N vs 1000; 517 N vs "
                   "763.5 fatigue). Inside 1.0/0.35/0.65 the radius that would pass (>= 0.10) costs the R9b flat. "
                   "Question to Gabriel in ops/parked/TRIG-03.md")
def test_F2_root_bond_lost_passes_on_the_fe():
    fe = _fe()
    a = fe["allowables"]
    rows = {r["load"]: r for r in fe["A6_levels"][-1]["rows"]}
    assert rows["517_runmax"]["root_lost"] <= a["fatigue_517_ground"]
    assert rows["600_runmax"]["root_lost"] <= a["static_600"]


def test_F3_thinnest_tip_with_the_axial_drag():
    """Unnotched tip with the axial drag, the beam reading of the audit (no friction couple)."""
    t = _tables()
    a = t["allowables"]["Sut2000"]
    for tip in ("tip0.61", "tip0.60"):
        bl = t["tip"][tip]["by_load"]
        assert bl["517_runmax"]["unnotched_back_plus_axial"] <= a["fatigue_517_ground"]
        assert bl["600_runmax"]["unnotched_back_plus_axial"] <= a["static_600"]


def test_R9c_bond_alone_both_N_ns():
    r = _tables()["R9c"]
    assert r["bond_alone_600_legacy_956.0"]["w6.4"] <= 10.0
    assert r["bond_alone_600_runmax_983.8"]["w6.4"] <= 10.0
    assert r["max_line_extra_mm"] <= 0.05 + 1e-6           # reliefs 0.02-0.05: thin bond lines, still bonded
