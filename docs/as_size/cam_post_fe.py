"""AS-SIZE: 3D linear FE of cam D's primary eye post (R4.0, solid, groove 3.0 x 1.5 bottom R2.5) with its lug and the
cable-layer disc, 7075-T6. Geometry from docs/strings/cam_post_band.json (cases.D.band_post), cam frame (LeftCam x-y,
origin on the axle, z_part). Loads from BAL-04 (simulated). Method and BCs are `assumed`.

Model
- Disc: R11 slab z_bot..+0.3 with the R5 (Ø10) bearing bore; the bore surface is fixed (the cam reacts on its axle).
  The cable groove on the rim (172..345 deg) is far from the lug and is not modelled.
- Lug: the lines and arcs of band_post.lug (lower edge, R1.5 fillet, pillar arc, upper edge), z_bot..+0.3.
  Variants (--post): "R4.0" the proposal; "R4.0 edge -2.5" the lower edge tangent to the disc at -2.5 deg;
  "R4.25" a larger post in the same layout. z_bot (--zbot): -4.0 the proposal, -4.2 the cam's bottom face.
- Post: R cylinder z_bot..+4.0 about (12.5805, 8.5594); groove as a torus cut, section circle R1.5 centred at
  r R, z 2.1 (bottom R-1.5, edges z 0.6 / 3.6; CAD-11's 3.0 x 1.5 with R1.49 fillets differs by a 0.02 flat).
  The post meets the lug's top face (z 0.3) on the lug side with a root radius rho (--rho, R0.25: the largest that
  keeps the Ø3 eye clear where it wraps the post; the cord bottom is 0.3 above the lug face); the proposal draws it
  sharp, which is singular in FE.
- Load: the eye's cord pressure on the groove, over the wrap between the two leg tangent points (R4.0: -23.4 ..
  195.6 deg about the post centre), on the inner half of the groove section (cos weight about the radial), directed
  toward the post axis; scaled so that its resultant along the post-to-throat direction equals Tp. Linear, so one
  run at 1000 N is scaled to every case.

    python docs/as_size/cam_post_fe.py --h 0.3 0.2 0.15 --rho 0.25 --rfine 6 --post "R4.0" --zbot -4.0 --out cam_post_fe_proposal.json
    python docs/as_size/cam_post_fe.py --h 0.3 0.2 0.15 --rho 0.25 --rfine 6 --post "R4.0 edge -2.5" --zbot -4.2   (about 8 min each)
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
C = np.array([12.5805, 8.5594])
THROAT = np.array([11.7643, -3.4129])
# post geometry: R4.0 = docs/strings/cam_post_band.json cases.D.band_post (the proposal); R4.25 = the same layout
# rebuilt by px2_twin.sims.string_opt.cam_report._post_layout(11.0, -3.9, 31.82, theta_last -40.5, eye_r=4.25)
# (same centre, throat, lower edge and R1.5 lug fillet rule)
GEOMS = {
    "R4.0": dict(R=4.0, PL=(10.9843, 0.5868), fc=(12.3541, 3.064), fa=(-176.94, -272.36), QU=(12.1041, 12.5309),
              PU=(-1.3102, 10.9217), legs=((16.2523, 6.9726), (8.7273, 7.4856))),
    "R4.25": dict(R=4.25, PL=(10.9849, 0.5757), fc=(12.3697, 2.8132), fa=(-177.0, -272.1), QU=(11.9967, 12.7691),
               PU=(-1.5111, 10.8957), legs=((16.4434, 6.7873), (8.5128, 7.328))),
    # R4.0 with the lug's lower edge tangent to the disc at -2.5 deg instead of 3.06 (theta_last -46.0 in
    # _post_layout): the R1.5 fillet moves 0.29 mm outward; upper edge unchanged
    "R4.0 edge -2.5": dict(R=4.0, PL=(10.9895, -0.4798), fc=(12.6455, 3.0597), fa=(177.5, 90.68),
                           QU=(12.1041, 12.5309), PU=(-1.3102, 10.9217), legs=((16.2523, 6.9726), (8.7273, 7.4856))),
}
POST = "R4.0"
E_7075, NU = 71700.0, 0.33
SY_7075 = 503.0
RFINE = 3.0  # root-radius mesh: rho / RFINE
Z_BOT = -4.0  # bottom of the lug, pillar and disc (the proposal: -4.0; the cam's bottom face is -4.2)
CASES = {  # Tp per string half, N (BAL-04, simulated; docs/ballistics/after_shot_pick.json)
    "full draw static E35": 179.8, "rear stop static E40 band worst (STR-14)": 330.5,
    "154 gr": 679.0, "250 gr": 447.1, "400 gr": 270.2,
    "dry fire EA 300": 858.4, "dry fire EA 1200 (design)": 1929.0,
    "dry fire EA 1200 x E40/35": 1929.0 * 40 / 35,
}


def build(h: float, rho: float = 0.25):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Geometry.Tolerance", 1e-3)  # the band_post arcs are given to 4 decimals
    occ = gmsh.model.occ
    z0, zt = Z_BOT, 0.3
    disc = occ.addCylinder(0, 0, z0, 0, 0, zt - z0, 11.0)
    # lug outline: polygon (lower edge, chord of the fillet, pillar tangent, upper edge, chord inside the disc)
    # + the pillar disc R4.0 - the R1.5 fillet circle (tangent to the lower edge and to the pillar), extruded
    G = GEOMS[POST]
    R = G["R"]
    a0, a1 = (math.radians(v) for v in G["fa"])
    fcx, fcy = G["fc"]
    pts = [G["PL"], (fcx + 1.5 * math.cos(a0), fcy + 1.5 * math.sin(a0)),
           (fcx + 1.5 * math.cos(a1), fcy + 1.5 * math.sin(a1)), G["QU"], G["PU"]]
    pp = [occ.addPoint(x, y, z0) for x, y in pts]
    ll = [occ.addLine(pp[k], pp[(k + 1) % len(pp)]) for k in range(len(pp))]
    surf = occ.addPlaneSurface([occ.addCurveLoop(ll)])
    poly = [d for d in occ.extrude([(2, surf)], 0, 0, zt - z0) if d[0] == 3]
    pil = occ.addCylinder(C[0], C[1], z0, 0, 0, zt - z0, R)
    lug_u, _ = occ.fuse(poly, [(3, pil)])
    fil = occ.addCylinder(fcx, fcy, z0 - 1, 0, 0, zt - z0 + 2, 1.5)
    lug_c, _ = occ.cut(lug_u, [(3, fil)])
    post = occ.addCylinder(C[0], C[1], z0, 0, 0, 4.0 - z0, R)
    tor = occ.addTorus(C[0], C[1], 2.1, R, 1.5)
    post_cut, _ = occ.cut([(3, post)], [(3, tor)])
    parts = lug_c + post_cut
    def foot_prism(h_):
        s2 = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(a, b) for a, b in zip(
            [occ.addPoint(x, y, zt) for x, y in pts], [occ.addPoint(x, y, zt) for x, y in pts[1:] + pts[:1]])])])
        ft = [d for d in occ.extrude([(2, s2)], 0, 0, h_) if d[0] == 3]
        ft, _ = occ.cut(ft, [(3, occ.addCylinder(fcx, fcy, zt - 1, 0, 0, 3, 1.5))])
        return ft

    def root_ring(r_):
        """Fillet material of radius r_ round the post root, lug side only."""
        ring = occ.addCylinder(C[0], C[1], zt, 0, 0, r_, R + r_)
        core = occ.addCylinder(C[0], C[1], zt - 0.1, 0, 0, r_ + 0.2, R)
        tr = occ.addTorus(C[0], C[1], zt + r_, R + r_, r_)
        ring, _ = occ.cut([(3, ring)], [(3, core), (3, tr)])
        ring, _ = occ.intersect(ring, foot_prism(r_))
        return ring

    if rho > 0:  # root radius where the post meets the lug's top face (lug side only)
        parts = parts + root_ring(rho)
    body, _ = occ.fuse([(3, disc)], parts)
    bore = occ.addCylinder(0, 0, z0 - 1, 0, 0, 10, 5.0)
    body, _ = occ.cut(body, [(3, bore)])
    occ.synchronize()
    # size field: fine on the post and the lug neck, coarse on the disc
    f = gmsh.model.mesh.field
    fid = f.add("MathEval")  # base: 0.35 on the post and the lug neck, coarser on the disc
    d = f"Sqrt((x-{C[0]})^2+(y-{C[1]})^2)"
    f.setString(fid, "F", f"Min(1.4, 0.35 + 0.25*Max(0, {d}-5.5))")
    fg = f.add("MathEval")  # groove band (post bending) and the post root above the lug
    f.setString(fg, "F", f"{h} + 4*Max(0, Abs(z-1.95)-1.75) + 4*Max(0, {d}-{R + 0.25}) + 4*Max(0, {R - 1.65}-{d})")
    ff = f.add("MathEval")  # the lug's R1.5 fillet and the neck next to it, top half of the lug
    df = f"Sqrt((x-{fcx})^2+(y-{fcy})^2)"
    f.setString(ff, "F", f"{h} + 3*Max(0, {df}-2.7) + 3*Max(0, -1.5-z)")
    fr = f.add("MathEval")  # the root radius (r 4.0..4.0+rho at z 0.3..0.3+rho)
    f.setString(fr, "F", f"{max(rho / RFINE, 0.03)} + 2*Max(0, Sqrt(({d}-{R}-{rho / 2})^2+(z-0.3-{rho / 2})^2)-{rho})")
    fmin = f.add("Min")
    f.setNumbers(fmin, "FieldsList", [fid, fg, ff, fr])
    f.setAsBackgroundMesh(fmin)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    mesh = fe3d.tet10_from_gmsh(gmsh)
    gmsh.finalize()
    return mesh


def run(h: float, rho: float = 0.25):
    t0 = time.time()
    mesh = build(h, rho)
    X = mesh.nodes
    faces = fe.boundary_faces(mesh)
    xc = fe3d.face_centroids(mesh, faces)
    rel = xc[:, :2] - C
    dpost = np.hypot(rel[:, 0], rel[:, 1])
    th = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    R = GEOMS[POST]["R"]
    legs = [np.array(v) for v in GEOMS[POST]["legs"]]
    w_lo, w_hi = sorted(math.degrees(math.atan2(*(g - C)[::-1])) % 360 for g in legs)  # e.g. 196.8 and 335.4
    w_lo, w_hi = w_hi - 360.0, w_lo  # wrap runs CCW from the right leg (-24.6) round +y to the left leg (196.8)
    thw = np.where(th < w_lo, th + 360.0, th)
    in_wrap = (thw >= w_lo) & (thw <= w_hi)
    in_groove = (np.abs(xc[:, 2] - 2.1) < 1.5) & (dpost < R - 0.01) & (dpost > R - 1.6)
    load_faces = faces[in_wrap & in_groove]

    u_dir = (THROAT - C) / np.linalg.norm(THROAT - C)
    a_lo, a_hi = math.radians(w_lo), math.radians(w_hi)

    def traction(x):
        r = x[:, :2] - C
        d = np.hypot(r[:, 0], r[:, 1])
        th = np.arctan2(r[:, 1], r[:, 0])
        th = np.where(th < a_lo, th + 2 * np.pi, th)
        on = (th >= a_lo) & (th <= a_hi)
        # angle on the groove section about its centre (r 4.0, z 2.1), 0 = toward the post axis
        beta = np.arctan2(x[:, 2] - 2.1, R - d)
        w = np.clip(np.cos(beta), 0, None) * on
        er = r / d[:, None]
        t = np.zeros_like(x)
        t[:, 0], t[:, 1] = -er[:, 0] * w, -er[:, 1] * w
        return t

    f = fe3d.traction_load(mesh, load_faces, traction)
    F = np.array([f[0::3].sum(), f[1::3].sum(), f[2::3].sum()])
    scale = 1000.0 / float(F[:2] @ u_dir)
    f *= scale
    F *= scale
    fixed = np.where(np.hypot(X[:, 0], X[:, 1]) < 5.0 + 1e-3)[0]
    u, avg, elem, info = fe3d.solve(mesh, E_7075, NU, f, fixed)
    vm = fe.von_mises(avg)
    pr = fe.principal(avg)
    vm_e = fe.von_mises(elem).max(1)
    # regions (nodes)
    rr = X[:, :2] - C
    dn = np.hypot(rr[:, 0], rr[:, 1])
    z = X[:, 2]
    in_lug_poly = None
    reg = {
        "groove (post, z 0.6..3.6)": (dn < R + 0.05) & (z > 0.6) & (z < 3.6),
        "post root z 0.3..0.6 with the root radius": (dn < R + 0.05 + rho) & (z >= 0.28) & (z <= 0.6),
        "lug and pillar (z < 0.28), outside 0.3 mm of the fixed bore": (z < 0.28) & (np.hypot(X[:, 0], X[:, 1]) > 5.3),
    }
    out = {}
    for k, m in reg.items():
        i = np.where(m)[0]
        j = i[np.argmax(vm[i])]
        out[k] = dict(vm_per_kN=round(float(vm[j]), 2), at=[round(float(v), 3) for v in X[j]],
                      s1_per_kN=round(float(pr[i, 2].max()), 2), s3_per_kN=round(float(pr[i, 0].min()), 2))
    # groove peak position
    res = dict(h=h, post=POST, wrap_deg=[round(w_lo, 2), round(w_hi, 2)], root_radius=rho, z_bottom=Z_BOT, n_tet=mesh.info["n_tet"], n_node=mesh.info["n_node"], solver=info, secs=round(time.time() - t0, 1),
               load_resultant_per_kN=[round(float(v), 2) for v in F], u_dir=[round(float(v), 4) for v in u_dir],
               load_faces=int(len(load_faces)), regions=out,
               max_disp_um_per_kN=round(float(np.abs(u).max() * 1000), 2),
               max_vm_elem_unaveraged_per_kN=round(float(vm_e.max()), 1))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=float, nargs="+", default=[0.30, 0.20, 0.14])
    ap.add_argument("--rho", type=float, default=0.25)
    ap.add_argument("--rfine", type=float, default=3.0)
    ap.add_argument("--post", default="R4.0", choices=sorted(GEOMS))
    ap.add_argument("--zbot", type=float, default=-4.0, help="bottom of the lug and pillar, z_part")
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--out", default="cam_post_fe.json")
    a = ap.parse_args()
    global RFINE
    RFINE = a.rfine
    global Z_BOT, POST
    Z_BOT, POST = a.zbot, a.post
    runs = []
    for h in a.h:
        runs.append(run(h, a.rho))
        r = runs[-1]
        print(json.dumps({k: r[k] for k in ("h", "n_tet", "secs")}), flush=True)
        for k, v in r["regions"].items():
            print("   ", k, v, flush=True)
    for r in []:
        print(json.dumps({k: r[k] for k in ("h", "n_tet", "secs", "load_resultant_per_kN")}))
        for k, v in r["regions"].items():
            print("   ", k, v)
    fin = runs[-1]["regions"]
    cases = {}
    for name, tp in CASES.items():
        row = {}
        for k, v in fin.items():
            row[k] = round(v["vm_per_kN"] * tp / 1000, 1)
        cases[name] = dict(Tp_N=tp, vm_MPa=row)
    out = dict(task="AS-SIZE", what="cam D primary eye post R4.0 solid, 7075-T6, 3D TET10 FE", post=a.post,
               z_bottom=a.zbot, root_radius=a.rho, root_mesh=f"rho/{a.rfine}",
               provenance="loads simulated (BAL-04); geometry docs/strings/cam_post_band.json; model, BCs and "
                          "material assumed (E 71.7 GPa, nu 0.33, yield 503 MPa)",
               runs=runs, cases=cases, yield_MPa=SY_7075)
    if a.no_write:
        return
    (HERE / a.out).write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
