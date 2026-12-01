"""STR-12: carriage_statics from full draw to the rear stop, on the hooks."""

from __future__ import annotations

import math

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.carriage_statics.sim import _carriage_point, _solve_point, overtravel_string_xs
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM

# carriage_statics output over the old range at commit 815393d (before STR-12), frozen_2026_11_29, WINDER.
REF_FROZEN = dict(
    worst_flank_MPa=17.076316506388153,
    worst_flank_at_draw_mm=145.59571488548437,
    worst_bend_MPa=94.8752354371514,
    worst_hand_N=100.93001196285464,
    worst_N_abs_N=558.861267481794,
    worst_C_N=748.1870179396735,
    full_draw_lever_deg=140.51249259824803,
    flank_area_per_pin_mm2=36.0,
)


@pytest.fixture(scope="module")
def frozen():
    cad = load_snapshot()
    d = load_preset("frozen_2026_11_29")
    df, dch = DRAW_SIM.run(d, cad, {})
    out, checks = CAR_SIM.run(d, cad, {"draw_force": df})
    return d, cad, df, dch, out, {c.id: c for c in checks}


def test_old_range_unchanged(frozen):
    _, _, _, _, out, _ = frozen
    for k, v in REF_FROZEN.items():
        assert math.isclose(getattr(out, k), v, rel_tol=1e-12, abs_tol=1e-12), k
    assert len(out.points) == 300
    assert math.isclose(out.points[150].hand_N, 40.37968595395077, rel_tol=1e-12)
    assert math.isclose(out.points[-1].N2_N, -239.7980392962829, rel_tol=1e-12)
    assert out.points[-1].xR_B == pytest.approx(-180.843, abs=1e-9)  # old range ends at the full-draw rear pin


def test_overtravel_reaches_rear_stop_on_the_hooks(frozen):
    d, _, df, _, out, _ = frozen
    ov = out.overtravel_points
    assert ov, out.overtravel_note
    assert ov[0].string_x_B == pytest.approx(out.points[-1].string_x_B, abs=1e-12)
    assert ov[-1].xR_B == pytest.approx(d.carriage.rear_stop_x_B, abs=1e-12)
    assert out.rear_stop == ov[-1]
    assert out.rear_stop_string_x_B == pytest.approx(d.carriage.rear_stop_x_B + d.carriage.hx, abs=1e-12)
    # hook-held force, not the 517 N `points` curve: first entry = draw_force's first over-travel entry
    dov = sorted(df.overtravel_points, key=lambda p: -p.string_x_B)
    assert ov[0].F_N == pytest.approx(dov[0].hook_N, rel=1e-12)
    assert ov[0].F_N > out.points[-1].F_N + 40.0
    assert out.overtravel_kink_y_B == pytest.approx(10.0)
    # rear stop force = draw_force's solved end point (exact, not extrapolated)
    end = min(df.overtravel_points, key=lambda p: p.string_x_B)
    assert end.string_x_B == pytest.approx(out.rear_stop_string_x_B, abs=1e-9)
    assert out.rear_stop.F_N == pytest.approx(end.hook_N, rel=1e-12)
    # draw increases, string force increases over the over-travel
    assert all(b.draw_mm > a.draw_mm for a, b in zip(ov, ov[1:]))
    assert all(b.F_N >= a.F_N for a, b in zip(ov, ov[1:]))
    # spacing as the old range
    h = (out.points[-1].draw_mm - out.points[0].draw_mm) / (len(out.points) - 1)
    assert ov[1].draw_mm - ov[0].draw_mm == pytest.approx(h, rel=1e-9)


def test_rear_stop_rows_same_limits_as_existing(frozen):
    d, _, _, _, out, by = frozen
    for base in ("carriage_flank_pressure", "carriage_pin_bending", "carriage_hand_force", "carriage_no_jam"):
        new = by[base + "_rear_stop"]
        assert new.limit == by[base].limit
        assert new.unit == by[base].unit
        assert new.validation_level == "simulated"
    assert by["carriage_hand_force_rear_stop"].value == round(out.worst_hand_overtravel_N, 1)
    assert by["carriage_pin_bending_rear_stop"].value == round(out.worst_bend_overtravel_MPa, 1)
    # frozen build: nothing that passes at full draw fails at the rear stop (STR-12)
    for base in ("carriage_flank_pressure", "carriage_pin_bending", "carriage_hand_force", "carriage_no_jam"):
        assert by[base + "_rear_stop"].status == "PASS"


def test_hand_peak_is_mid_draw_not_rear_stop(frozen):
    _, _, _, _, out, _ = frozen
    # the lever nears toggle at the rear stop: hand force falls while the string force rises
    assert out.rear_stop.hand_N < out.worst_hand_N
    assert out.hand_peak_list == "points"
    assert out.hand_peak_whole_travel_N == pytest.approx(out.worst_hand_N, rel=1e-12)
    assert -165.0 < out.hand_peak_xR_B < -155.0
    assert out.rear_stop_lever_deg > out.full_draw_lever_deg


def test_lever_row_shows_the_bound_that_sets_its_status(frozen):
    d, _, _, _, out, by = frozen
    r = by["lever_full_draw_angle"]
    assert r.value == round(out.full_draw_lever_deg, 1)  # value unchanged
    assert r.limit == d.lever.usable_angle_deg
    assert r.margin == round(d.lever.usable_angle_deg - out.full_draw_lever_deg, 1)
    assert r.status == ("PASS" if out.full_draw_lever_deg <= d.lever.usable_angle_deg else "WARN")
    assert str(d.lever.max_cad_angle_deg) in r.note


def test_draw_strain_rear_stop_row(frozen):
    _, _, df, dch, out, by = frozen
    old = {c.id: c for c in dch}["draw_strain"]
    assert old.value == round(df.peak_strain_pct, 3)  # draw_force's row as merged
    assert "draw_strain_rear_stop" not in {c.id for c in dch}  # draw_force untouched
    new = by["draw_strain_rear_stop"]
    end = out.rear_stop_string_x_B
    mx = max(p.strain_pct for p in df.overtravel_points if p.string_x_B >= end - 1e-9)
    assert new.value == round(mx, 3)
    assert new.limit == old.limit
    assert new.value > old.value
    assert out.overtravel_strain_total_pct > out.overtravel_strain_pct
    assert "10.0" in new.note


def test_forces_linear_in_string_force():
    d = load_preset("frozen_2026_11_29")
    a = _carriage_point(d, -185.0, 300.0, -38.0)
    b = _carriage_point(d, -185.0, 600.0, -38.0)
    for k in ("C_N", "N1_N", "N2_N", "hand_N", "p1_MPa", "sb2_MPa"):
        assert getattr(b, k) == pytest.approx(2.0 * getattr(a, k), rel=1e-9), k
    assert a.lever_angle_deg == b.lever_angle_deg


def test_frictionless_limit_balances_along_x():
    d = apply_overrides(load_preset("frozen_2026_11_29"), {"plates_sliders.mu": 0.0})
    r = _solve_point(d, -183.52, 600.0)
    # mu 0: the slot reactions are along z only, so the midarm alone balances the string along x
    assert r["C"] * abs(r["u"][0]) == pytest.approx(600.0, rel=1e-9)


def test_overtravel_string_xs():
    xs = overtravel_string_xs(-183.643, -186.32, 0.5)
    assert xs[0] == -183.643 and xs[-1] == -186.32
    assert len(xs) == 7
    assert overtravel_string_xs(-183.643, -183.643, 0.5) == [-183.643]


def test_no_overtravel_means_no_rear_stop_rows(frozen):
    d, cad, df, _, _, _ = frozen
    d2 = apply_overrides(d, {"carriage.rear_stop_x_B": -180.0})
    out, checks = CAR_SIM.run(d2, cad, {"draw_force": df})
    assert out.overtravel_points == [] and out.rear_stop is None
    assert "no over-travel" in out.overtravel_note
    assert not [c for c in checks if c.id.endswith("_rear_stop")]
