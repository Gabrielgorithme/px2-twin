"""AS-SIZE-FE: 3D FE of the CableKnob (6061-T6) under the cable eye and the M6 countersunk head.

Geometry (exact, from the CAD export mesh `data/cad_exports/2026-11-30_v1/meshes/CableKnob__Default.stl`, axisymmetric,
knob frame: axis z, bottom face z 0 on the Tensioner wing top face B z 18.0, cable groove centre z 2.0 = B z 20.0):
outer R7.5, height 4.0; cable groove = arc R1.5 centred at (r 7.5, z 2.0) between (7.22, 0.526) and (7.22, 3.474),
each end joined to the OD by a 45 deg chamfer to z 0.25 / 3.75; bore R3.2 for z 0..0.9, then a 90 deg countersink
to R6.3 at the top face. The thinnest wall, groove upper flank to countersink cone, is 0.76 mm at (r 6.44, z 3.06).

Load cases (per kN; combined linearly afterwards):
- "eye": the cable eye wraps the back half of the groove (theta 90..270 deg from the cable direction +x) and pulls the
  knob toward +x. Rope on a pin: constant leg tension, so the pressure is uniform in theta (baseline, physics of a
  wrap) and cos(phi) across the groove profile (phi from the groove bottom), normal to the groove surface. Variant
  "eye_cos": cos(theta) in theta as well (more concentrated, sensitivity). Resultant 1 kN along +x.
- "preload": the M6 head (rigid) moved down along z; scaled to 1 kN of axial head force.
Supports (assumed): the M6 countersunk head as a rigid, frictionless cone in contact with the countersink up to the
head's edge (r <= R_HEAD; ISO 10642 M6 dk 11.3-12.0 actual: R_HEAD 5.9 baseline, 5.65 variant): springs normal to
the cone only (bilateral: valid while the preload keeps the contact closed, checked); the bottom face on the wing:
springs along z only (frictionless). One node pinned tangentially (theta) to stop the free spin; the load is
symmetric so its reaction is ~0 (checked). Penalty stiffness ALPHA 1e6 N/mm3 (about 15x E per mm; sensitivity
checked by the reaction balance).

    python docs/as_size_fe/knob_fe.py <level> [r_head]   -> appends to docs/as_size_fe/knob_fe.jsonl
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

from common import HERE, NU, E_MOD, append_jsonl, face_normals, fe, fe3d, make_solver, peak_gb, peaks, penalty_K

E = E_MOD["6061-T6"]
ALPHA = 1.0e6
GROOVE_C = (7.5, 2.0)
GROOVE_R = 1.5
LIP = (6.44, 3.06)  # thinnest point on the groove side

# levels: (h_far, h_lip, h_corner, half model). L0: full knob, lip zone 0.2 all round (the countersink's lower edge
# at about 0.6). L1/L2: half model (symmetry plane y 0, the loads are symmetric about it), fine zone only in the
# loaded back sector (within 50 deg of -x): lip 0.1, then the countersink's lower edge ring 0.15 -> 0.075.
LEVELS = {0: (0.4, 0.2, None, False), 1: (0.4, 0.1, 0.15, True), 2: (0.4, 0.1, 0.075, True)}
# L2 also adds a ball h 0.05 (radius 0.6) at the L1 lip peak, knob frame (-6.35, 0, 2.96): the lip halving 0.1 -> 0.05
LIP_BALL = {2: (-6.35, 0.0, 2.96, 0.6, 0.05)}
SECTOR = "Max(0, Max(x, Abs(y) - 1.19*Abs(x)))"  # 0 inside the back sector, distance-like outside


def build(h_far, h_lip, h_corner=None, half=False, lip_ball=None, d=0.0):
    """d: the countersink (and the head in it) d mm higher than the CAD of 11-30 (DRYFIRE-GAINS-DRAFT)."""
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("knob")
    occ = gmsh.model.occ
    # profile in the x-z plane (x = r), counter-clockwise
    P = [(3.2, 0.0), (7.5, 0.0), (7.5, 0.25), (7.22, 0.526)]
    pts = [occ.addPoint(x, 0, z) for x, z in P]
    c = occ.addPoint(GROOVE_C[0], 0, GROOVE_C[1])
    top_g = occ.addPoint(7.22, 0, 3.474)
    rest = [(7.5, 3.75), (7.5, 4.0), (6.3 - d, 4.0), (3.2, 0.9 + d)]
    pts2 = [occ.addPoint(x, 0, z) for x, z in rest]
    L = [occ.addLine(pts[0], pts[1]), occ.addLine(pts[1], pts[2]), occ.addLine(pts[2], pts[3]),
         occ.addCircleArc(pts[3], c, top_g), occ.addLine(top_g, pts2[0]), occ.addLine(pts2[0], pts2[1]),
         occ.addLine(pts2[1], pts2[2]), occ.addLine(pts2[2], pts2[3]), occ.addLine(pts2[3], pts[0])]
    s = occ.addPlaneSurface([occ.addCurveLoop(L)])
    occ.revolve([(2, s)], 0, 0, 0, 0, 0, 1, math.pi)
    if not half:
        occ.revolve([(2, s)], 0, 0, 0, 0, 0, 1, -math.pi)
        occ.removeAllDuplicates()
    occ.synchronize()
    f = gmsh.model.mesh.field
    # lip zone: the upper ring between the countersink and the groove (r > 4.6, z > 1.6), and the groove floor
    sec = SECTOR if half else "0"
    e1 = f.add("MathEval")
    f.setString(e1, "F", f"Min({h_far}, {h_lip} + 0.3*Max(0, Max(4.6 - Sqrt(x*x+y*y), 1.6 - z)) + 0.3*{sec})")
    ids = [e1]
    if lip_ball:
        bx, by, bz, br, bh = lip_ball
        e3 = f.add("MathEval")
        f.setString(e3, "F", f"Min({h_far}, {bh} + 0.3*Max(0, Sqrt((x-({bx}))^2+(y-({by}))^2+(z-({bz}))^2)-{br}))")
        ids.append(e3)
    if h_corner:
        e2 = f.add("MathEval")
        f.setString(e2, "F", f"Min({h_far}, {h_corner} + 0.3*Max(0, Sqrt((Sqrt(x*x+y*y)-3.2)^2+(z-{0.9 + d})^2) - 0.6) + 0.3*{sec})")
        ids.append(e2)
    e1 = f.add("Min")
    f.setNumbers(e1, "FieldsList", ids)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    f.setAsBackgroundMesh(e1)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.model.mesh.generate(3)
    m = fe3d.tet10_from_gmsh(gmsh)
    gmsh.finalize()
    return m


def run(level, r_head=5.9, d=0.0, pairs=None, save=None):
    """save: .npz path for the nodes, tets and per-kN nodal stresses of the three basis loads."""
    t0 = time.time()
    h_far, h_lip, h_corner, half = LEVELS[level]
    FT = 500.0 if half else 1000.0  # load on the model per kN of total (half model: half of it)
    mesh = build(h_far, h_lip, h_corner, half, LIP_BALL.get(level), d)
    X = mesh.nodes
    faces = fe.boundary_faces(mesh)
    xc = fe3d.face_centroids(mesh, faces)
    n = face_normals(mesh, faces)
    rc = np.hypot(xc[:, 0], xc[:, 1])
    # countersink cone: r = z + 2.3, normal at 45 deg (pointing to the axis and up)
    cone = (np.abs(rc - xc[:, 2] - 2.3 + d) < 0.03) & (xc[:, 2] > 0.9 + d) & (rc <= r_head)
    bottom = (np.abs(xc[:, 2]) < 1e-6) & (n[:, 2] < -0.99)
    dg = np.hypot(rc - GROOVE_C[0], xc[:, 2] - GROOVE_C[1])
    groove = (np.abs(dg - GROOVE_R) < 0.03) & (rc < 7.25)
    # cone springs along the cone's exact normal (not the facet's)
    er = np.c_[xc[:, 0], xc[:, 1], 0 * rc] / rc[:, None]
    ncone = (-er + np.array([0, 0, 1.0])) / math.sqrt(2)
    K = fe.assemble_K(mesh, E, NU, chunk=8000)
    Kc = penalty_K(mesh, faces[cone], ncone[cone], ALPHA)
    Kb = penalty_K(mesh, faces[bottom], np.tile([0, 0, 1.0], (bottom.sum(), 1)), ALPHA)
    K = (K + Kc + Kb).tocsr()
    # tangential pin: u_y of the node nearest (4.6, 0, 2.0), on the load's symmetry plane (no y resultant there)
    j = int(np.argmin(np.linalg.norm(X[: mesh.n_corner] - np.array([4.6, 0.0, 2.0]), axis=1)))
    fixed = np.array([3 * j + 1])
    if half:  # symmetry plane y 0: u_y = 0 (also removes the free spin)
        fixed = 3 * np.where(np.abs(X[:, 1]) < 1e-6)[0] + 1
    solve = make_solver(K, fixed, X)
    mem = dict(K=peak_gb())

    def eye_load(cos_theta):
        sel = groove
        def tr(x):
            r = np.hypot(x[:, 0], x[:, 1])
            er_ = np.c_[x[:, 0] / r, x[:, 1] / r, 0 * r]
            th_w = np.clip(-x[:, 0] / r, 0, None) if cos_theta else (x[:, 0] < 0).astype(float)
            v = np.c_[r - GROOVE_C[0], x[:, 2] - GROOVE_C[1]] / GROOVE_R  # (dr, dz), unit, = -n_out in r-z
            cphi = np.clip(-v[:, 0], 0, None)
            w = th_w * cphi
            return w[:, None] * (v[:, 0:1] * er_ + v[:, 1:2] * np.array([0, 0, 1.0]))
        f = fe3d.traction_load(mesh, faces[sel], tr)
        f *= FT / f[0::3].sum()
        return f

    loads = {"eye": eye_load(False), "eye_cos": eye_load(True)}
    # preload: the rigid head moved down by 1 um along z (ground displacement ug of the cone springs); the solution
    # is scaled afterwards by the head force actually transmitted (the knob is squeezed between two stiff supports)
    ug1 = np.zeros(K.shape[0]); ug1[2::3] = -1e-3
    res = dict(level=level, h=[h_far, h_lip, h_corner], half=half, r_head=r_head, n_tet=mesh.info["n_tet"], n_node=mesh.info["n_node"],
               n_faces=dict(cone=int(cone.sum()), bottom=int(bottom.sum()), groove=int(groove.sum())), cases={})
    rr = np.hypot(X[:, 0], X[:, 1])
    regions = {
        "upper lip (groove flank to countersink, z > 2.0)": (X[:, 2] > 2.0) & (rr > 4.3) & (X[:, 2] < 3.999),
        "groove floor and lower flank (z <= 2.0, r > 5.5)": (X[:, 2] <= 2.0) & (rr > 5.5),
        "bore and lower ring (r <= 5.5, z <= 2.0)": (X[:, 2] <= 2.0) & (rr <= 5.5),
        "top face edge (z 4.0)": X[:, 2] >= 3.999,
        # the same lip split in two (DRYFIRE-GAINS-DRAFT): the groove side, and the cone under the rigid head and its rim
        "lip, groove side": (X[:, 2] > 2.0) & (X[:, 2] < 3.999) & (rr > X[:, 2] + 2.3 - d + 0.35) & (rr > 4.3),
        "cone under the head (contact)": (X[:, 2] > 2.0) & (X[:, 2] < 3.999) & (rr <= X[:, 2] + 2.3 - d + 0.35),
    }
    S, P_cone = {}, {}
    for name in ("eye", "eye_cos", "preload"):
        if name == "preload":
            u, info = solve(Kc @ ug1)
            ug = ug1
        else:
            u, info = solve(loads[name])
            ug = np.zeros_like(u)
        Fc = -(Kc @ (u - ug)).reshape(-1, 3).sum(0)  # force of the head on the knob
        Fb = -(Kb @ u).reshape(-1, 3).sum(0)  # force of the wing on the knob
        if name == "preload":
            sc = FT / -Fc[2]
            u, ug, Fc, Fb = u * sc, ug * sc, Fc * sc, Fb * sc
        avg, _ = fe.nodal_stress(mesh, u, E, NU)
        S[name] = avg
        vm = fe.von_mises(avg)
        s1 = fe.principal(avg)[:, 2]
        # contact pressure on each cone face (positive = compression), knob moving into the head along n_out
        Uf = (u - ug).reshape(-1, 3)[faces[cone][:, :3]].mean(1)
        P_cone[name] = ALPHA * np.einsum("fi,fi->f", Uf, ncone[cone])
        res["cases"][name] = dict(solver=info, max_disp_um=round(float(np.abs(u).max() * 1000), 3),
                                  force_head_on_knob_N=[round(float(v), 1) for v in Fc],
                                  force_wing_on_knob_N=[round(float(v), 1) for v in Fb],
                                  cone_pressure_min_max=[round(float(P_cone[name].min()), 2), round(float(P_cone[name].max()), 2)],
                                  regions={k: [dict(p, s1=round(float(s1[np.argmin(np.linalg.norm(X - np.array(p["at"]), axis=1))]), 1))
                                               for p in peaks(X, vm, m)] for k, m in regions.items()})
        mem[name] = peak_gb()
    # combined: eye x Ts + preload x P, at this task's loads (E40, setting (c); loads.py)
    Acone = 0.5 * np.linalg.norm(np.cross(X[faces[cone][:, 1]] - X[faces[cone][:, 0]], X[faces[cone][:, 2]] - X[faces[cone][:, 0]]), axis=1)
    combos = {}
    pairs = pairs or [(P, Ts, tag) for P in (0.0, 1.0, 2.0, 3.0, 5.0, 8.0)
                      for Ts, tag in ((1.830, "154 gr E40"), (1.701, "dry fire EA 271"))]
    for P, Ts, tag in pairs:
        for ek in ("eye", "eye_cos"):
            s_ = Ts * S[ek] + P * S["preload"]
            vm = fe.von_mises(s_)
            pc = Ts * P_cone[ek] + P * P_cone["preload"]
            key = f"{tag} | {ek} | preload {P:g} kN"
            combos[key] = dict(regions={k: peaks(X, vm, m, n=1)[0] for k, m in regions.items()},
                               cone_area_open_fraction=round(float(Acone[pc < 0].sum() / Acone.sum()), 3))
    res["combos"] = combos
    if save:
        np.savez(save, X=X, tets=mesh.tets, **S)
    res["secs"] = round(time.time() - t0, 1)
    res["mem_GB"] = mem
    res["peak_mem_GB"] = peak_gb()
    return res


if __name__ == "__main__":
    lvl = int(sys.argv[1])
    rh = float(sys.argv[2]) if len(sys.argv) > 2 else 5.9
    r = run(lvl, rh)
    append_jsonl(HERE / "knob_fe.jsonl", r)
    print(lvl, rh, r["n_tet"], r["secs"], r["peak_mem_GB"])
    for k, c in r["cases"].items():
        print(k, c["force_head_on_knob_N"], c["force_wing_on_knob_N"], c["cone_pressure_min_max"],
              {kk: v[0]["vm"] for kk, v in c["regions"].items() if v})
