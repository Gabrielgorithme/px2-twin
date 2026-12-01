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
