"""DRY-PAST tests: the solved past-brace poses start on the family's brace, obey virtual work, and leave every
column of BAL-03's model for beta >= 0 as it was."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import _build_cam_polylines
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import Fields, family_beta, simulate
from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace

X_L = -183.135
E = 19.567


@pytest.fixture(scope="module")
def ctx():
    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    s = solve_family(d, cad, 1.25, 3.5236)
    polys = _build_cam_polylines(cad.cam, step=d.solver.cam_polyline_step_mm)
    poses = solve_past_brace(s, d, cad, polys, [0.5 * i for i in range(33)])
    return {"s": s, "d": d, "cad": cad, "poses": poses}


def test_first_pose_is_the_family_brace(ctx):
    b = ctx["s"].family.pts[0]
    p = ctx["poses"][0]
    assert abs(p.beta_mm) < 1e-6
    assert math.hypot(p.axle_xy[0] - b["axle_xy"][0], p.axle_xy[1] - b["axle_xy"][1]) < 1e-6
    assert abs(p.phi_deg - b["phi_deg"]) < 1e-6
    assert math.isclose(p.Tp_N, b["Tp_N"], rel_tol=1e-6)


def test_poses_obey_virtual_work(ctx):
    """dU = 2 Tp dbeta between neighbouring braces (both cams): beta is the coordinate the model's potential uses."""
    ps = ctx["poses"]
    assert len(ps) == 33
    for a, b in zip(ps, ps[1:]):
        assert b.beta_mm < a.beta_mm
        du = (a.U_J - b.U_J) * 1e3
        work = (a.Tp_N + b.Tp_N) * (a.beta_mm - b.beta_mm)  # 2 halves x mean Tp x dbeta
        assert math.isclose(du, work, rel_tol=0.01), (a.dL_mm, du, work)


def test_family_columns_unchanged(ctx):
    s = ctx["s"]
    fam = s.family
    tab = past_wrap_table(fam, family_beta(fam), s.cam_polyline, ctx["poses"], s_min=-30.0)
    f0 = Fields(fam, 300e3, s.cam_polyline, wrap_table=tab)
    f1 = fields_past_brace(s, 300e3, tab, ctx["poses"], ctx["cad"].limb.free_length_mm)
    xu = np.asarray(f0.tab.xu)
    keep = xu >= 0.0
    for name in ("tp", "k", "mu", "axx", "axy", "phi", "tip", "vphi", "aphi", "dp", "ds", "dUc"):
        a = np.asarray(f0.tab.cols[f0.ix[name]])[keep]
        b = np.asarray(f1.tab.cols[f1.ix[name]])[keep]
        np.testing.assert_array_equal(a, b, err_msg=name)
    # stretch at the brace nock past brace is -beta (the coordinate's definition)
    for p in ctx["poses"][1:]:
        assert abs(float(f1.spl.ev(p.beta_mm, 0.0)) + p.beta_mm) < 0.02, p.beta_mm


def test_dry_fire_past_brace_closes_energy(ctx):
    s = ctx["s"]
    fam = s.family
    tab = past_wrap_table(fam, family_beta(fam), s.cam_polyline, ctx["poses"], s_min=-30.0)
    f = fields_past_brace(s, 300e3, tab, ctx["poses"], ctx["cad"].limb.free_length_mm)
    r = simulate(f, 0.0, E, X_L, dry_fire_past_brace=True)
    assert r.energy_residual_max_J <= 1e-3 * E
    assert min(r.history["beta_mm"]) > float(tab["beta"][0])  # the bow stops inside the solved poses


def test_poses_on_the_builds_limb_root():
    """DRYFIRE-EA-LOAD: p2_sized's limb is draw_force's crown + TPU root with the CAD tip grip (LIMB-TWIN). The
    past-brace poses must be on that same limb: they start on the family's brace with the family's limb points (they
    had 31 points of a rigid-clamp limb against the family's 36), and obey virtual work with the root's energy."""
    from px2_twin.sims.draw_force.sim import limb_frame_cad
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import (_v, build_design, cam_mass_overrides, cam_polylines, load_definition,
                                     nock_kink)

    defn = load_definition("p2_sized")
    design = build_design(defn)
    assert design.limbs_strings.root_model == "crown_tpu"
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    polys = cam_polylines(defn, design)
    nky, nkr = nock_kink(defn)
    s = family_setup(design, cad, nky, float(_v(defn, "length_kink_y")), cam_mass_overrides(defn, design, cad), polys, nkr)
    poses = solve_past_brace(s, design, cad, polys, [float(i) for i in range(11)])
    b, p = s.family.pts[0], poses[0]
    assert len(poses) == 11
    assert abs(p.beta_mm) < 1e-6
    assert math.hypot(p.axle_xy[0] - b["axle_xy"][0], p.axle_xy[1] - b["axle_xy"][1]) < 1e-6
    assert math.isclose(p.Tp_N, b["Tp_N"], rel_tol=1e-6)
    np.testing.assert_allclose(np.array(p.limb_xy), np.array(b["limb_xy"]), atol=0.0051)  # the family rounds to 0.01
    assert math.isclose(p.U_J, s.family.U_brace, rel_tol=1e-4)
    for a, c in zip(poses, poses[1:]):
        work = (a.Tp_N + c.Tp_N) * (a.beta_mm - c.beta_mm)
        assert math.isclose((a.U_J - c.U_J) * 1e3, work, rel_tol=0.03), (a.dL_mm, work)
    free = limb_frame_cad(design, cad).limb.free_length_mm
    tab = past_wrap_table(s.family, family_beta(s.family), s.cam_polyline, poses, s_min=-30.0)
    f = fields_past_brace(s, 222.5e3, tab, poses, free)
    mu = np.asarray(f.tab.cols[f.ix["mu"]])
    assert mu.min() > 0.0 and mu.max() < 3.0 * float(mu[np.asarray(f.tab.xu) >= 0.0][0])
