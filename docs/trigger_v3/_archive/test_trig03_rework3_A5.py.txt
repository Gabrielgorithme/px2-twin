"""TRIG-03 rework 3 (audit TRIG-03.3): nut catch insert A5 = A4 with reliefs instead of toleranced breaks.

The insert keeps Gabriel's 1.0 / 0.35 / 0.65. New: R 0.10 groove in the tip back tangent to the shoulder face (no
sharp inside corner in the hardened part), floor reliefs where the Ø2 pass cannot reach, rebate 2.4 so the groove sits
far enough inboard of the contact path. Loads `simulated`; stresses `assumed` hand calcs
(docs/trigger_v3/trig03_rework3.py, tables in trig03_rework3_tables.json).
"""
import json
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import LineString, Point

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G
from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR

DOCS = Path(__file__).resolve().parents[3] / "docs" / "trigger_v3"
A4, A5 = "trig03_optA4_params.json", "trig03_optA5_params.json"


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


def test_released_and_A4_geometry_unchanged_by_the_new_keys():
    """The groove and relief code is opt-in: released and A4 outlines are what they were."""
    for over in ({}, _over(A4)):
        p, L, nut, *_ = _build(over)
        assert "_nut_groove" not in L and "_nut_floor_relief" not in L
    p, L, nut, *_ = _build(_over(A4))
    assert nut.area == pytest.approx(125.63177805, abs=1e-6)


def test_A5_insert_is_gabriels_1_0_035_065():
    st = _over(A5)["ns_blade_end_step"]
    assert _over(A5)["ns_blade_t_mm"] == 1.0 and st["h_mm"] == 0.35
    assert st["groove_r_mm"] >= 0.10                      # the minimum radius the spec guarantees (tool radius)


def test_A5_groove_tangent_to_the_shoulder_and_no_sharp_inside_corner():
    p, L, nut, feats, d, t = _build(_over(A5))
    blade, gr = L["_nut_blade"], L["_nut_groove"]
    st = L["_nut_step"]
    shp = st["shoulder_face_pt"]
    tb, h = 1.0, st["h_mm"]
    # groove centre on the tip back plane, R outboard of the shoulder line
    c = np.asarray(gr["centre"])
    assert float(np.dot(c - shp, -d)) == pytest.approx(tb - h, abs=1e-6)
    assert float(np.dot(c - shp, t)) == pytest.approx(gr["r"], abs=1e-6)   # t = outboard
    # just outboard of the shoulder and just above the tip back plane (where the sharp inside corner was): groove
    corner = shp - d * (tb - h)
    assert not blade.contains(Point(*(corner + t * 0.01 + d * 0.01)))
    # section at the groove = tip - R
    q = shp + t * gr["r"]
    x = LineString([q + d * 0.3, q - d * 2]).intersection(blade)
    assert x.length == pytest.approx(tb - h - gr["r"], abs=2e-3)


def test_A5_floor_reliefs_below_the_milled_floor_and_outline_unchanged():
    p, L, nut, feats, d, t = _build(_over(A5))
    fr = L["_nut_floor_relief"]
    assert fr["depth_mm"] >= 0.02
    _, L4, nut4, *_ = _build(_over(A4))
    # reliefs and groove are under the insert: the nut's exterior outside the insert is A4's
    far = max(nut4.exterior.distance(Point(*c)) for c in nut.exterior.coords)
    assert far < 2e-3                                    # every point of A5's outline lies on A4's
    feat = [f for f in feats if f["feature"] == "catch_blade_outboard_step"][0]
    assert "relief" in feat["pocket"] and "groove" in feat["blade"]


def test_A5_contacts_unchanged_vs_A4():
    """Everything the dowel can touch is A4's (= released face and edge): contact features identical."""
    cand = _cand()
    c4, c5 = G.contact_features({**cand, **_over(A4)}), G.contact_features({**cand, **_over(A5)})
    assert json.dumps(c4, sort_keys=True, default=str) == json.dumps(c5, sort_keys=True, default=str)


def _tables():
    return json.loads((DOCS / "trig03_rework3_tables.json").read_text(encoding="utf-8"))


def test_F1_shoulder_flat_with_the_heel_bond_line():
    """R9b <= 250 on the shoulder flat over b 0.02..0.08, the accepted step band (true 0.34..0.36) and deburr <= 0.03
    per corner, all 286.8 N and the TRIG-12 295.6 N, at width 6.5."""
    rows = [r for r in _tables()["flat_analytic"] if r["corner_each"] <= 0.03]
    assert max(r["MPa_286.8N_w6.5"] for r in rows) <= 250.0
    assert max(r["MPa_T12_295.6N_w6.5"] for r in rows) <= 250.0
    # the generator's polygons agree with the analytic flat (drawn: step 0.35, corners 0.03 round)
    poly = _tables()["flat_on_polygons"]
    assert poly["b0.08"] >= 0.35 - 0.08 - 0.06


def test_F2_groove_section_with_the_axial_drag():
    t = _tables()
    a = t["allowables"]
    for tip in ("tip0.65", "tip0.61"):
        bl = t["tip"][tip]["by_load"]
        assert bl["517"]["groove_back_peak_bond_lost"] <= a["fatigue_517_machined"]
        assert bl["600"]["groove_back_peak_bond_lost"] <= a["static_600"]
        assert bl["600_T12"]["groove_back_peak_bond_lost"] <= a["static_600"]
        assert bl["517"]["groove_back_peak_bond_intact"] <= bl["517"]["groove_back_peak_bond_lost"]


def test_F3_thinnest_tip_with_the_axial_drag():
    t = _tables()
    bl = t["tip"]["tip0.61"]["by_load"]
    assert bl["517"]["unnotched_back_plus_axial"] <= t["allowables"]["fatigue_517_ground_lapped"]
    assert bl["600"]["unnotched_back_plus_axial"] <= t["allowables"]["static_600"]


def test_R9c_bond_alone_counted_surfaces():
    r = _tables()["R9c"]
    assert r["bond_alone_600_legacy_956.0"]["w6.4"] <= 10.0
    assert r["max_line_extra_mm"] <= 0.10 + 1e-6
