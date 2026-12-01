"""Tests of the as-built latch geometry reader (TRIG-16).

Expected values are read from other keys of the snapshot (summaries the CAD lane wrote next to the
loops), never typed here. Geometry only: no contact solved, no latch rule evaluated."""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import LineString, MultiPoint, Point, Polygon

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
        # at the outer face the part is the upper lobe only (true at the face; inside 3.75..5.25 the reader
        # returns the same lobe outline, which is not the part there: see test_sections_the_snapshot_does_not_hold)
        z_lobe = P.section(sgn * (y_face - 0.01)).outer.zmin()
        assert abs(z_lobe - lobe["lowest_z_B"]) < 1e-3
        # on the y 0 face it is the whole part with the finger blade
        z_blade = P.section(sgn * 0.01).outer.zmin()
        assert abs(z_blade - blade["lowest_z_B"]) < 1e-3
        assert abs(z_blade - tf["lowest_point_B"][1]) < 1e-3
        # a reader drawing the part from one face cannot give both
        assert z_blade < z_lobe - 20.0
        # the reader's band rule: the blade band ends at the lowered face (snapshot band limit) and the lobe-outline
        # band starts there. This checks the rule, not the part (the CAD blends the blade into the lobe there)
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
    # its mouth is on the outline of the outer faces (drilled into the tail face)
    full = P.section(0.95 * max(P.y_levels)).polygon()
    assert full.exterior.distance(Point(*bh["mouth_centre_B_xz"])) < 0.01
    assert full.contains(Point(*bh["floor_centre_B_xz"]))


def test_sear_blind_hole_is_cut_from_the_section_inside_its_y_band(snap, parts):
    """Audit TRIG-16.1 finding 4: the hole is a void for |y| < r. Its section at y is a rectangle
    2*sqrt(r^2 - y^2) wide and as deep as the hole (flat floor, axis in the mid-plane)."""
    bh = snap["latch_polygons"]["parts"]["Sear-1"]["stack"]["blind_hole"]
    P = parts["Sear-1"]
    r, depth = bh["r"], bh["dimensions"]["D1@Cut-Extrude1@Sear"]
    mouth, floor = np.array(bh["mouth_centre_B_xz"]), np.array(bh["floor_centre_B_xz"])
    in_hole = Point(*(0.5 * (mouth + floor)))
    full = P.section(0.95 * max(P.y_levels)).polygon()
    assert full.contains(in_hole)
    for y in (0.0, 0.5 * r, -0.5 * r, 0.99 * r):
        s = P.section(y)
        poly = s.polygon()
        assert poly.is_valid and poly.geom_type == "Polygon"
        assert not poly.contains(in_hole), y
        assert abs((full.area - poly.area) - 2.0 * math.sqrt(r * r - y * y) * depth) < 1e-3, y
        # the floor of the cut is at the snapshot's floor centre
        assert poly.exterior.distance(Point(*floor)) < 1e-3
    assert abs((full.area - P.section(0.0).polygon().area) - bh["dimensions"]["D1@Sketch2@Sear"] * depth) < 1e-3
    for y in (1.01 * r, -1.01 * r, 3.0):
        assert abs(P.section(y).polygon().area - full.area) < 1e-9
        assert P.section(y).polygon().contains(in_hole)
    # material left behind the floor: the snapshot's own number, from the returned outlines
    ax = np.array(bh["axis_into_material_B_xz"])
    across = np.array([-ax[1], ax[0]])
    floor_edge = LineString([floor - across * r, floor + across * r])
    behind = bh["material_behind_the_floor"]["least_distance_floor_to_sear_outline_mm"]
    assert abs(full.exterior.distance(floor_edge) - behind) < 2e-3
    # and that floor edge is an edge of the section at y 0
    cut = full.difference(P.section(0.0).polygon())
    assert cut.exterior.distance(Point(*(floor + across * r))) < 1e-3 and cut.exterior.distance(Point(*(floor - across * r))) < 1e-3
    assert any("blind hole" in b.note for b in P.bands)


def test_nut_slot_removed_only_in_its_band(parts):
    P = parts["NutV2-1"]
    slot = [b for b in P.bands if b.removed]
    assert len(slot) == 1
    lo, hi = slot[0].y_lo, slot[0].y_hi
    full = P.section(0.5 * (hi + P.y_range[1])).polygon()
    s_slot = P.section(0.5 * (lo + hi))
    poly_slot = s_slot.polygon()
    a_slot = poly_slot.area
    cut = Polygon(slot[0].removed[0].points())
    # one solid piece; the slivers the cut leaves along the arcs it shares with the flat are counted
    assert poly_slot.geom_type == "Polygon" and poly_slot.is_valid
    assert 0.0 < s_slot.slivers_dropped_mm2 < g.SLIVER_MM2
    assert abs((full.area - a_slot - s_slot.slivers_dropped_mm2) - full.intersection(cut).area) < 1e-6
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


# ------------------------------------------------------------- outlines usable as polygons
def _probe_ys(P):
    ys = set()
    for b in P.bands:
        lim = {b.y_lo, b.y_hi} | {v for f in b.features for v in f.y_band}
        for v in lim:
            ys |= {v, v - 1e-6, v + 1e-6, v - 0.005, v + 0.005, v - 0.009, v + 0.009}
        ys.add(0.5 * (b.y_lo + b.y_hi))
    lo, hi = P.y_range
    return sorted(y for y in ys if lo <= y <= hi)


def test_every_returned_loop_is_simple(parts):
    """Audit TRIG-16.1 finding 3: no returned face outline may cross itself."""
    for P in parts.values():
        for f in P.faces:
            for lo in [f.outer] + f.holes:
                assert lo.simple, (f.key, lo.key)
                assert Polygon(lo.points(1e-5)).is_valid


def test_every_section_is_a_valid_polygon(parts):
    """Audit TRIG-16.1 finding 2: section(y) at the band and feature limits, next to them (the spot-face
    notch was a zero-width spike for |y| < 0.0093) and at mid-band."""
    for n, P in parts.items():
        for y in _probe_ys(P):
            s = P.section(y)
            assert s is not None, (n, y)
            assert Polygon(s.outer.points()).is_valid, (n, y)
            poly = s.polygon()
            assert poly.is_valid and poly.geom_type == "Polygon" and poly.area > 0, (n, y)
            # one piece; what cutting the nut slot leaves along shared arcs is discretisation only
            assert s.slivers_dropped_mm2 < g.SLIVER_MM2, (n, y)
            for seg in s.outer.segs:
                assert np.hypot(*(seg.p1 - seg.p0)) > 0.0 or seg.kind == "arc", (n, y)
    for n, sgn in (("TriggerLeft-1", 1.0), ("TriggerRight-1", -1.0)):
        for y in (0.0, 0.005, 0.009, 0.0095):
            assert parts[n].section(sgn * y).polygon().is_valid, (n, y)


def test_points_only_edges_are_trimmed_to_the_exact_vertex(snap, parts):
    """The blade flats at |y| 3.75: the tessellated edges run past the face's real corner (the snapshot's
    max_joint_gap_mm). The reader ends them on the exact arc end, says what it dropped, and closes no
    joint with a line."""
    src = snap["latch_polygons"]["parts"]
    seen = 0
    for n, P in parts.items():
        for f, L in zip(P.faces, src[n]["layers"]):
            for lo, raw in zip([f.outer] + f.holes, sorted(L["loops"], key=lambda q: not q["outer"])):
                if not lo.outer:
                    continue
                gap = [q for q in L["loops"] if q["outer"]][0].get("max_joint_gap_mm", 0.0)
                assert lo.max_gap <= g.JOIN_TOL_MM, f.key          # nothing closed by a straight line
                if gap > g.JOIN_TOL_MM:
                    seen += 1
                    assert lo.trims and not lo.exact
                    assert abs(max(tr["joint_gap_mm"] for tr in lo.trims) - gap) < 1e-4
                    assert abs(max(lo.snapshot_gaps) - gap) < 1e-4
                    for tr in lo.trims:
                        assert tr["vertex_to_polyline_mm"] <= lo.chord_error_bound()
                        # the vertex is the end of an exact arc of the loop
                        assert any(min(np.hypot(*(a.p0 - tr["vertex_B"])), np.hypot(*(a.p1 - tr["vertex_B"]))) < 1e-9
                                   for a in lo.arcs())
                else:
                    assert not lo.trims
    assert seen == 2
    # the right half's flat: the dropped ends lie inside its counterbore (on the left half's tap-drill circle)
    f = parts["TriggerRight-1"].face(-3.75)
    cb = [a for a in f.outer.arcs() if any(np.hypot(*(a.c - c.data["c"])) < 1e-3 and abs(a.r - c.data["r"]) < 1e-9
                                           for c in parts["TriggerRight-1"].features if c.kind == "counterbore")]
    assert len(cb) == 1 and len(f.outer.trims) == 2
    for tr in f.outer.trims:
        assert np.hypot(*(np.array(tr["dropped_end_B"]) - cb[0].c)) < cb[0].r - 1.0


# -------------------------------------------------------------------------- pair y overlaps
def test_nut_sear_y_overlap_is_the_cad_contact_width(snap, parts):
    ns = snap["nut_sear_contact"]
    a = g.y_intervals_at(parts["NutV2-1"], ns["nut_point_B"])
    b = g.y_intervals_at(parts["Sear-1"], ns["sear_point_B"])
    w = sum(hi - lo for lo, hi in g.intersect_intervals(a, b))
    assert abs(w - ns["y_overlap"]["contact_width_mm"]) < 1e-9


@pytest.fixture(scope="module")
def pairs(snap, parts):
    return {r["pair"]: r for r in g.pair_table(parts, snap)}


def _independent(parts, row, chord):
    A = parts[row["section_a"][0]].section(row["section_a"][1]).outer
    B = parts[row["section_b"][0]].section(row["section_b"][1]).outer
    pa, pb = Polygon(A.points(chord)), Polygon(B.points(chord))
    return pa, pb


def test_pair_gaps_are_the_distances_of_the_returned_outlines(snap, parts, pairs):
    """Audit TRIG-16.1 finding 1: the gap column is computed from the outlines the reader returns, for
    both pairs, and not copied from a snapshot key."""
    for name in ("nut-sear", "sear-trigger"):
        row = pairs[name]
        pa, pb = _independent(parts, row, 1e-5)
        assert abs(row["gap_mm"] - pa.distance(pb)) < 1e-9, name
        assert abs(row["overlap_mm2"] - pa.intersection(pb).area) < 1e-9, name
        assert row["interfere"] == (pa.intersection(pb).area > 0.0)
        # the two named points are on the two outlines
        assert pa.exterior.distance(Point(*row["point_a_B"])) < 1e-6
        assert pb.exterior.distance(Point(*row["point_b_B"])) < 1e-6
        d = float(np.hypot(*(np.array(row["point_a_B"]) - np.array(row["point_b_B"]))))
        assert abs(d - (row["depth_mm"] if row["interfere"] else row["gap_mm"])) < 1e-6
        # no other pair of sections of the two parts is closer or deeper
        names = {"nut-sear": (["NutV2-1"], ["Sear-1"]), "sear-trigger": (["Sear-1"], ["TriggerLeft-1", "TriggerRight-1"])}[name]
        for na in names[0]:
            for nb in names[1]:
                for ba in parts[na].bands:
                    for bb in parts[nb].bands:
                        qa = Polygon(parts[na].section(0.5 * (ba.y_lo + ba.y_hi)).outer.points(1e-4))
                        qb = Polygon(parts[nb].section(0.5 * (bb.y_lo + bb.y_hi)).outer.points(1e-4))
                        assert qa.distance(qb) >= row["gap_mm"] - 2e-4
    # the snapshot's own nut-sear summary is kept next to it, marked superseded, and is not the gap
    ns = pairs["nut-sear"]
    assert ns["snapshot_summary_superseded"]["min_gap_mm_in_saved_pose"] == snap["nut_sear_contact"]["min_gap_mm_in_saved_pose"]
    assert ns["gap_mm"] != ns["snapshot_summary_superseded"]["min_gap_mm_in_saved_pose"]
    # y overlap at the place the outlines really meet, and at the snapshot's place
    assert abs(ns["common_width_mm"] - snap["nut_sear_contact"]["y_overlap"]["contact_width_mm"]) < 1e-9
    assert abs(ns["snapshot_summary_superseded"]["common_width_there_mm"] - ns["common_width_mm"]) < 1e-9


def test_pair_gaps_do_not_move_with_the_discretisation(parts, pairs):
    """Audit TRIG-16.1 finding 5: the reported number equals the closed form of the two features it lies
    on, and holds when the chord is ten times finer."""
    for name in ("nut-sear", "sear-trigger"):
        row = pairs[name]
        value = row["depth_mm"] if row["interfere"] else row["gap_mm"]
        assert row["exact_mm"] is not None, name
        assert abs(value - row["exact_mm"]) < 5e-6, name
        A = parts[row["section_a"][0]].section(row["section_a"][1]).outer
        B = parts[row["section_b"][0]].section(row["section_b"][1]).outer
        fine = g.closest_approach(A, B, chord=1e-6)
        assert abs((fine["depth_mm"] if fine["interfere"] else fine["gap_mm"]) - value) < 5e-6, name
        assert fine["on_a"] == row["on_a"] and fine["on_b"] == row["on_b"]
    st = pairs["sear-trigger"]
    assert st["feature_a"]["kind"] == "arc" and st["feature_b"]["kind"] == "arc"
    # closed form written out here: corner radius inside an inside radius = R - r - centre distance
    ra, rb = st["feature_a"]["r"], st["feature_b"]["r"]
    d = float(np.hypot(*(np.array(st["feature_a"]["c_B"]) - np.array(st["feature_b"]["c_B"]))))
    assert abs(st["gap_mm"] - (max(ra, rb) - min(ra, rb) - d)) < 5e-6


def test_doc_and_tables_carry_the_pair_numbers_of_the_reader(pairs):
    """The committed tables and the doc quote what pair_table returns (regenerate with
    python docs/trigger_v3/make_asbuilt_geometry.py)."""
    import json
    docs = Path(g.REPO) / "docs" / "trigger_v3"
    tab = {r["pair"]: r for r in json.loads((docs / "asbuilt_geometry_tables.json").read_text(encoding="utf-8"))["pairs"]}
    md = (docs / "asbuilt_geometry.md").read_text(encoding="utf-8")
    for name in ("nut-sear", "sear-trigger"):
        row = pairs[name]
        for k in ("gap_mm", "depth_mm", "overlap_mm2", "exact_mm", "common_width_mm"):
            assert abs(tab[name][k] - row[k]) < 1e-6, (name, k)
        value = row["depth_mm"] if row["interfere"] else row["gap_mm"]
        assert f"{value:.4f}" in md, name
        assert f"{row['common_width_mm']:.2f}" in md
    assert tab["nut-closer"]["overlap"] is None


# ------------------------------------------------------------------------------ isolation
def test_no_existing_module_imports_the_reader():
    root = Path(g.__file__).resolve().parents[2]
    me = {Path(g.__file__).name, Path(__file__).name}
    for p in root.rglob("*.py"):
        if p.name in me:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        assert not re.search(r"asbuilt_geometry", txt), p


def test_sections_the_snapshot_does_not_hold(snap, parts):
    """Audit TRIG-16.2 findings 1 and 2: where section(y) is not the part, the section says so."""
    # trigger 3.75 < |y| < 5.25: lobe outline, not exact, bracketed from outside by the y 0 outline (notch closed)
    from shapely.geometry import Polygon
    for n, sgn in (("TriggerLeft-1", 1.0), ("TriggerRight-1", -1.0)):
        st = snap["latch_polygons"]["parts"][n]["stack"]
        y_cut = max(abs(st["bands"][0]["y_from"]), abs(st["bands"][0]["y_to"]))
        y_face = max(abs(st["bands"][1]["y_from"]), abs(st["bands"][1]["y_to"]))
        for y in (y_cut + 0.01, 0.5 * (y_cut + y_face), y_face - 0.01):
            s = parts[n].section(sgn * y)
            assert not s.exact and s.bracket_outer is not None
            assert "only at the face" in s.note and "bracket_outer" in s.note
            inner, outer = Polygon(s.outer.points(1e-4)), Polygon(s.bracket_outer.points(1e-4))
            assert outer.is_valid and outer.area > inner.area + 100.0
            assert inner.difference(outer).area < 1e-3           # the lobe outline lies inside the bracket
            assert s.bracket_outer.zmin() < s.outer.zmin() - 20.0  # the bracket carries the blade
        # the blade bands are the mid-plane section: not exact, no bracket
        assert not parts[n].section(sgn * 1.0).exact and parts[n].section(sgn * 1.0).bracket_outer is None
    # nut |y| < 1.5: slot cut as the wall face loop at every y, floor not in the snapshot, said with the fillet
    N = parts["NutV2-1"]
    hw = 0.5 * abs(snap["latch_polygons"]["parts"]["NutV2-1"]["stack"]["bands"][1]["y_to"]
                   - snap["latch_polygons"]["parts"]["NutV2-1"]["stack"]["bands"][1]["y_from"])
    fil = [t for t in N.edge_treatments if abs(t["value"] - hw) < 1e-9 and "Fillet" in t["dimension"]]
    assert fil
    for y in (0.0, 0.75, 1.49):
        s = N.section(y)
        assert s.removed and not s.exact
        assert "slot floor between the walls is not in the snapshot" in s.note and fil[0]["dimension"] in s.note
    # the nut head flats (1.5 < |y| < 3.4) are not exact either; the sear is
    assert not N.section(2.5).exact and not N.section(-2.5).exact
    assert all(parts["Sear-1"].section(y).exact for y in (0.0, 0.5, 3.0, -5.0))
