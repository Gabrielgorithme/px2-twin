"""STRETCH-ON: a design whose strings stretch (limbs_strings.string_ea_draw_N) is drawn, handed over and shot on one curve."""

from __future__ import annotations

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DF
from px2_twin.sims.draw_force.stretch import StringStretch, stored_J
from px2_twin.sims.shot_dynamics.model import simulate
from px2_twin.sims.shot_dynamics.sim import family_setup

X_L, KY, GRAIN = -183.0, 1.5, 0.06479891


@pytest.fixture(scope="module")
def bow():
    d, cad = load_preset("frozen_2026_11_29"), load_snapshot()
    assert d.limbs_strings.string_ea_draw_N is None  # the frozen preset keeps its strings of fixed length
    d.limbs_strings.string_ea_draw_N = 170e3
    s = family_setup(d, cad, KY)
    f = s.fields(222.5e3)
    df, (latch,) = DF.solve_at_string_x(d, cad, [X_L], kink_y=KY)
    return dict(d=d, cad=cad, setup=s, f=f, df=df, latch=latch)


def test_the_design_value_is_the_stretch_option(bow):
    plain = bow["d"].model_copy(deep=True)
    plain.limbs_strings.string_ea_draw_N = None
    asked, (p,) = DF.solve_at_string_x(plain, bow["cad"], [X_L], kink_y=KY, stretch=StringStretch(170e3))
    assert p.model_dump() == bow["latch"].model_dump() and asked.stored_energy_J == bow["df"].stored_energy_J


def test_the_shot_stands_on_the_draw_curve(bow):
    f, fam = bow["f"], bow["setup"].family
    assert f.delta_on_family_max_mm < 2e-3 and f.Uc_residual_J < 5e-3  # no stretch away from the curve, its energy is the curve's
    e = stored_J(bow["df"], bow["latch"]) - stored_J(bow["df"], bow["df"].brace)
    limbs = bow["latch"].U_J - bow["df"].brace.U_J
    assert e - limbs > 0.1 and f.energy_above_brace_at_x(X_L) == pytest.approx(e, abs=2e-3)  # limbs and strings
    # the hook's work from brace to the latch is that energy: the balance closes with the strings in it
    s, H = fam.s, fam.H
    x = np.r_[s[s < fam.x_brace - X_L], fam.x_brace - X_L]
    assert np.trapezoid(np.interp(x, s, H), x) / 1000.0 == pytest.approx(e, abs=0.01)


def test_the_shot_starts_at_the_latched_tension_and_keeps_its_energy(bow):
    e = bow["f"].energy_above_brace_at_x(X_L)
    r = simulate(bow["f"], 190 * GRAIN, e, X_L)
    assert r.T_release_N == pytest.approx(bow["latch"].Tp_N, rel=0.005)
    assert r.energy_residual_max_J < 1e-3 * e and 0.6 < r.efficiency < 0.95


def test_the_detour_over_the_nut_keeps_the_strings_reference(bow):
    from px2_twin.core.string_handover import HandoverModel

    m = HandoverModel(bow["d"], bow["cad"])
    st, b = m._detour_stretch((2.8125, 1.836)), bow["df"].string_stretch
    assert st.lengths_at == pytest.approx((b.Tp0_N, b.Ts0_N), abs=1e-6)
    p0, p1 = (m._df((2.8125, 1.836), X_L, dl) for dl in (0.0, 1e-3))
    assert 0.0 < p1.Tp_N - p0.Tp_N < 0.1  # no step in the tension as the detour starts
