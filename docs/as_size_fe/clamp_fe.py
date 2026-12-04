"""AS-SIZE-FE: 3D FE of the LimbClamp as drawn by CAD-B (7075-T6, tension-side wall 3.0, blind slot, R1.5 exits).

Geometry: `OneDrive/PX2/STEP/LimbClamp.step` (exported 2026-12-04 04:33, after CAD-B), copied to scratch/as_size_fe.
Part frame: x along the limb (end wall face x 3, exit x 20; a = -x), y across the slot (slot y +-2.55; tension-side
wall y -2.55..-5.55, compression wall y 2.55..4.55; m = -y), z along the limb width (limb z -15..15, spacer above).
Axle half-bore R3.025 about (x 10, y -7.743), z -17..-9.

Model (assumed):
- the LimbClampSpacer (5.1, between the walls above the limb, clamped by the two M4) fused to both walls over
  x 0.5..19.5, z 15.2..22.0: the "held" edge of AS-SIZE's plate model, here in 3D;
- the 6 mm axle as a rigid frictionless pin: springs normal to the half-bore surface over the loaded arc and the
  pin's length (L0 of 12-04 with springs over the whole half-bore was rejected: fictitious tension at the split
  face and the blind end, see the handoff);
- the limb tip's forces on the clamp, per limb, from STR-08's tip resultant (V across, N into the end wall) at two
  directions, brace (after-shot peaks) and full draw (rear stop): N as a uniform traction on the end-wall face (x 3);
  the exit force on the tension wall's R1.5 exit round and the flat next to it (x 17.5..20, toward -y); the far-end
  force on the wall face next to the end wall (x 3..4.5; on the tension wall if positive, else on the compression
  wall). R_exit and R_far from the exact force and moment balance about the pin, so the pin carries no moment;
- the limb's force uniform along its width (z -12.45..14.5, the flat part of the walls); variants with all the exit
  force on the upper or the lower half of the width (sensitivity).
7075-T6 E 71.7 GPa, nu 0.33. Results per N of the "clamp" load (both limbs of one cam; one LimbClamp takes half).

    python docs/as_size_fe/clamp_fe.py <level>   -> appends to docs/as_size_fe/clamp_fe.jsonl
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

from common import HERE, NU, E_MOD, ROOT, append_jsonl, face_normals, fe, fe3d, make_solver, peak_gb, peaks, penalty_K

E = E_MOD["7075-T6"]
ALPHA = 1.0e6
STEP = ROOT / "scratch" / "as_size_fe" / "LimbClamp.step"
PIN = (10.0, -7.743, 3.025)
X_EXIT_C, X_FAR_C, X_FLOOR = 19.0, 3.75, 3.0  # load centroids along x (exit round, far band, end wall)
Z_LIMB = (-12.45, 14.5)
# STR-08 tip resultant directions (both limbs, E35; docs/as_size/hand_checks.py TIP_DIRS): V, N, |F|
TIP_DIRS = {"brace": (83.237, 78.834, 114.644), "full draw": (371.057, 561.415, 672.957)}

LEVELS = {0: dict(h_far=1.0, h_wall=0.4, balls=[]), 1: dict(h_far=1.0, h_wall=0.4, h_ball=0.2),
          2: dict(h_far=1.0, h_wall=0.4, h_ball=0.1)}
# balls (x, y, z, radius) at the L0b peaks: the half-bore blind-end corner next to the tension wall, the tab edge,
# the tension wall's exit corners at the tab and at the spacer
BALLS = [(12.1, -5.3, -9.0, 1.2), (8.2, -5.1, -9.0, 1.2), (6.0, -7.5, -17.0, 1.0), (18.9, -2.6, 15.2, 1.0),
         (19.0, -4.0, -6.5, 1.2)]


def split(kind):
    """Per limb per N of clamp load: (R_exit, R_far, N), from y-force and moment balance about the pin."""
    V, N, F = TIP_DIRS[kind]
    v, n = 0.5 * V / F, 0.5 * N / F
    xe, xf = X_EXIT_C - PIN[0], X_FAR_C - PIN[0]
    # sum Mz = -xe*Re - xf*Rf + (0 - PIN[1])*n = 0 ; Re + Rf = v
    Re = (-xf * v + (-PIN[1]) * n) / (xe - xf)
    return Re, v - Re, n


def build(h_far, h_wall, balls):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("clamp")
    occ = gmsh.model.occ
    part = occ.importShapes(str(STEP))
    sp_ = occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8)
    occ.fuse(part, [(3, sp_)])
    occ.synchronize()
    f = gmsh.model.mesh.field
    # tension wall, end wall and tab: y < -2.3 or x < 4.5 ; bore zone
    expr = [f"Min({h_far}, {h_wall} + 0.3*Max(0, Max(y + 2.3, Min(x - 4.5, 0.0*x + 99))))",
            f"Min({h_far}, {h_wall} + 0.3*Max(0, Sqrt((x-10)^2+(y+7.743)^2) - 3.8))"]
    for (bx, by, bz, br, bh) in balls:
        expr.append(f"Min({h_far}, {bh} + 0.3*Max(0, Sqrt((x-({bx}))^2+(y-({by}))^2+(z-({bz}))^2)-{br}))")
    ids = []
    for e in expr:
        i = f.add("MathEval")
        f.setString(i, "F", e)
        ids.append(i)
    fm = f.add("Min")
    f.setNumbers(fm, "FieldsList", ids)
    f.setAsBackgroundMesh(fm)
    for k in ("Mesh.MeshSizeExtendFromBoundary", "Mesh.MeshSizeFromPoints", "Mesh.MeshSizeFromCurvature"):
        gmsh.option.setNumber(k, 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.model.mesh.generate(3)
    m = fe3d.tet10_from_gmsh(gmsh)
    gmsh.finalize()
    return m


REGIONS = {
    # the tension-side wall, away from the end wall's sharp CAD edge (x > 4.0) and from the fused spacer (z < 14.8)
    "tension wall (y -5.55..-2.55, x 4..20, z -9..14.8)": lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (X[:, 0] > 4.0) & (X[:, 2] > -9.0) & (X[:, 2] < 14.8),
    "tension wall at the spacer edge (z 14.8..16)": lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (X[:, 2] >= 14.8) & (X[:, 2] < 16.0),
    "tab and wall root (z < -9, outside the bore zone)": lambda X: (X[:, 2] <= -9.0) & (np.hypot(X[:, 0] - 10, X[:, 1] + 7.743) > 3.6),
    "bore zone (r < 3.6 about the pin)": lambda X: (np.hypot(X[:, 0] - 10, X[:, 1] + 7.743) <= 3.6) & (X[:, 2] < -8.9),
    "end wall and its corners (x < 4.0)": lambda X: X[:, 0] < 4.0,
    "compression wall (y > 2.5)": lambda X: X[:, 1] > 2.5,
    "tension wall as a plate, away from the half-bore (z -7..14.8, x 4..20)": lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (X[:, 0] > 4.0) & (X[:, 2] > -7.0) & (X[:, 2] < 14.8),
    "half-bore blind-end corner (z -9.6..-8.4, r 2.9..4.2)": lambda X: (X[:, 2] > -9.6) & (X[:, 2] < -8.4) & (np.hypot(X[:, 0] - 10, X[:, 1] + 7.743) > 2.9) & (np.hypot(X[:, 0] - 10, X[:, 1] + 7.743) < 4.2),
}


def run(level, balls=None):
    t0 = time.time()
    L = LEVELS[level]
    bl = [] if not balls else [tuple(b) + (L["h_ball"],) for b in balls]
    mesh = build(L["h_far"], L["h_wall"], bl)
    X = mesh.nodes
    faces = fe.boundary_faces(mesh)
    xc = fe3d.face_centroids(mesh, faces)
    nrm = face_normals(mesh, faces)
    rp = np.hypot(xc[:, 0] - PIN[0], xc[:, 1] - PIN[1])
    # pin contact (unilateral in effect): the loaded arc only, 0..135 deg from +x (the pin force on the clamp points
    # at 46.6 deg at brace and 33.5 deg at full draw: +-90 deg about them, cut at 0 by the split face), and only over
    # the pin's length (the 6X25 ends at z -9.1, 0.1 short of the half-bore's blind end; CAD-B)
    ang = np.degrees(np.arctan2(xc[:, 1] - PIN[1], xc[:, 0] - PIN[0]))
    bore = (np.abs(rp - PIN[2]) < 0.05) & (xc[:, 2] > -17.01) & (xc[:, 2] < -9.1) & (ang > 0.0) & (ang < 135.0)
    nb = np.c_[xc[:, 0] - PIN[0], xc[:, 1] - PIN[1], 0 * rp] / rp[:, None]
    inz = (xc[:, 2] > Z_LIMB[0]) & (xc[:, 2] < Z_LIMB[1])
    exit_ = inz & (xc[:, 0] > 17.5) & (xc[:, 1] < -2.5) & (xc[:, 1] > -3.3) & (nrm[:, 1] > 0.3)
    far_t = inz & (xc[:, 0] > 3.0) & (xc[:, 0] < 4.5) & (np.abs(xc[:, 1] + 2.55) < 0.02) & (nrm[:, 1] > 0.9)
    far_c = inz & (xc[:, 0] > 3.0) & (xc[:, 0] < 4.5) & (np.abs(xc[:, 1] - 2.55) < 0.02) & (nrm[:, 1] < -0.9)
    floor = (np.abs(xc[:, 0] - X_FLOOR) < 0.02) & (nrm[:, 0] > 0.9) & (np.abs(xc[:, 1]) < 2.56) & (xc[:, 2] < 14.0)
    K = fe.assemble_K(mesh, E, NU, chunk=8000) + penalty_K(mesh, faces[bore], nb[bore], ALPHA)
    K = K.tocsr()
    # free modes left by a frictionless pin: translation along z and rotation about the pin axis -> pin u_z of the
    # bore nodes' mean... simplest: u_z = 0 on the bore's end face nodes (z -17 plane within r < 3.6, a few nodes)
    # and u_x at one node far from everything on the symmetry of the load (reaction checked ~0)
    # one node in z (the applied z resultant is 0; L0b fixed a patch at the bore mouth and made a fixity-edge peak)
    zfix = np.array([int(np.argmin(np.linalg.norm(X[: mesh.n_corner] - np.array([19.5, -7.5, -17.0]), axis=1)))])
    j = int(np.argmin(np.linalg.norm(X[: mesh.n_corner] - np.array([10.0, 0.0, 22.58]), axis=1)))
    fixed = np.unique(np.r_[3 * zfix + 2, 3 * j])
    solve = make_solver(K, fixed, X)
    mem = dict(K=peak_gb())

    def band_load(sel, vec, weight=None):
        w = weight if weight is not None else (lambda x: np.ones(len(x)))
        g = fe3d.traction_load(mesh, faces[sel], lambda x: w(x)[:, None] * np.asarray(vec, float)[None, :])
        tot = g.reshape(-1, 3).sum(0) @ np.asarray(vec, float)
        return g / tot

    res = dict(level=level, h=L, balls=bl, n_tet=mesh.info["n_tet"], n_node=mesh.info["n_node"],
               n_faces=dict(bore=int(bore.sum()), exit=int(exit_.sum()), far_t=int(far_t.sum()),
                            far_c=int(far_c.sum()), floor=int(floor.sum())), cases={})
    variants = {"uniform": None, "exit on upper half (z > 1)": lambda x: (x[:, 2] > 1.0).astype(float),
                "exit on lower half (z < 1)": lambda x: (x[:, 2] <= 1.0).astype(float)}
    for kind in TIP_DIRS:
        Re, Rf, n = split(kind)
        for vname, wfn in variants.items():
            if kind == "full draw" and vname != "uniform":
                continue
            f = Re * band_load(exit_, [0, -1, 0], wfn) + n * band_load(floor, [-1, 0, 0])
            f += Rf * band_load(far_t, [0, -1, 0]) if Rf >= 0 else (-Rf) * band_load(far_c, [0, 1, 0])
            f *= 1000.0  # per kN of clamp load
            u, info = solve(f)
            avg, _ = fe.nodal_stress(mesh, u, E, NU)
            vm = fe.von_mises(avg)
            pr = fe.principal(avg)
            Fsum = f.reshape(-1, 3).sum(0)
            res["cases"][f"{kind} | {vname}"] = dict(
                split_per_N_clamp=dict(R_exit=round(Re, 4), R_far=round(Rf, 4), N=round(n, 4)),
                applied_sum_N=[round(float(v), 2) for v in Fsum], solver=info,
                max_disp_um=round(float(np.abs(u).max() * 1000), 2),
                regions={k: [dict(p, s1=round(float(pr[np.argmin(np.linalg.norm(X - np.array(p["at"]), axis=1)), 2]), 1))
                             for p in peaks(X, vm, fn(X), n=4, sep=1.0)] for k, fn in REGIONS.items()})
            mem[f"{kind} {vname}"] = peak_gb()
    res["secs"] = round(time.time() - t0, 1)
    res["mem_GB"] = mem
    res["peak_mem_GB"] = peak_gb()
    return res


if __name__ == "__main__":
    lvl = int(sys.argv[1])
    balls = json.loads(sys.argv[2]) if len(sys.argv) > 2 else (BALLS if lvl > 0 else None)
    r = run(lvl, balls)
    append_jsonl(HERE / "clamp_fe.jsonl", r)
    print(lvl, r["n_tet"], r["secs"], r["peak_mem_GB"], r["n_faces"])
    for k, c in r["cases"].items():
        print(k, c["applied_sum_N"], {kk: v[0]["vm"] for kk, v in c["regions"].items() if v})
