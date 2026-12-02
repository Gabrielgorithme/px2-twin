"""TRIG-22 tests: path maxima of slider_beam and the rear pin in both planes."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam import rear_pin as RP
from px2_twin.sims.slider_beam.path import ExistingBeamPath
from px2_twin.sims.slider_beam.sim import SIM as BEAM_SIM

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="module")
def asbuilt():
    cad = load_snapshot()
    d = load_preset("asbuilt_2026_12_01")
    df, _ = DRAW_SIM.run(d, cad, {})
    cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
    out, chk = BEAM_SIM.run(d, cad, {"carriage_statics": cs})
    return cad, d, cs, out, {c.id: c for c in chk}


def test_old_rows_and_fields_are_first_and_unchanged(asbuilt):
    """The three original rows come first with their values (STR-12.2 / CORE-09 figures); the TRIG-22 rows follow
    them in the scorecard (run2/DESIGN_LOCK.md section 5)."""
    cad, d, cs, out, rows = asbuilt
    _, chk = BEAM_SIM.run(d, cad, {"carriage_statics": cs})
    assert [c.id for c in chk[:3]] == ["beam_flank_peak", "beam_dowel_bending", "beam_midarm_clash"]
    assert out.proposed_rows == []
    ids = list(rows)
    assert rows["beam_flank_peak"].value == 28.91 and rows["beam_flank_peak"].status == "PASS"
    assert rows["beam_dowel_bending"].value == 187.5
    assert set(ids[3:]) == {"beam_flank_peak_path", "beam_dowel_bending_path", "beam_flank_peak_hooks",
                            "beam_dowel_bending_hooks", "rear_pin_bending_stiff", "rear_pin_bending_loose"}


def test_fast_path_equals_the_unedited_solver_point_by_point(asbuilt):
    cad, d, cs, _, _ = asbuilt
    ev = ExistingBeamPath(d, cad)
    pts = [cs.points[k] for k in (5, 100, 200, -1)] + [cs.hook_points[150], cs.overtravel_points[-1]]
    for p in pts:
        ref, _ = BEAM_SIM.run(d, cad, {"carriage_statics": cs.model_copy(update={"points": [p]})})
        r = ev.point(p.C_N, p.u_coupler, p.N1_N, p.N2_N)
        assert math.isclose(r["worst_flank_peak_MPa"], ref.worst_flank_peak_MPa, rel_tol=1e-9)
        assert math.isclose(r["D1_bend_MPa"], ref.D1.sigma_bend_MPa, rel_tol=1e-9)
        assert math.isclose(r["D2_bend_MPa"], ref.D2.sigma_bend_MPa, rel_tol=1e-9)


def test_path_rows_reproduce_str12_metrics(asbuilt):
    """Requests TRIG-1796142341 / TRIG-1796143254: STR's point-by-point figures (docs/strings, on main)."""
    _, _, _, _, rows = asbuilt
    ref = json.loads((ROOT / "docs/strings/carriage_rear_stop_metrics.json").read_text())
    s = ref["slider_beam_presets"]["asbuilt_2026_12_01"]["E35.0|mu0.2"]
    assert rows["beam_flank_peak_path"].value == round(s["path_max_points"]["worst_flank_peak_MPa"]["value"], 2)
    assert rows["beam_dowel_bending_path"].value == round(s["path_max_points"]["worst_bend_MPa"]["value"], 1)
    assert rows["beam_flank_peak_hooks"].value == round(s["path_max_hooks"]["worst_flank_peak_MPa"]["value"], 2)
    assert rows["beam_dowel_bending_hooks"].value == round(s["path_max_hooks"]["worst_bend_MPa"]["value"], 1)
    assert rows["beam_flank_peak_path"].status == "WARN" and rows["beam_flank_peak_hooks"].status == "WARN"
    assert "-173.052" in rows["beam_flank_peak_hooks"].note


def test_rear_pin_rows_values_and_bounds(asbuilt):
    """Pinned values (simulated, E 35 mu 0.2 assumed). Mutations caught: friction dropped, twin (mirrored) midarm
    bands, support moved, path limited to `points`, x plane dropped."""
    _, _, cs, out, rows = asbuilt
    st, lo = rows["rear_pin_bending_stiff"], rows["rear_pin_bending_loose"]
    assert st.value == pytest.approx(629.7, abs=0.15) and st.status == "FAIL"
    assert lo.value == pytest.approx(1329.9, abs=0.15) and lo.status == "FAIL"
    rp = out.rear_pin
    assert rp.path == "hooks_to_rear_stop" and rp.n_points == len(cs.hook_points) + len(cs.overtravel_points)
    b = {x.support: x for x in rp.bounds}
    assert b["stiff"].at.list == "overtravel_points" and b["stiff"].at.xR_B == pytest.approx(-183.52)
    assert b["stiff"].y_mm == pytest.approx(8.1) and b["loose"].y_mm == pytest.approx(0.375)
    assert b["stiff"].sigma_x_MPa > 0.9 * b["stiff"].sigma_MPa  # the x plane dominates
    assert rp.midarm_bands_y == [(-2.0, 0.5), (0.5, 3.0)]


def test_x_loads_balance_carriage_statics(asbuilt):
    """Midarm x pull + slot friction on the pin = -(string F + front-pin friction), i.e. what the plates react."""
    _, d, cs, _, _ = asbuilt
    m = RP.RearPinModel(d)
    mu = d.plates_sliders.mu
    for p in (cs.points[-1], cs.overtravel_points[-1]):
        r = m.point(p.C_N, p.u_coupler, p.N2_N, mu)
        s1 = math.copysign(1.0, p.N1_N)
        assert r["px_midarm_N"] + r["friction_N"] == pytest.approx(-(p.F_N + mu * s1 * p.N1_N), rel=1e-9)


def _closed_form(P: float, bands, L: float, clamped: bool) -> float:
    """Independent of the FE: max |M| for a two-support beam on [-L, L] with uniform load over bands (total P).
    Pinned: statics. Clamped: Green's function of the fixed-fixed beam integrated over the load (Simpson)."""
    span = sum(b - a for a, b in bands)
    ys = np.linspace(-L, L, 40001)
    M = np.zeros_like(ys)
    for a, b in bands:
        w = P / span
        xs = np.linspace(a, b, 2001)  # load points
        for xi, wt in zip(xs, np.full(len(xs), (b - a) / (len(xs) - 1))):
            ww = wt * (0.5 if xi in (a, b) else 1.0)
            aa, bb, ll = xi + L, L - xi, 2 * L
            if clamped:
                ma = -w * ww * aa * bb**2 / ll**2
                ra = w * ww * bb**2 * (3 * aa + bb) / ll**3
            else:
                ma = 0.0
                ra = w * ww * bb / ll
            s = ys + L
            M += ma + ra * s - np.where(s > aa, w * ww * (s - aa), 0.0)
    return float(np.max(np.abs(M)))


@pytest.mark.parametrize("support,L,clamped", [("loose", 10.0, False), ("stiff", 8.1, True),
                                               ("pin_inner", 8.1, False)])
def test_x_plane_against_closed_form(support, L, clamped):
    d = load_preset("asbuilt_2026_12_01")
    m = RP.RearPinModel(d)
    C, u = 889.3387, (0.8951624, 0.4457402)
    r = m.point(C, u, -263.88, 0.0, supports=(support,))
    ref = _closed_form(-C * u[0], RP.CAD_MIDARM_BANDS, L, clamped) * 1.5 / (math.pi * 81 / 64)
    assert r[support]["sigma_x_MPa"] == pytest.approx(ref, rel=2e-3)


def test_cad_stack_constants_match_the_snapshots():
    a = json.loads((ROOT / "data/cad_snapshots/2026-12-01_asbuilt.json").read_text())["y_extents"]
    lv_p = a["PlateMidarmV2-2"]["y_levels"]
    lv_m = a["PlateMidarmV2_M-1"]["y_levels"]
    assert RP.CAD_MIDARM_BANDS == ((-2.0, 0.5), (lv_p[0], lv_p[1]))
    assert -2.0 in lv_m and 0.5 in lv_m
    assert tuple(a["PlateSliderV3-4"]["y"]) == tuple(load_preset("asbuilt_2026_12_01").plates_sliders.plate_y_band)
    b = json.loads((ROOT / "data/cad_snapshots/2026-12-01_asbuilt_2.json").read_text())["carriage_pins"]
    assert b["3x33 Dowel (part)"]["shank_diameter_mm"] == load_preset("asbuilt_2026_12_01").plates_sliders.dowel_d_mm
    assert b["instances"]["3x33 Dowel-2"]["axis_x_z_B"][1] == 6.0


def test_rear_pin_converges_with_the_grid():
    d = load_preset("asbuilt_2026_12_01")
    C, u, N2 = 889.3387, (0.8951624, 0.4457402), -263.88
    vals = [RP.RearPinModel(d, dy=dy).point(C, u, N2, 0.2) for dy in (0.025, 0.0125, 0.00625)]
    for b in ("stiff", "loose"):
        s = [v[b]["sigma_MPa"] for v in vals]
        assert abs(s[2] - s[0]) / s[2] < 2e-3, s


def test_rows_absent_without_a_hook_path(asbuilt):
    """A check that cannot be computed does not exist: no hook path -> no _hooks or rear_pin rows."""
    cad, d, cs, _, _ = asbuilt
    _, chk = BEAM_SIM.run(d, cad, {"carriage_statics": cs.model_copy(update={"hook_points": [],
                                                                               "overtravel_points": []})})
    ids = {c.id for c in chk}
    assert "beam_flank_peak_path" in ids and not ids & {"beam_flank_peak_hooks", "rear_pin_bending_stiff"}


def test_frozen_lever_rows():
    cad = load_snapshot()
    d = apply_overrides(load_preset("frozen_2026_11_29"), {})
    df, _ = DRAW_SIM.run(d, cad, {})
    cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
    out, chk = BEAM_SIM.run(d, cad, {"carriage_statics": cs})
    assert all(c.status == "PASS" for c in chk[:3])  # the three original rows are unchanged on frozen
    rows = {c.id: c for c in chk}
    assert {c.id for c in chk if c.status == "FAIL"} == {"rear_pin_bending_stiff", "rear_pin_bending_loose"}
    assert rows["beam_flank_peak"].value == 27.44 and rows["beam_flank_peak_hooks"].value == 31.36
    assert rows["rear_pin_bending_stiff"].value == pytest.approx(644.2, abs=0.15)
    assert rows["rear_pin_bending_loose"].value == pytest.approx(1367.4, abs=0.15)


def test_path_max_equals_the_dense_maximum(asbuilt):
    """pathmax.path_max (bounded search) returns the same maximum and point as evaluating every point densely."""
    from px2_twin.sims.slider_beam.trig22 import PathArrays, path_lists

    cad, d, cs, _, _ = asbuilt
    mu = d.plates_sliders.mu
    lists = path_lists(cs)
    m = RP.RearPinModel(d, supports=RP.BOUNDS)
    ev = ExistingBeamPath(d, cad)
    for name in ("points", "hooks_to_rear_stop"):
        pts = lists[name]
        a = PathArrays(pts)
        fast = m.path(a.C, a.ux, a.uz, a.N2, mu)
        dense = [m.point(p.C_N, p.u_coupler, p.N2_N, mu) for _, p in pts]
        for b in RP.BOUNDS:
            i = int(np.argmax([r[b]["sigma_MPa"] for r in dense]))
            assert fast[b]["i"] == i and fast[b]["sigma_MPa"] == pytest.approx(dense[i][b]["sigma_MPa"], rel=1e-12)
            assert fast[b]["y"] == pytest.approx(dense[i][b]["y"], abs=1e-9)
            assert fast[b]["sigma_x_MPa"] == pytest.approx(dense[i][b]["sigma_x_MPa"], rel=1e-12)
        assert fast["sigma_z_MPa"] == pytest.approx(max(r["sigma_z_MPa"] for r in dense), rel=1e-12)
        fe = ev.path(a.C, a.uz, a.N1, a.N2)
        de = [ev.point(p.C_N, p.u_coupler, p.N1_N, p.N2_N) for _, p in pts]
        for q in ("worst_flank_peak_MPa", "worst_bend_MPa"):
            i = int(np.argmax([r[q] for r in de]))
            assert fe[q][1] == i and fe[q][0] == pytest.approx(de[i][q], rel=1e-12)


def test_friction_split_per_slider(asbuilt):
    """Slot friction on the rear pin: total mu*|N2| (carriage_statics), each slider's share by its net z load."""
    _, d, cs, _, _ = asbuilt
    m = RP.RearPinModel(d, supports=RP.BOUNDS)
    p = cs.overtravel_points[-1]
    r = m.point(p.C_N, p.u_coupler, p.N2_N, 0.2)
    f = r["friction_per_slider_N"]
    assert sum(f.values()) == pytest.approx(0.2 * abs(p.N2_N), rel=1e-12)
    assert len(f) == 4 and all(v >= 0 for v in f.values())
    zq = m.z_solve(-p.C_N * p.u_coupler[1], -p.N2_N + p.C_N * p.u_coupler[1])["q"]
    net = [abs(zq[mk].sum()) for mk in m.flank_masks]
    assert [v / sum(f.values()) for v in f.values()] == pytest.approx([n / sum(net) for n in net], rel=1e-9)


def test_study_json_matches_the_engine(asbuilt):
    """docs/carriage/rear_pin_metrics.json (rear_pin_study) agrees with the sim at the nominal as-built case, and its
    517 / 600 N columns are the exact linear scaling of the natural values."""
    _, d, cs, out, rows = asbuilt
    ref = json.loads((ROOT / "docs/carriage/rear_pin_metrics.json").read_text())
    g = ref["grid"]["asbuilt_2026_12_01"]["E35.0|mu0.2"]
    h = g["hooks_to_rear_stop"]["supports"]
    for b in RP.BOUNDS:
        assert h[b]["max_MPa"] == pytest.approx(rows[f"rear_pin_bending_{b}"].value, abs=0.05)
        assert h[b]["max_at_600N_MPa"] == pytest.approx(h[b]["max_MPa"] * 600.0 / g["F_full_draw_points_N"], rel=1e-12)
    assert g["F_full_draw_points_N"] == pytest.approx(cs.points[-1].F_N, rel=1e-12)
    e = ref["existing"]["asbuilt_2026_12_01"]["E35.0|mu0.2"]["paths"]["hooks_to_rear_stop"]
    assert round(e["flank_MPa"], 2) == rows["beam_flank_peak_hooks"].value
