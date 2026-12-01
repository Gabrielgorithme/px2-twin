"""STR-11: draw_force on the CAD's present primary-string path (length_kink_y), default unchanged."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM, _build_cam_polylines, _primary_wrap
from px2_twin.sims.string_opt.cad_path import cad_today_path, twin_path

REPO = Path(__file__).resolve().parents[3]
METRICS = REPO / "docs" / "strings" / "cad_string_path_metrics.json"
X_LATCHED = -183.126  # latch_contact, frozen preset (STR-09)
X_REAR = -185.440


@pytest.fixture(scope="module")
def ctx():
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    return cad, design, float(cad_today_path()["kink_arc_c_B"][1])


def test_twin_closed_form_reproduces_both_cad_paths(ctx):
    """The twin's string model at the CAD Load pose gives the CAD's sums: 164.810 today, 166.495 on 2026-11-29."""
    cad, design, ky = ctx
    cp = cad_today_path()
    assert ky == pytest.approx(3.5236, abs=1e-9)
    today = twin_path(design, cad, ky)
    old = twin_path(design, cad, float(cad.hook_pin_y_B))
    assert today["half"] == pytest.approx(cp["half_today"], abs=0.002)
    assert old["half"] == pytest.approx(cp["half_2026_11_29"], abs=0.002)
    assert today["half"] - old["half"] == pytest.approx(cp["difference_per_half_mm"], abs=0.002)
    # segment by segment, the arc to 1e-4 and span / wrap to the CAD spline-tangent resolution (0.02)
    for k_twin, k_cad in (("straight", "straight"), ("pin_arc", "pin_arc"), ("span", "span"), ("cam_wrap", "cam_spline")):
        assert today[k_twin] == pytest.approx(cp["parts_today"][k_cad], abs=0.02), k_twin
    assert today["pin_arc"] == pytest.approx(cp["parts_today"]["pin_arc"], abs=1e-4)
    # secondary unchanged: twin 165.0199 against the CAD 165.0165 in the handoff convention
    assert today["secondary_L"] == pytest.approx(cp["secondary_handoff_convention"]["value"], abs=0.005)


def test_default_unchanged_and_explicit_default_identical(ctx):
    """length_kink_y None and length_kink_y = hook_pin_y_B give the same bits; Lp0 is the 2026-11-29 string."""
    cad, design, _ = ctx
    out_run, _ = SIM.run(design, cad, {})
    out_exp, _ = SIM.solve_at_string_x(design, cad, [], length_kink_y=float(cad.hook_pin_y_B))
    assert out_run.model_dump() == out_exp.model_dump()
    assert out_run.Lp0_mm == pytest.approx(166.496, abs=0.001)
    assert out_run.string_length_kink_y_B == cad.hook_pin_y_B


def test_cad_path_string_length_held_on_every_holder(ctx):
    """On the CAD path the half length is 164.810 + 20 and is rebuilt in closed form from each solved state."""
    cad, design, ky = ctx
    (p1, s1, t1), _ = _build_cam_polylines(cad.cam, step=design.solver.cam_polyline_step_mm)
    for kink in (ky, 10.0):
        out, pr = SIM.solve_at_string_x(design, cad, [X_LATCHED, X_REAR], kink_y=kink, length_kink_y=ky)
        assert out.Lp0_mm == pytest.approx(164.810, abs=0.002)
        assert out.Lp_mm == pytest.approx(out.Lp0_mm + design.limbs_strings.delta_Lp_mm, abs=1e-12)
        assert out.string_length_kink_y_B == ky and out.kink_y_B == kink
        for p in pr:
            assert p is not None
            r = _primary_wrap(p1, s1, t1, kink, cad.hook_pin_r_mm, np.array(p.axle_xy), p.phi_deg, p.pin_x_B)
            assert r["L"] == pytest.approx(out.Lp_mm, abs=0.002)
        # work on the holder = limb energy gain, STR-01 tolerance
        assert out.work_energy_diff_J < 0.01
        assert out.brace.Tp_N > 0 and out.brace.Ts_N > 0


def test_shorter_string_raises_force_on_every_holder(ctx):
    """1.686 mm shorter per half: more force at the same string x, on the nut and on the hooks."""
    cad, design, ky = ctx
    for kink, x in ((ky, X_LATCHED), (10.0, X_REAR)):
        _, old = SIM.solve_at_string_x(design, cad, [x], kink_y=kink)
        _, new = SIM.solve_at_string_x(design, cad, [x], kink_y=kink, length_kink_y=ky)
        assert new[0].hook_N > old[0].hook_N + 10.0
        assert new[0].strain_pct > old[0].strain_pct


def test_committed_metrics_reproduce(ctx):
    """The committed study JSON matches a fresh solve of the build's two states (E 35)."""
    cad, design, ky = ctx
    m = json.loads(METRICS.read_text(encoding="utf-8"))
    S = m["E_sweep"]["35"]["cad_today"]
    xs = m["positions_string_x_B"]
    _, pr = SIM.solve_at_string_x(design, cad, [xs["latched"]], kink_y=ky, length_kink_y=ky)
    assert pr[0].hook_N == pytest.approx(S["nut_asbuilt"]["positions"]["latched"]["hook_N"], abs=1e-6)
    _, pr = SIM.solve_at_string_x(design, cad, [xs["rear_stop"]], kink_y=10.0, length_kink_y=ky)
    assert pr[0].hook_N == pytest.approx(S["hook_outer"]["positions"]["rear_stop"]["hook_N"], abs=1e-6)
    # E scaling of forces is exact, strains E-free
    for e, v in m["E_scaling_cad_today_hook_outer_rear_stop"].items():
        assert abs(v["hook_ratio_err"]) < 1e-9 and abs(v["strain_diff"]) < 1e-9
    assert math.isfinite(m["separation_E35"]["full_draw"]["length_alone_N"])
