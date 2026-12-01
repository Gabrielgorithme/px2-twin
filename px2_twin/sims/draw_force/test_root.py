"""STR-10: two-support root and CAD tip grip options of draw_force."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.root import RootGeometry, RootModel, RootOption, TipGrip
from px2_twin.sims.draw_force.sim import SIM

ROOT = Path(__file__).resolve().parents[3]
EI_E35 = 2 * 35000.0 * ((20 * 5**3 / 12 + math.pi * 5**4 / 64) * (20 / 25))  # frozen build, 2 limbs


def test_default_is_unchanged():
    """No option = the rigid clamp, bit for bit (same object dump), and STR-01's frozen numbers."""
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    out, checks = SIM.run(design, cad, {})
    out2, checks2, probes, extras = SIM.run_with(design, cad)
    assert json.dumps(out.model_dump(), sort_keys=True) == json.dumps(out2.model_dump(), sort_keys=True)
    assert extras is None and probes == []
    base = json.loads((ROOT / "docs/strings/baseline_metrics.json").read_text(encoding="utf-8"))["E_sweep"]["35"]
    assert out.peak_hook_N == base["peak_hook_N"]
    assert out.stored_energy_J == base["stored_energy_J"]
    assert out.peak_strain_pct == base["peak_strain_pct"]


def test_geometry_matches_cad09():
    g = RootGeometry()
    n, dn = g.crown_n(np.array([15.3429, 10.7271, 19.9588, 9.0, 21.5]))
    assert abs(n[0] - (-2.15)) < 1e-9 and abs(dn[0]) < 1e-9
    # crown-to-blend tangency where CAD-09 puts the crown face ends
    lo, hi = g.crown_face_s()
    assert abs(lo - 10.7271) < 2e-3 and abs(hi - 19.9588) < 2e-3
    assert np.isinf(n[3]) and np.isinf(n[4])  # no retainer outside s 9.77 .. 20.91
    r, _ = g.rear_n(np.array([-50.0, -43.0, -56.3]))
    assert np.allclose(r, 2.5)
    rf, _ = g.rear_n(np.array([-37.093]))  # mesh point of the rear blend
    assert abs(rf[0] - 2.835) < 0.03


def test_root_statics_and_E_scaling():
    """Rigid supports: the reactions balance the end loads; positions do not depend on E (loads x E)."""
    m_j, v_j, p = -55000.0, 30.0, 640.0
    rm = RootModel(RootOption(), EI_E35, 5.0)
    r = rm.solve(m_j, v_j, p)
    rear, crown = r["rear"], r["crown"]
    assert rear["R"] > 0 and crown["R"] > 0
    # force balance along n: crown pushes +n, rear pushes -n, end force v_j
    assert abs(crown["R"] - rear["R"] + v_j) < 1e-3 * crown["R"]
    # the contacts are where the CAD has the parts
    assert -44.0 < rear["s"] < -38.0 and 15.3 < crown["s"] < 20.92
    # moment by statics at the junction equals the applied end moment
    assert abs(r["m_stat"][-1] - m_j) < 1e-6 * abs(m_j)
    rm40 = RootModel(RootOption(), EI_E35 * 40 / 35, 5.0)
    r40 = rm40.solve(m_j * 40 / 35, v_j * 40 / 35, p * 40 / 35)
    assert np.allclose(r40["w"], r["w"], atol=1e-7)


def test_root_matches_two_support_beam():
    """Limiting case with a known answer: no axial force, contacts fixed at their solved points, the slope
    at the crown contact of a beam on two point supports under an end moment and shear."""
    m_j, v_j = -40000.0, 0.0
    rm = RootModel(RootOption(geometric_stiffness=False, refine=2), EI_E35, 5.0)
    r = rm.solve(m_j, v_j, 0.0)
    a = r["crown"]["s"] - r["rear"]["s"]  # span between the two contact forces
    # simply supported span a with end moment |M| applied (through the overhang) at the crown end:
    # rotation at that end = M a / (3 EI)
    th_c = float(np.interp(r["crown"]["s"], rm.s, r["th"]))
    th_r = float(np.interp(r["rear"]["s"], rm.s, r["th"]))
    assert abs((th_c - th_r) - m_j * a / (3 * EI_E35) - m_j * a / (6 * EI_E35)) < 0.03 * abs(m_j * a / (2 * EI_E35))


def test_root_option_energy_and_numbers():
    """Whole mechanism with the root and tip options: work on the hook = limb energy gain within STR-01's
    0.01 J; brace not slack; peak at the nut and strain differ from the rigid clamp by a few per cent."""
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    out, checks, _, ex = SIM.run_with(design, cad, root=RootOption(), tip=TipGrip())
    assert abs(out.work_hook_J - out.stored_energy_J) < 0.01
    assert out.brace.Tp_N > 0 and out.brace.Ts_N > 0
    assert 480.0 < out.peak_hook_N < 580.0
    assert 0.9 < out.peak_strain_pct < 1.15
    full = ex["points"][-1]
    assert full["crown_R_N_per_limb"] > 0 and full["rear_R_N_per_limb"] > 0
    assert len(ex["points"]) == len(out.points) and len(ex["overtravel"]) == len(out.overtravel_points)
