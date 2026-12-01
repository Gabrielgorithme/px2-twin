"""Tests of the as-built latch geometry reader (TRIG-16).

Expected values are read from other keys of the snapshot (summaries the CAD lane wrote next to the
loops), never typed here. Geometry only: no contact solved, no latch rule evaluated."""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import MultiPoint, Point, Polygon

from px2_twin.sims.latch_contact import asbuilt_geometry as g


@pytest.fixture(scope="module")
def snap():
    return g.load_snapshot_json()


@pytest.fixture(scope="module")
def parts():
    return g.load_asbuilt()


def _close(a, b, tol=1e-4):
    return np.allclose(np.asarray(a, float), np.asarray(b, float), atol=tol, rtol=0)


# ----------------------------------------------------------------------------------- the reader
def test_reads_the_four_parts_with_all_their_faces(snap, parts):
    src = snap["latch_polygons"]["parts"]
    assert set(parts) == {"NutV2-1", "Sear-1", "TriggerLeft-1", "TriggerRight-1"}
    for n, P in parts.items():
        assert sorted(f.y for f in P.faces) == sorted(float(y) + 0.0 for y in src[n]["y_levels"])
        assert len(P.faces) == len(src[n]["layers"])
        assert P.pivot_B == tuple(src[n]["pivot_B"])


def test_pivots_are_the_cad_ones(snap, parts):
    assert _close(parts["NutV2-1"].pivot_B, snap["nut_pivot"]["value_B"], 0)
    assert _close(parts["TriggerLeft-1"].pivot_B, snap["trigger_finger"]["pivot_B"], 0)
    assert _close(parts["TriggerRight-1"].pivot_B, snap["trigger_finger"]["pivot_B"], 0)
    # independent: every part has a hole loop centred on its pivot (the pivot bore)
    for P in parts.values():
        cs = [h.circle[0] for f in P.faces for h in f.holes if h.circle is not None]
        assert min(np.hypot(*(np.array(cs) - P.pivot_B).T)) < 1e-4, P.name


def test_pivot_frame_is_b_axes_about_the_pivot(parts):
    P = parts["Sear-1"]
    o = P.section(0.0).outer
    rel = P.to_pivot(o.points())
    assert _close(rel + np.array(P.pivot_B), o.points(), 1e-12)
    assert _close(P.to_pivot(np.array([P.pivot_B]))[0], [0.0, 0.0], 0)
    lp = P.loop_in_pivot_frame(o)
    assert abs(lp.area() - o.area()) < 1e-9


def test_loops_keep_exact_arcs_where_given(snap, parts):
    src = snap["latch_polygons"]["parts"]
    for n, P in parts.items():
        for f, L in zip(P.faces, src[n]["layers"]):
            n_arcs = sum(s["type"] == "arc" for lo in L["loops"] if lo["outer"] for s in lo["segments"])
            n_circ = sum(s["type"] == "circle" for lo in L["loops"] if lo["outer"] for s in lo["segments"])
            assert len(f.outer.arcs()) == n_arcs + 2 * n_circ, f.key
            n_poly = sum(s["type"] == "polyline" for lo in L["loops"] for s in lo["segments"])
            assert sum(lo.polyline_edges for lo in [f.outer] + f.holes) == n_poly
            assert f.outer.exact == (n_poly == 0 and f.outer.max_gap <= g.JOIN_TOL_MM)


def test_points_only_loops_say_so_with_a_chord_bound(parts):
    rows = g.area_table(parts)
    pl = [r for r in rows if r["polyline_edges"]]
    assert pl, "the snapshot has spline edges on the trigger faces"
    for r in pl:
        assert not r["exact"]
        assert 0.0 < r["chord_error_bound"] < 0.05, r
    for r in rows:
        if not r["polyline_edges"]:
            assert r["chord_error_bound"] == 0.0


def test_layer_areas_match_the_cad_exact_areas(parts):
    """Area of each returned face outline (outer - holes) vs the snapshot's exact face area.
    Tolerance per face = area_error_bound (stated in the module) + 0.0005 rounding."""
    for r in g.area_table(parts):
        assert abs(r["diff"]) <= r["tolerance"], r
        if r["exact"]:
            assert r["tolerance"] < 0.02


def test_band_outline_areas_match_the_stack_summary(snap, parts):
    """The stack's outline_area_mm2 is the area of the face loop named for the band (y 0 loop with its
    notch for the blade band, the outer-face loop for the lobe band)."""
    for n in ("TriggerLeft-1", "TriggerRight-1"):
        src = snap["latch_polygons"]["parts"][n]["stack"]
        P = parts[n]
        corners = np.array(src["spot_face"]["notch_on_y0_outline_B_xz"], float)
        notch_area = MultiPoint(corners).convex_hull.area
        for sb in src["bands"]:
            lo, hi = sorted((sb["y_from"], sb["y_to"]))
            if lo <= 0.0 <= hi:
                sgn = 1.0 if hi > 0 else -1.0
                assert abs(P.section(sgn * 1e-6).outer.area() - sb["outline_area_mm2"]) < 0.01
                closed = P.section(sgn * 0.5 * (src["spot_face"]["cylinder"]["r"] + max(abs(lo), abs(hi))))
                assert abs(closed.outer.area() - (sb["outline_area_mm2"] + notch_area)) < 0.01
            else:
                assert abs(P.section(0.5 * (lo + hi)).outer.area() - sb["outline_area_mm2"]) < 0.01


# ------------------------------------------------------------------------------ check cases
def test_nut_lower_flank_is_the_cad_arc_about_the_bore(snap, parts):
    exp = snap["nut_pivot"]["discrepancy_1mm"]["shape_comparison"]["cad_lower_flank"]
    P = parts["NutV2-1"]
    hit = [a for a in P.section(3.0).outer.arcs() if abs(a.r - exp["r"]) < 1e-4]
    assert len(hit) == 1
    a = hit[0]
    assert np.hypot(*(a.c - np.array(P.pivot_B))) < 1e-3
    assert abs(abs(math.degrees(a.sweep)) - exp["span_deg"]) < 0.01
    # the flank also exists in the slot band (the slot is in the head, not on the flank)
    assert any(abs(s.r - exp["r"]) < 1e-4 for s in P.section(0.0).outer.arcs())


def test_trigger_upper_lobe_and_blade_by_y(snap, parts):
    tf = snap["trigger_finger"]
    for n, sgn in (("TriggerLeft-1", 1.0), ("TriggerRight-1", -1.0)):
        st = {round(abs(b["y_to"]) if abs(b["y_to"]) > abs(b["y_from"]) else abs(b["y_from"]), 4): b
              for b in snap["latch_polygons"]["parts"][n]["stack"]["bands"]}
        lobe = st[max(st)]                      # the band that reaches the outer face
        blade = st[min(st)]                     # the band from the mid-plane
        P = parts[n]
        y_face = max(abs(y) for y in P.y_levels)
        # at the outer face the part is the upper lobe only
        z_lobe = P.section(sgn * (y_face - 0.01)).outer.zmin()
        assert abs(z_lobe - lobe["lowest_z_B"]) < 1e-3
        # on the y 0 face it is the whole part with the finger blade
        z_blade = P.section(sgn * 0.01).outer.zmin()
        assert abs(z_blade - blade["lowest_z_B"]) < 1e-3
        assert abs(z_blade - tf["lowest_point_B"][1]) < 1e-3
        # a reader drawing the part from one face cannot give both
        assert z_blade < z_lobe - 20.0
        # the blade band ends at the lowered face (snapshot band limit), the lobe band starts there
        y_cut = max(abs(blade["y_from"]), abs(blade["y_to"]))
        assert abs(P.section(sgn * (y_cut - 0.01)).outer.zmin() - blade["lowest_z_B"]) < 1e-3
        assert abs(P.section(sgn * (y_cut + 0.01)).outer.zmin() - lobe["lowest_z_B"]) < 1e-3


def test_spot_face_notch_only_below_its_y_limit(snap, parts):
    for n, sgn in (("TriggerLeft-1", 1.0), ("TriggerRight-1", -1.0)):
        sf = snap["latch_polygons"]["parts"][n]["stack"]["spot_face"]
        r = sf["cylinder"]["r"]
        inside_notch = 0.5 * (np.array(sf["mouth_centre_B_xz"]) + np.array(sf["floor_centre_B_xz"]))
        q = Point(*inside_notch)
        P = parts[n]
        for y in (0.0, 0.5 * r, 0.95 * r):
            s = P.section(sgn * y)
            assert not s.polygon().contains(q), (n, y)
            exp_len = 2.0 * math.sqrt(r * r - y * y)
            depth = sf["dimensions"]["D1@Cut-Extrude3@TriggerLeft"]
            assert abs(s.outer.area() - (P.section(sgn * (r + 0.1)).outer.area() - exp_len * depth)) < 1e-3
        for y in (1.01 * r, 3.0):
            assert P.section(sgn * y).polygon().contains(q), (n, y)
        # at the limit the notch has closed
        lim = max(abs(v) for v in sf["y_band_this_half"])
        assert abs(lim - r) < 1e-9


def test_sear_blind_hole_is_a_feature_of_the_mid_plane_layer(snap, parts):
    bh = snap["latch_polygons"]["parts"]["Sear-1"]["stack"]["blind_hole"]
    P = parts["Sear-1"]
    f0 = [f for f in P.section(0.0).features if f.kind == "blind_hole"]
    assert len(f0) == 1
    f = f0[0]
    assert abs(f.data["d"] - bh["dimensions"]["D1@Sketch2@Sear"]) < 1e-9
    assert _close(f.data["mouth_centre_B_xz"], bh["mouth_centre_B_xz"], 0)
    assert _close(f.data["floor_centre_B_xz"], bh["floor_centre_B_xz"], 0)
    assert f.y_band == tuple(bh["y_band"])
    # not on the outer layers
    assert not [f for f in P.section(0.95 * max(P.y_levels)).features if f.kind == "blind_hole"]
    # its mouth is on the sear outline (drilled into the tail face), its floor inside the material
    poly = P.section(0.0).polygon()
    assert poly.exterior.distance(Point(*bh["mouth_centre_B_xz"])) < 0.01
    assert poly.contains(Point(*bh["floor_centre_B_xz"]))


def test_nut_slot_removed_only_in_its_band(parts):
    P = parts["NutV2-1"]
    slot = [b for b in P.bands if b.removed]
    assert len(slot) == 1
    lo, hi = slot[0].y_lo, slot[0].y_hi
    full = P.section(0.5 * (hi + P.y_range[1])).polygon()
    a_slot = P.section(0.5 * (lo + hi)).polygon().area
    cut = Polygon(slot[0].removed[0].points())
    assert abs((full.area - a_slot) - full.intersection(cut).area) < 1e-6
    # the slot wall face reaches outside the +-3.4 flat: edge fillets round the string groove (reported)
    assert cut.difference(full).area == pytest.approx(P.notes["slot_face_outside_flat_mm2"], abs=1e-6)
    assert cut.difference(full).bounds[1] >= slot[0].removed[0].zmin() - 1e-9


def test_counterbores_of_the_right_half(snap, parts):
    P = parts["TriggerRight-1"]
    cb = [f for f in P.features if f.kind == "counterbore"]
    assert len(cb) == 2
    assert "counterbores" in snap["latch_polygons"]["parts"]["TriggerRight-1"]
    assert not [f for f in parts["TriggerLeft-1"].features if f.kind == "counterbore"]
    for f in cb:
        y_in = 0.5 * sum(f.y_band)
        hole = [h for h in P.section(y_in).holes if h.circle is not None and np.hypot(*(h.circle[0] - f.data["c"])) < 1e-3]
        assert len(hole) == 1 and abs(hole[0].circle[1] - f.data["r"]) < 1e-9


# -------------------------------------------------------------------------- pair y overlaps
def test_nut_sear_y_overlap_is_the_cad_contact_width(snap, parts):
    ns = snap["nut_sear_contact"]
    a = g.y_intervals_at(parts["NutV2-1"], ns["nut_point_B"])
    b = g.y_intervals_at(parts["Sear-1"], ns["sear_point_B"])
    w = sum(hi - lo for lo, hi in g.intersect_intervals(a, b))
    assert abs(w - ns["y_overlap"]["contact_width_mm"]) < 1e-9


# ------------------------------------------------------------------------------ isolation
def test_no_existing_module_imports_the_reader():
    root = Path(g.__file__).resolve().parents[2]
    me = {Path(g.__file__).name, Path(__file__).name}
    for p in root.rglob("*.py"):
        if p.name in me:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        assert not re.search(r"asbuilt_geometry", txt), p
