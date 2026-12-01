"""STR-13 tests: the feasible set is read from the merged CAD-10 file, and the family rules do what they say.
No draw_force solve here (cheap)."""

from __future__ import annotations

import math

import pytest

from px2_twin.sims.string_opt import buildable as B
from px2_twin.sims.string_opt.buildable_report import stack_z


def test_numbers_come_from_the_cad_files():
    p = B.post_numbers()
    assert p["flange_R"] == 7.5 and p["post_keepout_R"] == 8.0 and p["pose_margin"] == 3.0
    assert p["groove_z_new"] == 21.18 and p["groove_z_slot"] == 20.0
    assert B.R6_END_CAD11 == pytest.approx(132.079)
    assert B.KEEP_OUT == pytest.approx(42.565, abs=1e-3)


def test_regions_are_symmetric_pairs_and_contain_cad10_points():
    reg = B.regions()
    env = B.envelope()
    roomy = env["anchors"]["roomy_pair_for_B(-165,-15)"]["point"]
    assert B.in_region(reg["body"], *roomy)
    # the slot as drawn: today's knob is on it, 5.0 mm long
    assert reg["slot"].length == pytest.approx(5.0, abs=0.02)
    assert B.in_region(reg["slot"], -188.19, 27.68)
    # the symmetric body region is the smaller one: the -Y front-pin hardware stands 9.0 mm proud
    assert reg["body"].area < reg["body_plus_y_only"].area
    # along the front-pin travel the -Y rule (|y| >= 29.5) binds the pair: y 25 at x -120 is out
    assert not B.in_region(reg["body"], -120.0, 25.0)
    # B(-165, -15) and the withdrawn pocket points are not in any region
    for x, y in ((-165.0, 15.0), (-171.5, 21.0), (-174.0, 21.0), (-176.5, 21.0)):
        assert not any(B.in_region(reg[k], x, y) for k in ("body", "between", "ear", "slot"))


def _row(**kw):
    r = dict(status="ok", track="mesh", post_axle_min_mm=60.0, brace_x=-40.0, strain_pct=0.70, axle_full_N=200.0,
             peak_N=400.0, stored_J=10.0, fill=0.30, stroke_mm=145.0, pri_leave_brace_deg=140.0, min_Tp_N=20.0)
    r.update(kw)
    return r


def test_family_rules():
    r = _row()
    e1 = B.evaluate(r, "P1_w30")
    assert e1["ok"] and e1["E_J"] == pytest.approx(517.0 * 0.30 * 0.145)
    assert e1["width"] == pytest.approx(B.width_for_peak(400.0, 5.0))
    assert B.evaluate(r, "P1_w25")["why"] == "width"  # 25.85 mm needed
    e2 = B.evaluate(_row(peak_N=300.0), "P2")
    assert e2["ok"] and e2["width"] == 30.0 and e2["E_J"] == pytest.approx(10.0 * B.k_section(30.0))
    e2 = B.evaluate(_row(peak_N=300.0), "P2")
    e25 = B.evaluate(_row(peak_N=300.0), "P2_w25")
    assert e25["width"] == 25.0 and e25["E_J"] < e2["E_J"]
    # strain over the cap
    assert B.evaluate(_row(strain_pct=0.9), "P2")["why"] == "strain"
    # keep-out, catch, track
    assert B.evaluate(_row(post_axle_min_mm=40.0), "P2")["why"] == "cam_keep_out_STR02"
    assert B.evaluate(_row(brace_x=-30.0), "P2")["why"] == "brace_forward_of_catch"
    assert B.evaluate(_row(track="twin"), "P2")["why"] == "track"
    # CAD-11 flag
    assert B.evaluate(_row(pri_leave_brace_deg=100.0), "P2")["flat"] is True
    # 600 N cap cuts the width
    big = B.evaluate(_row(peak_N=600.0), "P2")
    assert big["peak_N"] == pytest.approx(600.0) and big["width"] < 30.0


def test_brace_floor():
    # audit STR-13.1 F2: a pick needs FLOOR_N of primary tension at brace at its own width; floor=0 keeps "> 0" only
    assert B.FLOOR_N == 5.0
    k30 = B.k_section(30.0)
    low = _row(peak_N=300.0, min_Tp_N=4.9 / k30)
    assert B.evaluate(low, "P2")["why"] == "brace_floor"
    assert B.evaluate(low, "P2", floor=0.0)["ok"]
    assert B.evaluate(_row(peak_N=300.0, min_Tp_N=5.1 / k30), "P2")["ok"]


def test_root_moment_uses_the_distance_and_the_full_moment():
    # audit STR-13.1 F3: arm = distance to the farthest root point, M = rx*Fy - ry*Fx over the draw
    from px2_twin.sims.string_opt.buildable_report import riser_front_edge, root_moment

    edge = riser_front_edge()
    assert edge[0][0] == pytest.approx(-235.64) and edge[0][1] == pytest.approx(0.2, abs=0.05)
    assert edge[1][1] == pytest.approx(6.07, abs=0.01)  # the outline vertex; then a chamfer to (-236.97, 11.01)
    curve = [dict(draw_mm=0.0, Ts_N=100.0, Fx=100.0, Fy=0.0), dict(draw_mm=10.0, Ts_N=300.0, Fx=0.0, Fy=300.0)]
    m = root_moment("between", (-140.0, 60.0), curve)
    far = max(math.hypot(-140.0 - p[0], 60.0 - p[1]) for p in edge)
    assert m["arm_mm"] == pytest.approx(far)
    assert m["M_bound_Nm"] == pytest.approx(300.0 * far / 1000.0)
    # Fy = 300 at rx = 95.64: Mz = 95.64 * 300; Fx = 100 at ry = 59.8: 5.98 N*m, smaller
    assert m["M_inplane_max_Nm"] == pytest.approx(95.64 * 300.0 / 1000.0, rel=1e-6)


def test_stack_grown_outward():
    s = stack_z(30.0)
    assert s["z_centres"] == pytest.approx([4.3 - 2.5, 42.5 + 2.5])
    assert s["lower_limb_z"][1] == pytest.approx(16.8) and s["upper_limb_z"][0] == pytest.approx(30.0)
    assert stack_z(25.0)["grown_per_side_mm"] == 0.0


def test_section_line_states_stock_and_bound():
    from px2_twin.sims.string_opt.buildable_tables import section_line

    s30 = section_line(30.0)
    assert "30 mm strip full width" in s30 and "rectangular" in s30 and "bound" in s30
    assert "25 mm strip full width" in section_line(25.0)
    assert "30 mm strip ripped" in section_line(27.3)
    assert section_line(20.0).startswith("25 mm strip ripped")


def test_probe_points_lie_in_unmapped_parts_of_the_regions():
    from shapely.geometry import Point, box

    from px2_twin.sims.string_opt.buildable_probe import MAP_BOX, probe_points

    reg = B.regions()
    pts = probe_points()
    assert pts
    for name, x, y in pts:
        car = name.split("_")[0]
        assert B.in_region(reg[car], x, y)
        assert not box(*MAP_BOX).contains(Point(x, y))
