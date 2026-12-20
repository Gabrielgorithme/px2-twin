"""LIMB-TWIN: the f_R300e crown in the package equals LIMB-CROWN2's profile; the tabulated root kinematics equal the exact
root to well under the shooting tolerance; the default design stays on the rigid clamp."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from px2_twin.core.schema import LimbsStringsSpec
from px2_twin.sims.draw_force.crown import EDGE_S, CrownR300e
from px2_twin.sims.draw_force.root import RootModel
from px2_twin.sims.draw_force.root_table import DIAG_S, M_AX, P_AX, V_AX, RootTable
from px2_twin.sims.draw_force.sim import _compute_I, twin_root_option

REPO = Path(__file__).resolve().parents[3]


def test_crown_equals_limb_crown2_profile():
    sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_root"))
    sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_crown"))
    import crowns  # noqa: E402

    ref = crowns.OPTIONS["f_R300e"]()
    assert np.allclose(ref.crown_edge_s, EDGE_S, atol=1e-12)
    s = np.linspace(EDGE_S[0], EDGE_S[1], 801)
    n0, d0 = ref.crown_n(s)
    n1, d1 = CrownR300e().crown_n(s)
    assert np.abs(n0 - n1).max() < 1e-12 and np.abs(d0 - d1).max() < 1e-12
    assert np.isneginf(CrownR300e().crown_n(np.array([EDGE_S[1] + 0.01]))[0]).all()


def test_table_matches_exact_root():
    # loads near p2_sized's full draw at E37 (both limbs): m, v, p
    ei = 2 * 37000.0 * _compute_I(30.0, 5.0, "stadium")
    opt = twin_root_option()
    tab = RootTable(opt, ei, 5.0)
    rm = RootModel(opt, ei, 5.0)
    for m, v, p in ((-98500.0, -190.0, 1450.0), (-97300.0, -185.0, 1430.0), (-96100.0, -170.0, 1400.0)):
        r = tab.eval(m, v, p)
        rs = rm.solve(m, v, p)
        assert r is not None
        assert abs(r[0] - rs["shorten"]) < 1e-5  # mm
        assert abs(r[1] - rs["w"][-1]) < 1e-5  # mm
        assert abs(r[2] - rs["th"][-1]) < 1e-7  # rad: 0.02 um at the 190 mm free span
    assert tab.eval(-140000.0, 0.0, 100.0) is None  # outside the grid: the caller solves exactly


def test_table_diagnostics_match_exact_root():
    # LIMB-TWIN session 6: the builds' per-state root energy, root moment (strain) and root points from the table
    ei = 2 * 35000.0 * _compute_I(30.0, 5.0, "stadium")
    opt = twin_root_option()
    tab = RootTable(opt, ei, 5.0)
    rm = RootModel(opt, ei, 5.0)
    for m, v, p in ((-98500.0, -190.0, 1450.0), (-61300.0, -125.0, 1030.0), (-30100.0, -60.0, 520.0)):
        d = tab.eval_diag(m, v, p)
        rs = rm.solve(m, v, p)
        assert d is not None
        assert abs(d[0] - rs["energy"]) < 1e-4 * abs(rs["energy"])
        assert abs(d[1] - np.abs(rs["m_stat"]).max()) < 1e-3 * np.abs(rs["m_stat"]).max()
        assert np.abs(np.array(d[2]) - np.interp(DIAG_S, rm.s, rs["w"])).max() < 1e-4  # mm


def test_failing_grid_point_is_filled_beside():
    # the one p2_sized grid point where the root's contact iteration cycles (m -56 000, v -120, p 1 000): filled with
    # the mean of m -+10, so the stencils around it no longer fall back to the exact root (LIMB-TWIN decision 30;
    # restored with Gabriel's 12-20 ~14:30 "Yes, fill it")
    ei = 2 * 35000.0 * _compute_I(30.0, 5.0, "stadium")
    opt = twin_root_option()
    tab = RootTable(opt, ei, 5.0)
    i, j, k = (int(np.argmin(np.abs(ax - x))) for ax, x in ((M_AX, -56000.0), (V_AX, -120.0), (P_AX, 1000.0)))
    r = tab._at(i, j, k)
    assert r is not None
    rm = RootModel(opt, ei, 5.0)
    lo, hi = rm.solve(-56010.0, -120.0, 1000.0), rm.solve(-55990.0, -120.0, 1000.0)
    assert abs(r[0] - 0.5 * (lo["shorten"] + hi["shorten"])) < 1e-12
    assert tab.eval(-56500.0, -121.0, 1010.0) is not None


def test_default_root_model_is_rigid():
    assert LimbsStringsSpec().root_model == "rigid"
