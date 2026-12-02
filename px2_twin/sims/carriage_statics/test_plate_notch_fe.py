"""STR-16 tests: the TET10 plate FE against closed form, its convergence, and the notch model's bookkeeping."""

from __future__ import annotations

import numpy as np
import pytest
from shapely.geometry import box

from px2_twin.sims.carriage_statics import fe_tet10 as fe

L_, B_, T_, P_, E_, NU_ = 20.0, 5.0, 1.9, 10.0, 70000.0, 0.33


def _strip(h: float, n_layers: int):
    P2, T2 = fe.mesh2d(box(0, 0, L_, B_), lambda x: np.full(len(x), h))
    m = fe.extrude(P2, T2, T_, n_layers)
    K = fe.assemble_K(m, E_, NU_)
    clamp = np.where(m.nodes[:, 0] < 1e-9)[0]
    fixed = np.concatenate([3 * clamp + k for k in range(3)])
    faces = fe.boundary_faces(m)
    end = faces[np.all(m.nodes[faces][:, :, 0] > L_ - 1e-9, axis=1)]
    f = fe.face_load(m, end, lambda x: np.ones(len(x)), np.array([0.0, 0.0, -P_]))
    u, _, _ = fe.solve_identity(K, f, fixed, m.nodes)  # SuperLU below 60k dof, AMG-CG above (SuperLU: 16 min)
    tip = -u[2::3][m.nodes[:, 0] > L_ - 1e-9].mean()
    avg, _ = fe.nodal_stress(m, u, E_, NU_)
    xm = m.nodes[np.argmin(np.abs(m.nodes[:, 0] - L_ / 2)), 0]
    top = (np.abs(m.nodes[:, 0] - xm) < 1e-9) & (m.nodes[:, 2] > T_ - 1e-9)
    s_mid = float(np.median(avg[top, 0]))
    I = B_ * T_**3 / 12
    return dict(tip=tip, tip_th=P_ * L_**3 / (3 * E_ * I), s=s_mid, s_th=6 * P_ * (L_ - xm) / (B_ * T_**2),
                f=f, K=K, u=u, fixed=fixed, m=m)


def test_strip_closed_form():
    """Plain strip cantilever, end load: bending stress at mid-span on the face = 6 P x / (b t^2) within 1 %;
    tip deflection within 3 % of P L^3 / (3 E I) (the FE adds shear and the clamp's Poisson restraint)."""
    r = _strip(1.0, 2)
    assert r["s"] == pytest.approx(r["s_th"], rel=0.01)
    assert r["tip"] == pytest.approx(r["tip_th"], rel=0.03)
    # equilibrium: reactions balance the load
    R = r["K"] @ r["u"] - r["f"]
    assert R[2::3].sum() == pytest.approx(P_, rel=1e-8)


def test_strip_convergence():
    """Halving the element size (in plane and through the thickness) brings the stress closer to closed form."""
    a = _strip(1.0, 2)
    b = _strip(0.5, 4)
    ea = abs(a["s"] / a["s_th"] - 1)
    eb = abs(b["s"] / b["s_th"] - 1)
    assert eb < ea
    assert eb < 0.002
    # tip deflection moves by less than 0.5 % between the two meshes
    assert b["tip"] == pytest.approx(a["tip"], rel=0.005)


def test_tet10_patch_uniform_tension():
    """Patch test: uniform tension on a bar gives uniform sigma_x = F/A at every node (quadratic elements)."""
    P2, T2 = fe.mesh2d(box(0, 0, 6, 3), lambda x: np.full(len(x), 0.9))
    m = fe.extrude(P2, T2, 1.5, 2)
    K = fe.assemble_K(m, E_, NU_)
    n = m.nodes
    x0 = np.where(n[:, 0] < 1e-9)[0]
    fixed = [3 * x0]
    o = np.argmin(np.linalg.norm(n - [0, 0, 0], axis=1))
    fixed += [np.array([3 * o + 1, 3 * o + 2])]
    o2 = np.argmin(np.linalg.norm(n - [0, 3, 0], axis=1))
    fixed += [np.array([3 * o2 + 2])]
    o3 = np.argmin(np.linalg.norm(n - [0, 0, 1.5], axis=1))
    fixed += [np.array([3 * o3 + 1])]
    faces = fe.boundary_faces(m)
    end = faces[np.all(n[faces][:, :, 0] > 6 - 1e-9, axis=1)]
    f = fe.face_load(m, end, lambda x: np.ones(len(x)), np.array([45.0, 0, 0]))
    u, _, _ = fe.solve_identity(K, f, np.concatenate(fixed), n, direct_max_dofs=10**9)
    avg, _ = fe.nodal_stress(m, u, E_, NU_)
    assert np.allclose(avg[:, 0], 45.0 / (3 * 1.5), rtol=1e-6)
    assert np.abs(avg[:, 1:]).max() < 1e-6


def test_geometry_is_the_cad_part():
    from px2_twin.sims.carriage_statics.plate_notch_geom import hole_near, plate_geometry

    g = plate_geometry()
    assert g["part_to_C"]["residual_mm"] < 1e-3
    assert g["area"] == pytest.approx(g["area_cad"], abs=0.05)
    assert hole_near(g, (0, 0))["r"] == pytest.approx(1.5, abs=1e-3)
    assert hole_near(g, (5.3225, 11.0))["r"] == pytest.approx(1.5, abs=1e-3)
    assert hole_near(g, (20.0, 11.0))["r"] == pytest.approx(1.5, abs=1e-3)
    assert hole_near(g, (5.636, 23.5916))["r"] == pytest.approx(1.25, abs=1e-3)  # M3 tap drill
    # the notch is open to the rear at the channel bottom height from x_C -1.156 (CAD-11)
    from shapely.geometry import LineString

    cut = g["poly"].intersection(LineString([(-10, 18.6693), (30, 18.6693)]))
    assert min(c[0] for c in cut.coords) == pytest.approx(-1.156, abs=2e-3)


def test_notch_model_bookkeeping():
    """Coarse mesh (level -1: h 0.8 in the zone, one layer; bookkeeping only): the applied load equals the STR-12 side and x loads; stress does not depend on the aluminium's E;
    stress is linear in the load (the compression-only set depends on the load direction only)."""
    from px2_twin.sims.carriage_statics import plate_notch_fe as pf

    L = pf._str12_loads()["E35_rear_stop"]
    a = pf.solve_case(-1, L["side_N"], L["x_N"], material="7075-T6")
    assert a["load_resultant_N"][0] == pytest.approx(L["x_N"], rel=1e-9)
    assert a["load_resultant_N"][1] == pytest.approx(-L["side_N"], rel=1e-9)
    b = pf.solve_case(-1, L["side_N"], L["x_N"], material="6061-T6")
    assert b["vm_notch_peak_MPa"] == pytest.approx(a["vm_notch_peak_MPa"], rel=1e-6)
    c = pf.solve_case(-1, 2 * L["side_N"], 2 * L["x_N"], material="7075-T6")
    assert c["vm_notch_peak_MPa"] == pytest.approx(2 * a["vm_notch_peak_MPa"], rel=1e-6)
    assert a["contact_faces_active"] < a["contact_faces_total"]  # the strut is not bonded: part of it lifts


# --- the rounded notch edge (plate_notch_round, gmsh) ---------------------------------------------------------


def test_round_geometry_removes_the_closed_form_volume():
    """The round cut along the notch removes (1 - pi/4) r^2 times the swept length (Pappus) plus the two run-out
    caps, within 2 % (the caps' closed form ignores the slot's curvature); the plate's volume is the CAD section's
    area times 1.9 within 0.05 %. The straight-edged TET10 mesh is 0.35-0.37 % above the exact body at level -1 and
    at level 0 alike: that is the far field (h capped at 1.0 mm at every level, so the pin and screw holes are chorded),
    not the round, so the mesh error must be under 0.5 % and the same for both radii within 0.1 %."""
    pytest.importorskip("gmsh")
    from px2_twin.sims.carriage_statics import plate_notch_round as pr

    err = {}
    for r in (0.5, 1.5):
        g, m, st = pr.build_round_mesh(r, -1)
        assert m.info["removed_mm3"] == pytest.approx(pr.removed_volume_closed_form(r, st), rel=0.02)
        assert m.info["volume_sharp_mm3"] == pytest.approx(g["area_cad"] * 1.9, rel=5e-4)
        err[r] = fe.element_volume(m) / m.info["volume_mm3"] - 1.0
        assert abs(err[r]) < 5e-3
    assert abs(err[0.5] - err[1.5]) < 1e-3  # the round itself adds no measurable chord error


def test_round_wrap_load_bookkeeping():
    """The wrap pressure's x and side parts add up to the STR-12 components; the wrap angle is 2 atan(side / x)."""
    pytest.importorskip("gmsh")
    import math

    from px2_twin.sims.carriage_statics import plate_notch_fe as pf
    from px2_twin.sims.carriage_statics import plate_notch_round as pr

    L = pf._str12_loads()["E40_rear_stop"]
    g, m, st = pr.build_round_mesh(1.0, -1)
    fn, phi_w = pr.round_load_sets(1.0, "channel_bottom", L["side_N"], L["x_N"], g, st)
    assert phi_w == pytest.approx(2 * math.degrees(math.atan2(L["side_N"], L["x_N"])), rel=1e-12)
    (fa, wa), (fb, wb) = fn(m, fe.boundary_faces(m))
    fx = fe.face_load(m, fa, wa, np.array([L["x_N"], 0.0, 0.0]))
    fs = fe.face_load(m, fb, wb, np.array([0.0, 0.0, -L["side_N"]]))
    assert fx[0::3].sum() == pytest.approx(L["x_N"], rel=1e-12)
    assert fs[2::3].sum() == pytest.approx(-L["side_N"], rel=1e-12)
    # every loaded node lies on the round (depth in [0, r], s in [t - r, t]), within the chord sag of a straight
    # TET10 edge of length h on the slot's R1.5 arcs, h^2 / (8 R): mid-side nodes sit on the chord (0.053 mm at h 0.8)
    loaded = np.unique(np.concatenate([np.nonzero(fx[0::3])[0], np.nonzero(fs[2::3])[0]]))
    n = pr.depth_from_contour(m.nodes[loaded, :2], st)
    sag = (pr.H0 * 2.0) ** 2 / (8.0 * pr.R_SLOT)  # level -1: h = 2 H0
    assert n.min() > -sag - 1e-3 and n.max() < 1.0 + 1e-3
    assert m.nodes[loaded, 2].min() > 1.9 - 1.0 - 1e-3


def test_round_mesh_leaves_the_process_environment_alone():
    """gmsh.initialize rewrites the OS-level PATH (and adds PYTHONPATH) on Windows behind os.environ's back, which
    broke every later subprocess.run(['git', ...]) in the same pytest process (WinError 2). build_round_mesh must
    hand the process back with a child process seeing the same PATH and PYTHONPATH as os.environ."""
    pytest.importorskip("gmsh")
    import os
    import subprocess
    import sys

    from px2_twin.sims.carriage_statics import plate_notch_round as pr

    pr.build_round_mesh(1.0, -1)
    probe = "import os; print(os.environ.get('PATH', '')); print(os.environ.get('PYTHONPATH', '<unset>'))"
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout
    path, pypath = out.splitlines()[:2]
    assert path == os.environ.get("PATH", "")
    assert pypath == os.environ.get("PYTHONPATH", "<unset>")
    subprocess.run(["git", "--version"], capture_output=True, check=True)
