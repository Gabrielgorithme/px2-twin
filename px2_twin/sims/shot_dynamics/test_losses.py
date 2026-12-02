"""BAL-11 tests: the losses option reproduces BAL-03 when off, closes energy when on, and its beam is right."""

from __future__ import annotations

import math

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.losses import LossOptions, limb_modes, simulate_losses
from px2_twin.sims.shot_dynamics.model import simulate
from px2_twin.sims.shot_dynamics.sim import GRAIN_G

X_L = -183.135
E = 19.567
ALL = dict(n_modes=4, string_segments=8, axle_mu=0.15, limb_loss=0.005)


@pytest.fixture(scope="module")
def ctx():
    d = load_preset("frozen_2026_11_29")
    s = solve_family(d, load_snapshot(), 1.25, 3.5236)
    return {"s": s, "f": s.fields(300e3)}


def test_off_reproduces_bal03(ctx):
    f, s = ctx["f"], ctx["s"]
    for gr in (154.0, 0.0):
        a = simulate(f, gr * GRAIN_G, E, X_L)
        b = simulate_losses(f, s, LossOptions(), gr * GRAIN_G, E, X_L)
        va = a.v_bolt_mps if gr > 0 else a.nock_speed_brace_mps
        assert math.isclose(b.v_bolt_mps, va, rel_tol=1e-9), (gr, b.v_bolt_mps, va)
        for k, ref in (("Tp", a.Tp_peak_N), ("Ts", a.Ts_peak_N), ("pin", a.axle_peak_N), ("clamp", a.clamp_peak_N)):
            assert math.isclose(b.peaks[k], ref, rel_tol=1e-3), (gr, k, b.peaks[k], ref)


def test_energy_closes_with_every_loss_on(ctx):
    f, s = ctx["f"], ctx["s"]
    for gr in (154.0, 0.0):
        r = simulate_losses(f, s, LossOptions(**ALL), gr * GRAIN_G, E, X_L)
        assert r.energy_residual_max_J <= 1e-3 * E, (gr, r.energy_residual_max_J)
        total = sum(r.exit_partition_J.values())
        assert math.isclose(total, E, abs_tol=1e-3 * E), (gr, total, r.exit_partition_J)


def test_each_loss_takes_speed(ctx):
    f, s = ctx["f"], ctx["s"]
    v0 = simulate_losses(f, s, LossOptions(), 154 * GRAIN_G, E, X_L).v_bolt_mps
    for kw in (dict(n_modes=2), dict(string_segments=4), dict(axle_mu=0.15), dict(limb_loss=0.005)):
        v = simulate_losses(f, s, LossOptions(**kw), 154 * GRAIN_G, E, X_L).v_bolt_mps
        assert v < v0, (kw, v, v0)


def test_beam_modes_match_clamped_clamped_theory(ctx):
    lm = limb_modes(ctx["s"], 3, 40)
    for i, bl in enumerate((4.730041, 7.853205, 10.995608)):
        f_th = bl**2 / (2 * math.pi * lm.L_m**2) * math.sqrt(lm.EI_Nm2 / lm.rhoA_kgm)
        assert math.isclose(lm.freq_hz[i], f_th, rel_tol=2e-3), (i, lm.freq_hz[i], f_th)


def test_no_push_segments_close_energy_with_the_clip_counted(ctx):
    """Audit BAL-11.1 F3: clipped segments never push; the clip's work closes the energy balance."""
    f, s = ctx["f"], ctx["s"]
    o = dict(ALL, string_segments=4)
    a = simulate_losses(f, s, LossOptions(**o), 154 * GRAIN_G, E, X_L)
    b = simulate_losses(f, s, LossOptions(**o, seg_no_push=True), 154 * GRAIN_G, E, X_L)
    assert a.seg_tension_min_N < 0.0  # the bilateral chain pushes at the release snap
    assert b.seg_clip_J != 0.0
    assert b.energy_residual_max_J <= 1e-3 * E, b.energy_residual_max_J
    assert b.v_bolt_mps != a.v_bolt_mps


def test_long_run_stops_where_the_wrap_table_ends(ctx):
    """Audit BAL-11.1 F1: past BAL-03's end the run stops (flagged) when the nock leaves the stretch table, and the
    residual is tracked after BAL-03's end; the reported speed is the one at BAL-03's end."""
    f, s = ctx["f"], ctx["s"]
    a = simulate_losses(f, s, LossOptions(**ALL), 250 * GRAIN_G, E, X_L)
    b = simulate_losses(f, s, LossOptions(**ALL, t_after_ms=150.0), 250 * GRAIN_G, E, X_L)
    assert b.flags["left_tables_t_ms"] is not None and b.flags["s_min_mm"] >= f.wrap["s"][0] - 5.0
    assert b.t_end_ms < a.t_end_ms + 150.0
    assert b.residual_after_stop_max_J <= 1e-3 * E
    assert math.isclose(b.v_bolt_mps, a.v_bolt_mps, rel_tol=1e-12)


def test_ringdown_on_the_extended_table(ctx):
    """Audit BAL-11.1 F1 and BAL-11.2 F1: on a stretch table computed everywhere forward of brace (no band), the
    250 gr shot rings down inside the tables, on computed geometry and within the tolerance; the departure is
    unchanged by the extension."""
    from px2_twin.sims.shot_dynamics.model import Fields, build_wrap_table, family_beta

    s = ctx["s"]
    w = build_wrap_table(s.family, family_beta(s.family), s.cam_polyline, s_min=-150.0, band=None, keep_mask=True)
    fx = Fields(s.family, 300e3, s.cam_polyline, wrap_table=w)
    o = dict(n_modes=2, string_segments=4)
    # reference: same string grid on BAL-03's default table, so that only the extension differs
    a = simulate_losses(ctx["f"], s, LossOptions(**o, seg_hermite=True), 250 * GRAIN_G, E, X_L)
    b = simulate_losses(fx, s, LossOptions(**o, ringdown=True, t_after_ms=150.0, seg_hermite=True), 250 * GRAIN_G, E, X_L)
    assert b.flags["table_mask"]
    assert b.flags["extrapolated_t_ms"] is None, b.flags
    assert b.strain["rung_down"], b.flags
    assert b.flags["left_tables_t_ms"] is None and b.flags["residual_exceeded_t_ms"] is None
    assert math.isclose(b.v_bolt_mps, a.v_bolt_mps, rel_tol=1e-6)
    assert b.strain["reversals_above_half"] >= 1


def test_ringdown_stops_on_extrapolated_geometry(ctx):
    """Audit BAL-11.2 F1: on the banded table (the wrap computed only near the static draw of each bow state) the
    250 gr ring-down reaches cells that were filled by extrapolation; the guard must flag it and stop the run."""
    from px2_twin.sims.shot_dynamics.model import Fields, build_wrap_table, family_beta

    s = ctx["s"]
    w = build_wrap_table(s.family, family_beta(s.family), s.cam_polyline, s_min=-400.0, keep_mask=True)
    assert w["skipped"] > 0
    fx = Fields(s.family, 300e3, s.cam_polyline, wrap_table=w)
    o = dict(n_modes=2, string_segments=4)
    b = simulate_losses(fx, s, LossOptions(**o, ringdown=True, t_after_ms=150.0, seg_hermite=True), 250 * GRAIN_G, E, X_L)
    assert b.flags["extrapolated_t_ms"] is not None, b.flags
    assert not b.strain["rung_down"]
    assert b.t_end_ms <= b.flags["extrapolated_t_ms"] + 0.02
