"""STR-09 tests: over-travel to the rear stop, latched position, string holders, membrane strain, conservation,
STR-01 unchanged."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.string_opt.metrics import with_overrides
from px2_twin.sims.string_opt.positions import holders, primary_track, work_to

REPO = Path(__file__).resolve().parents[3]
FULL_X, LATCHED_X, REAR_X, REAR_HX_X = -183.643, -183.126, -185.440, -186.320  # frame B, string x
XS = [FULL_X, LATCHED_X, REAR_X, REAR_HX_X]
NAMES = ("full", "latched", "rear", "rear_hx")
Y_CAD_LOAD, Y_NUT, Y_HOOK_IN, Y_HOOK_OUT = 5.352, 3.5236, 8.1, 10.0  # kink y of each holder


@pytest.fixture(scope="module")
def cad():
    return load_snapshot()


@pytest.fixture(scope="module")
def frozen(cad):
    """Engine geometry: string bent at the CAD Load kink (y 5.352) in the sweep and the probes."""
    d = load_preset("frozen_2026_11_29")
    out, probes = DRAW_SIM.solve_at_string_x(d, cad, XS)
    return d, out, dict(zip(NAMES, probes))


@pytest.fixture(scope="module")
def held(cad):
    """The same string on the nut and on the hook plates (inner and outer face)."""
    d = load_preset("frozen_2026_11_29")
    res = {}
    for y in (Y_NUT, Y_HOOK_IN, Y_HOOK_OUT):
        out, probes = DRAW_SIM.solve_at_string_x(d, cad, XS, kink_y=y)
        res[y] = (out, dict(zip(NAMES, probes)))
    return res


def test_points_to_full_draw_unchanged_from_str01(frozen):
    """Every committed STR-01 curve value (docs/strings/baseline_curve_E35.csv) is reproduced exactly."""
    _, out, _ = frozen
    rows = list(csv.DictReader(open(REPO / "docs" / "strings" / "baseline_curve_E35.csv", encoding="utf-8")))
    pts = out.points
    assert len(rows) == len(pts) + 1  # brace row + points
    for r, p in zip(rows[1:], pts):
        assert float(r["draw_mm"]) == round(p.draw_mm, 3)
        assert float(r["string_x_B"]) == round(p.string_x_B, 3)
        assert float(r["hook_N"]) == round(p.hook_N, 3)
        assert float(r["Ts_N"]) == round(p.Ts_N, 3)
        assert float(r["strain_pct"]) == round(p.strain_pct, 5)
        assert float(r["U_J"]) == round(p.U_J, 5)
        assert float(r["phi_deg"]) == round(p.phi_deg, 3)
    # Full-draw results are still defined at full draw, not at the rear stop
    assert out.points[-1].string_x_B == pytest.approx(FULL_X, abs=1e-9)
    assert out.peak_hook_N == pytest.approx(517.0122, abs=1e-3)
    assert out.stroke_mm == pytest.approx(145.5957, abs=1e-3)
    assert out.kink_y_B == Y_CAD_LOAD == out.string_length_kink_y_B
    assert all(p.kink_y_B == Y_CAD_LOAD for p in pts)


def test_overtravel_is_on_the_hooks_and_reaches_rear_stop(frozen, cad):
    """Engine run: past full draw the string is on the hook plates (outer face), solved to the rear stop."""
    d, out, pr = frozen
    ov = out.overtravel_points
    cg = d.carriage
    assert out.overtravel_kink_y_B == max(d.plates_sliders.plate_y_band) == Y_HOOK_OUT
    assert all(p.kink_y_B == Y_HOOK_OUT for p in ov)
    assert out.overtravel_end_string_x_B == pytest.approx(cg.rear_stop_x_B + cg.hx, abs=1e-9)  # -186.320
    assert ov[0].string_x_B == pytest.approx(FULL_X, abs=1e-9)  # hook-held state at full-draw x
    assert ov[-1].string_x_B == pytest.approx(out.overtravel_end_string_x_B, abs=1e-9)
    assert ov[-1].string_x_B < REAR_X  # covers latch_contact's rear stop too
    assert "solved to" in out.overtravel_note and "10.000" in out.overtravel_note
    # the hooks are wider than the CAD Load kink: less string left for the cams, so more force at the same x
    assert ov[0].hook_N > out.points[-1].hook_N + 50.0
    xs = [p.string_x_B for p in ov]
    assert all(b < a for a, b in zip(xs, xs[1:]))
    f = [p.hook_N for p in ov]
    assert all(b > a for a, b in zip(f, f[1:]))  # still rising: the over-travel peak is at the rear stop
    phi = [p.phi_deg for p in ov]
    assert max(abs(b - a) for a, b in zip(phi, phi[1:])) < 1.0  # continuous, unwrapped
    assert all(p is not None for p in pr.values())
    # audit STR-09.1 O3: on the hooks the string leaves the R6 corner inside the over-travel
    assert primary_track(ov[0], cad)["segment"] == "R6 corner"
    assert primary_track(ov[-1], cad)["segment"] == "R33 arc"


def test_engine_overtravel_equals_a_whole_run_on_the_hooks(frozen, held):
    """Moving the kink at full draw and sweeping back gives the same states as drawing on the hooks from brace."""
    _, out, _ = frozen
    out_h, pr_h = held[Y_HOOK_OUT]
    ov = out.overtravel_points
    assert ov[0].hook_N == pytest.approx(out_h.points[-1].hook_N, abs=1e-5)
    assert ov[0].U_J == pytest.approx(out_h.points[-1].U_J, abs=1e-8)
    assert ov[-1].hook_N == pytest.approx(pr_h["rear_hx"].hook_N, abs=1e-5)
    assert ov[-1].strain_total_pct == pytest.approx(pr_h["rear_hx"].strain_total_pct, abs=1e-8)
    assert len(out_h.overtravel_points) == len(ov) - 1  # same holder: the list starts one step past full draw
    for a, b in zip(ov[1:], out_h.overtravel_points):
        assert a.hook_N == pytest.approx(b.hook_N, abs=1e-5)


def test_probes_match_the_list(frozen, held):
    _, out, pr = frozen
    full = out.points[-1]
    assert pr["full"].hook_N == pytest.approx(full.hook_N, abs=1e-6)
    assert pr["full"].U_J == pytest.approx(full.U_J, abs=1e-9)
    for y in (Y_NUT, Y_HOOK_OUT):
        out_h, pr_h = held[y]
        pts = out_h.points + out_h.overtravel_points
        assert pr_h["rear_hx"].hook_N == pytest.approx(out_h.overtravel_points[-1].hook_N, abs=1e-6)
        sx = np.array([p.string_x_B for p in pts])
        fh = np.array([p.hook_N for p in pts])
        o = np.argsort(sx)
        for k in ("latched", "rear"):
            assert pr_h[k].hook_N == pytest.approx(float(np.interp(pr_h[k].string_x_B, sx[o], fh[o])), abs=0.05)


def test_values_on_the_cad_load_kink(frozen):
    """Reference geometry (first submission; CORE-04 read 511.6 N / 19.78 J absolute U at the latched x)."""
    _, out, pr = frozen
    assert pr["latched"].hook_N == pytest.approx(511.57, abs=0.01)
    assert pr["latched"].U_J == pytest.approx(19.782, abs=0.001)
    assert pr["latched"].U_J - out.brace.U_J == pytest.approx(19.497, abs=0.001)
    assert pr["rear"].hook_N == pytest.approx(536.32, abs=0.01)
    assert pr["rear_hx"].hook_N == pytest.approx(546.00, abs=0.01)
    assert pr["rear"].strain_pct == pytest.approx(1.0181, abs=1e-4)


def test_values_per_holder(held):
    """Simulated, E 35 assumed. Audit STR-09.1 finding 1 gives the same figures from an independent patch."""
    out_n, nut = held[Y_NUT]
    assert nut["latched"].hook_N == pytest.approx(490.54, abs=0.01)
    assert nut["latched"].U_J - out_n.brace.U_J == pytest.approx(18.766, abs=0.001)
    _, inner = held[Y_HOOK_IN]
    _, outer = held[Y_HOOK_OUT]
    assert inner["rear"].hook_N == pytest.approx(572.91, abs=0.01)
    assert inner["rear_hx"].hook_N == pytest.approx(583.36, abs=0.01)
    assert outer["rear"].hook_N == pytest.approx(600.81, abs=0.01)
    assert outer["rear_hx"].hook_N == pytest.approx(611.27, abs=0.01)
    assert outer["rear_hx"].strain_pct == pytest.approx(1.0600, abs=1e-4)
    assert outer["rear_hx"].strain_total_pct == pytest.approx(1.0706, abs=1e-4)
    assert outer["full"].hook_N == pytest.approx(578.81, abs=0.01)


def _half_length(p, cad) -> float:
    """Primary half length rebuilt from the point's own geometry, closed form, without the solver's routines:
    straight from y = 0 to the kink, R 1.5 arc, span to the cam, wrap on the track back to its fixed end."""
    r = cad.hook_pin_r_mm
    u = np.array(p.u_primary)
    t = np.array(p.primary_tangent_xy)
    w = -u
    q = np.array([p.pin_x_B, p.kink_y_B]) + r * np.array([-w[1], w[0]])  # where the string leaves the arc
    beta = math.acos(-u[1])
    span = float(np.hypot(*(q - t)))
    tr = primary_track(p, cad)
    a1, a2, fl = cad.cam.primary_arcs[0], cad.cam.primary_arcs[1], cad.cam.primary_flat
    full_r33 = math.radians(abs(a1.a0_deg - a1.a1_deg)) * a1.radius
    flat = math.hypot(fl.p1[0] - fl.p0[0], fl.p1[1] - fl.p0[1])
    if tr["segment"] == "R6 corner":
        wrap = full_r33 + flat + math.radians(a2.a0_deg - tr["corner_angle_deg"]) * a2.radius
    elif tr["segment"] == "R33 arc":
        ang = math.degrees(math.atan2(tr["local_xy"][1] - a1.center[1], tr["local_xy"][0] - a1.center[0])) % 360.0
        wrap = math.radians(a1.a0_deg - ang) * a1.radius
    else:
        wrap = full_r33 + (tr["local_xy"][1] - fl.p0[1])
    return p.kink_y_B + r * beta + span + wrap


def test_same_string_on_every_holder(frozen, held, cad):
    """The holder changes where the string bends, not the string: length, brace and cable are the same."""
    _, out, pr = frozen
    cases = [(out, pr)] + [held[y] for y in (Y_NUT, Y_HOOK_IN, Y_HOOK_OUT)]
    for o, probes in cases:
        assert o.Lp_mm == out.Lp_mm and o.Ls_mm == out.Ls_mm
        assert o.brace.x_B == out.brace.x_B and o.brace.U_J == out.brace.U_J  # no holder at brace
        for p in probes.values():
            assert _half_length(p, cad) == pytest.approx(out.Lp_mm, abs=2e-3)  # 186.496, cam polyline 0.025 mm
    # a wider holder leaves less string for the cams: force, energy and strain rise with the kink y at every x
    for k in NAMES:
        vals = [(held[Y_NUT][1][k]), pr[k], held[Y_HOOK_IN][1][k], held[Y_HOOK_OUT][1][k]]
        for a, b in zip(vals, vals[1:]):
            assert b.hook_N > a.hook_N and b.U_J > a.U_J and b.strain_pct > a.strain_pct


def test_work_equals_energy_to_rear_stop(frozen, held):
    _, out, pr = frozen
    for k in ("latched", "full"):
        assert abs(work_to(out, pr[k])["diff_J"]) < 0.01  # STR-01 tolerance
    # each holder drawn from brace: work on the holder = limb energy gain, up to the rear stop
    for y in (Y_NUT, Y_HOOK_IN, Y_HOOK_OUT):
        out_h, pr_h = held[y]
        for k in ("latched", "rear", "rear_hx"):
            assert abs(work_to(out_h, pr_h[k])["diff_J"]) < 0.01
    # pointwise over the engine's hook-held over-travel: dU/dx equals the hook force
    pts = out.overtravel_points
    d = np.array([p.draw_mm for p in pts])
    u = np.array([p.U_J for p in pts])
    f = np.array([p.hook_N for p in pts])
    dudx = np.diff(u) / np.diff(d) * 1000.0
    assert np.abs(dudx - 0.5 * (f[1:] + f[:-1])).max() < 0.05


def test_membrane_strain(frozen, cad):
    d, out, pr = frozen
    for p in out.points + out.overtravel_points:
        assert p.strain_total_pct >= p.strain_pct
    # audit STR-01.1 O1, independent check: 614.9 N at the clamp, 1.0096 % with the membrane term
    full = out.points[-1]
    assert full.axial_clamp_N == pytest.approx(614.9, abs=0.1)
    assert full.strain_total_pct == pytest.approx(1.0096, abs=1e-4)
    # E-free (membrane force scales with E*I, the strain does not)
    _, pr30 = DRAW_SIM.solve_at_string_x(with_overrides(d, E_GPa=30.0), cad, [REAR_X])
    assert pr30[0].strain_total_pct == pytest.approx(pr["rear"].strain_total_pct, rel=1e-9)
    assert pr30[0].hook_N == pytest.approx(pr["rear"].hook_N * 30.0 / 35.0, rel=1e-6)


def test_probe_outside_range_is_none(frozen, cad):
    d, _, _ = frozen
    _, pr = DRAW_SIM.solve_at_string_x(d, cad, [-30.0, -190.0])
    assert pr == [None, None]


def test_no_overtravel_when_the_rear_stop_is_not_behind_full_draw(frozen, cad):
    """Audit STR-09.1 O6: an empty list must not say 'solved to'."""
    d, out, _ = frozen
    d2 = d.model_copy(deep=True)
    d2.carriage.rear_stop_x_B = -170.0
    out2, _ = DRAW_SIM.run(d2, cad, {})
    assert out2.overtravel_points == []
    assert out2.overtravel_note.startswith("no over-travel")
    assert out2.peak_hook_N == out.peak_hook_N


def test_cache_slice_and_holders(frozen, cad):
    """Audit STR-09.1 O5: what draw_force reads is what it declares; the holders come from the files."""
    d, _, _ = frozen
    sl = DRAW_SIM.design_cache_slice(d.model_dump())
    assert sl["plates_sliders"]["plate_y_band"] == d.plates_sliders.plate_y_band
    assert sl["carriage"]["rear_stop_x_B"] == d.carriage.rear_stop_x_B
    assert {"carriage", "plates_sliders"} <= set(DRAW_SIM.design_sections)
    h = holders(d, cad)
    assert h["cad_load_kink"]["kink_y"] == Y_CAD_LOAD
    assert h["nut_asbuilt"]["kink_y"] == pytest.approx(Y_NUT, abs=1e-4)  # as-built snapshot, NutV2 face 3.4 + 1.5
    assert (h["hook_inner"]["kink_y"], h["hook_outer"]["kink_y"]) == (Y_HOOK_IN, Y_HOOK_OUT)
