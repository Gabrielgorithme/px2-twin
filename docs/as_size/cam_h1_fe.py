"""AS-SIZE: 3D linear FE of the cam's H1 cable eye post (Cut-Revolve2, kept unchanged with its Ø6.97 through hole),
7075-T6, under the cable tension Ts. Geometry from docs/strings/cam_proposal.md (H1 table, cam frame). Loads simulated
(BAL-04); model, BCs and material assumed.

Model
- H1 column: R8 outline about (-8.1149, 21.3320), Ø6.97 hole through, z_part -4.0 .. +4.2; cable groove (torus, section
  R1.5 centred at r 8.0, z -2.1: bottom R6.5) and the primary layer's R8 hub groove (same at z +2.1, unloaded here:
  at brace the primary does not reach the H1 hub; it only removes material).
- Root: the primary lobe, the cam mesh's outline at z_part 0.15 cut 14 mm round H1, extruded z 0 .. 4.2 and held
  on the cut; a R0.25 root radius where the boss meets the lobe's bottom face (the proposal draws it sharp). The
  primary layer's own groove round the R8 hub is left out (outer side, unloaded).
- Load: the cable eye's pressure on the groove over the wrap between the leg tangent points (throat 12.05 from the
  boss centre on the lead, legs tangent to R8: -49.6 .. 213.6 deg), inner half of the groove section, toward the
  post axis; resultant scaled to Ts along the lead (toward the fixed point (-10.8933, 1.5283)). One run at 1000 N.

    python docs/as_size/cam_h1_fe.py --h 0.4 0.28  -> docs/as_size/cam_h1_fe.json  (about 5 min)
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

import fe3d
from fe3d import fe

HERE = Path(__file__).resolve().parent
H1 = np.array([-8.1149, 21.3320])
FIXED_PT = np.array([-10.8933, 1.5283])
R_HOLE = 6.97 / 2
RHO = 0.25  # root radius at the boss / lobe junction (largest that clears the cable eye, as on the primary post)
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
E_7075, NU, SY_7075 = 71700.0, 0.33, 503.0
CASES = {"full draw static E35": 501.5, "widened D E40 (cam_proposal)": 745.0, "154 gr": 1310.9, "250 gr": 869.2,
         "400 gr": 547.8, "dry fire EA 300": 1657.2, "dry fire EA 1200 (design)": 3690.0,
         "dry fire EA 1200 x E40/35": 3690.0 * 40 / 35}


def wrap_limits():
    u = (FIXED_PT - H1) / np.linalg.norm(FIXED_PT - H1)
    th = math.degrees(math.atan2(u[1], u[0]))
    a = math.degrees(math.acos(8.0 / 12.05))
    return u, th + a, th - a + 360.0  # CCW from lo to hi round the far side


LOBE_R = 14.0  # the primary lobe is kept within this distance of the H1 centre and held on that cut


def lobe_polygon():
    """The primary lobe round H1: the cam mesh section at z_part 0.15 (the full outline between the layers,
    data/cad_exports/2026-11-30_v1/meshes/LeftCam__Default.stl), cut to LOBE_R about H1, the Ø6.97 hole left out
    (it is cut through everything afterwards)."""
    import sys as _s
    _s.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))
    from load import section, stl  # noqa: E402
    from shapely.geometry import Point, Polygon
    g = section(stl("meshes/LeftCam__Default.stl"), 0.15)
    g = g[1] if isinstance(g, tuple) else g
    lobe = g.intersection(Point(*H1).buffer(LOBE_R, 256))
    P = lobe if lobe.geom_type == "Polygon" else max(lobe.geoms, key=lambda q: q.area)
    return Polygon(P.exterior).simplify(0.01)


def build(h, rho=0.25):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    col = occ.addCylinder(H1[0], H1[1], -4.0, 0, 0, 4.0, 8.0)
    P = lobe_polygon()
    xy = list(P.exterior.coords)[:-1]

    def prism(z_lo, z_hi):
        pts = [occ.addPoint(x, y, z_lo) for x, y in xy]
        ll = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
        sf = occ.addPlaneSurface([occ.addCurveLoop(ll)])
        return [d for d in occ.extrude([(2, sf)], 0, 0, z_hi - z_lo) if d[0] == 3]

    lobe = prism(0.0, 4.2)
    parts = lobe
    if rho > 0:  # root radius where the boss meets the lobe's bottom face (lobe side)
        ring = occ.addCylinder(H1[0], H1[1], -rho, 0, 0, rho, 8.0 + rho)
        core = occ.addCylinder(H1[0], H1[1], -rho - 0.1, 0, 0, rho + 0.2, 8.0)
        tr = occ.addTorus(H1[0], H1[1], -rho, 8.0 + rho, rho)
        ring, _ = occ.cut([(3, ring)], [(3, core), (3, tr)])
        ring, _ = occ.intersect(ring, prism(-rho, 0.0))
        parts = parts + ring
    body, _ = occ.fuse([(3, col)], parts)
    t1 = occ.addTorus(H1[0], H1[1], -2.1, 8.0, 1.5)
    hole = occ.addCylinder(H1[0], H1[1], -5, 0, 0, 10, R_HOLE)
    body, _ = occ.cut(body, [(3, t1), (3, hole)])
    occ.synchronize()
    f = gmsh.model.mesh.field
    d = f"Sqrt((x-({H1[0]}))^2+(y-({H1[1]}))^2)"
    fid = f.add("MathEval")
    f.setString(fid, "F", f"Min(1.2, {h} + 0.3*Max(0, {d}-8.5) + 0.3*Max(0, z+0.2) + 0.3*Max(0, -z-4.0+0.5))")
    fr = f.add("MathEval")  # the root radius
    f.setString(fr, "F", f"{max(rho / 4, 0.04)} + 2*Max(0, Sqrt(({d}-8.0-{rho / 2})^2+(z+{rho / 2})^2)-{rho})")
    fm = f.add("Min")
    f.setNumbers(fm, "FieldsList", [fid, fr])
    f.setAsBackgroundMesh(fm)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.model.mesh.generate(3)
    mesh = fe3d.tet10_from_gmsh(gmsh)
    gmsh.finalize()
    return mesh


def run(h):
    t0 = time.time()
    mesh = build(h, RHO)
    X = mesh.nodes
    faces = fe.boundary_faces(mesh)
    xc = fe3d.face_centroids(mesh, faces)
    rel = xc[:, :2] - H1
    dc = np.hypot(rel[:, 0], rel[:, 1])
    u_lead, lo, hi = wrap_limits()
    sel = (np.abs(xc[:, 2] + 2.1) < 1.5) & (dc < 7.99) & (dc > 6.4)
    a_lo, a_hi = math.radians(lo), math.radians(hi)

    def traction(x):
        r = x[:, :2] - H1
        d = np.hypot(r[:, 0], r[:, 1])
        th = np.arctan2(r[:, 1], r[:, 0])
        th = np.where(th < a_lo, th + 2 * np.pi, th)
        on = (th >= a_lo) & (th <= a_hi)
        beta = np.arctan2(x[:, 2] + 2.1, 8.0 - d)
        w = np.clip(np.cos(beta), 0, None) * on
        er = r / d[:, None]
        t = np.zeros_like(x)
        t[:, 0], t[:, 1] = -er[:, 0] * w, -er[:, 1] * w
        return t

    f = fe3d.traction_load(mesh, faces[sel], traction)
    F = np.array([f[0::3].sum(), f[1::3].sum()])
    f *= 1000.0 / float(F @ u_lead)
    # fixed: the lobe's cut at LOBE_R
    fixed = np.where((np.hypot(*(X[:, :2] - H1).T) > LOBE_R - 0.02) & (X[:, 2] > -1e-6))[0]
    u, avg, elem, info = fe3d.solve(mesh, E_7075, NU, f, fixed)
    vm = fe.von_mises(avg)
    pr = fe.principal(avg)
    dn = np.hypot(*(X[:, :2] - H1).T)
    z = X[:, 2]
    reg = {
        "cable groove (z -3.6..-0.6)": (z < -0.6) & (z > -3.6) & (dn < 8.05),
        "boss root with the root radius (z -0.6..0)": (z >= -0.6) & (z <= 0.0) & (dn < 8.05 + RHO),
        "hole wall (r < 3.6)": dn < R_HOLE + 0.1,
        "lobe (z > 0), 1 mm inside the held cut": (z > 0.0) & (dn < LOBE_R - 1.0),
    }
    out = {}
    for k, m in reg.items():
        i = np.where(m)[0]
        j = i[np.argmax(vm[i])]
        out[k] = dict(vm_per_kN=round(float(vm[j]), 2), at=[round(float(v), 3) for v in X[j]],
                      s1_per_kN=round(float(pr[i, 2].max()), 2), s3_per_kN=round(float(pr[i, 0].min()), 2))
    return dict(h=h, root_radius=RHO, n_tet=mesh.info["n_tet"], secs=round(time.time() - t0, 1), wrap_deg=[round(lo, 1), round(hi, 1)],
                lead_dir=[round(float(v), 4) for v in u_lead], solver=info, regions=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=float, nargs="+", default=[0.3, 0.2])
    a = ap.parse_args()
    runs = []
    for h in a.h:
        runs.append(run(h))
        r = runs[-1]
        print(json.dumps({k: r[k] for k in ("h", "n_tet", "secs", "wrap_deg")}), flush=True)
        for k, v in r["regions"].items():
            print("   ", k, v, flush=True)
    fin = runs[-1]["regions"]
    cases = {n: dict(Ts_N=ts, vm_MPa={k: round(v["vm_per_kN"] * ts / 1000, 1) for k, v in fin.items()})
             for n, ts in CASES.items()}
    out = dict(task="AS-SIZE", what="cam H1 cable eye post (R8, Ø6.97 hole kept), 7075-T6, 3D TET10 FE",
               provenance="loads simulated (BAL-04); geometry docs/strings/cam_proposal.md; model, BCs, material assumed",
               runs=runs, cases=cases, yield_MPa=SY_7075)
    (HERE / "cam_h1_fe.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
