"""TRIG-03 (review B3): nut catch blade retained by a 7075 wall in the outboard direction.

The step (`ns_blade_end_step`) must (1) leave every shipped geometry unchanged when not set, (2) put 7075 directly
outboard of the blade's rebate shoulder, over the step height, so the outboard friction drag at release bears on
7075, (3) stay inside the old blade footprint: nothing new above the blade face or outside the catch edge, where the
nose dowel rolls off onto the periphery.
"""
import json

import numpy as np
import pytest
from shapely.geometry import LineString, Point, Polygon

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G
from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR

STEP = {"len_mm": 1.0, "h_mm": 0.25}


def _cand():
    return json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]


def _nut(params):
    p = {**G.DEFAULTS, **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    d = L["d_ns"]
    t = np.array([-d[1], d[0]])
    if np.dot(t, L["C_ns"] - L["N"]) < 0:
        t = -t
    return p, L, nut, feats, d, t


def test_step_off_by_default_and_generation_unchanged():
    assert G.DEFAULTS["ns_blade_end_step"] is None
    cand = _cand()
    assert "ns_blade_end_step" not in cand
    committed = json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))
    assert G.generate(cand)["profiles_rel_B"] == committed["profiles_rel_B"]


@pytest.mark.parametrize("tol_face", [-0.08, 0.0, 0.08])
def test_7075_backs_the_blade_outboard(tol_face):
    p, L, nut, feats, d, t = _nut({**_cand(), "ns_blade_end_step": STEP, "tol_ns_face_mm": tol_face})
    blade, step = L["_nut_blade"], L["_nut_step"]
    body = nut.difference(blade)
    s0 = np.asarray(step["shoulder_face_pt"], float)        # shoulder line on the blade face (as built)
    bt = p["blade_t_mm"]
    # a probe line across the shoulder, at mid step height: blade inboard of the shoulder, 7075 outboard of it
    z = -(bt - STEP["h_mm"] / 2.0)
    inb, outb = s0 + d * z - t * 0.15, s0 + d * z + t * 0.15
    assert blade.contains(Point(*inb)) and not body.contains(Point(*inb))
    assert body.contains(Point(*outb)) and not blade.contains(Point(*outb))
    # the 7075 continues over the whole step length under the blade tip (backing in the drag direction >= 0.9 of it)
    probe = LineString([s0 + d * z + t * 0.02, s0 + d * z + t * (STEP["len_mm"] - 0.1)])
    assert body.buffer(1e-6).contains(probe)
    # the blade face over the contact path is unchanged: full thickness up to the shoulder, thinner tip beyond
    tip = s0 + t * 0.5 - d * (bt - STEP["h_mm"] - 0.05)
    assert blade.contains(Point(*tip))
    assert any(f["feature"] == "catch_blade_outboard_step" for f in feats)


def test_inboard_wall_present():
    p, L, nut, feats, d, t = _nut({**_cand(), "ns_blade_end_step": STEP})
    body = nut.difference(L["_nut_blade"])
    a = L["C_ns"] - t * p["ns_blade_len_in_mm"]             # inboard end of the blade on the face line
    probe = Point(*(a - t * 0.15 - d * (p["blade_t_mm"] - 0.25)))
    assert body.contains(probe)


def test_step_stays_inside_the_blade_footprint():
    cand = _cand()
    _, L0, nut0, _, d, t = _nut(cand)
    _, L1, nut1, _, _, _ = _nut({**cand, "ns_blade_end_step": STEP})
    old_blade = L0["_nut_blade"]
    new_7075 = nut1.difference(L1["_nut_blade"]).difference(nut0.difference(old_blade))
    # every bit of 7075 the step adds lies inside the old blade footprint (well below the face)
    assert new_7075.difference(old_blade.buffer(1e-4)).area < 1e-4
    face_pt = L0["C_ns"]
    for g in (new_7075.geoms if hasattr(new_7075, "geoms") else [new_7075]):
        if g.area > 1e-6:
            heights = [float(np.dot(np.asarray(c) - face_pt, d)) for c in g.exterior.coords]
            assert max(heights) < -0.39                        # <= blade face - tip thickness (0.40) + coords tol
    # exported outlines: nut differs only by the edge-break V at the tip's back corner, other parts identical
    g0, g1 = G.generate(cand), G.generate({**cand, "ns_blade_end_step": STEP})
    assert Polygon(g0["profiles_rel_B"]["nut"]).hausdorff_distance(Polygon(g1["profiles_rel_B"]["nut"])) < 0.1
    for k in ("sear", "trigger", "sear_vs_nut"):
        assert g0["profiles_rel_B"][k] == g1["profiles_rel_B"][k]
    assert g0["pivots_B"] == g1["pivots_B"]


def test_contact_features_unchanged_by_step():
    cand = _cand()
    assert G.contact_features(cand) == G.contact_features({**cand, "ns_blade_end_step": STEP})
