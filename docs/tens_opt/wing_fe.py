"""TENS-OPT follow-up: 3D FE of one Tensioner wing (+Y) under the cable load, to compare wing outlines.

Model (assumed): the wing plate, z 12.9-18.0, plan outline from `wing_geom.py` with the knob slot through it, fused
to the joggle that carries it into the central block: the CAD section of the Tensioner at x -205 (S-bend to the
central block, z 17.9-23), cut at y 7.0 and extruded along x over the joggle span x -216.54 .. -199.5 (where the
central block stands above the wing in the CAD). The cut face y 7.0 is fixed. A 2 mm 45-degree plan blend is added where
the joggle's front end meets the wing's inner edge (the CAD blends it). Plate chamfers (1.0 x 45) are not modelled.
6061-T6, E 68.9 GPa, nu 0.33 (assumed handbook values).

Load (1 kN of cable, direction d in plane = knob -> cam at the pose): the M6 shank bears on the slot wall over the
half facing d within 3.6 mm of the knob axis (traction along d, weighted by the contact cosine), and the cable's
4.55 mm height above the wing mid-plane (groove z 20.0, mid-plane 15.45) is applied as a couple: the knob flange
presses the top face (R 3.2-7.5) on the +d side and the washer presses the bottom face (R 3.2-6.0) on the -d side,
cosine-weighted, net zero force, moment 4.55 kN mm about z x d.

Reported per kN: the largest nodal-averaged von Mises in the wing (more than 4.5 mm from the knob axis: the bearing
zone is AS-SIZE's slot-end bearing check), in the root (joggle and wing within 4 mm of the joggle, y < 21), and in
the bearing zone (information). Fixed face: points within 1.0 mm of it are left out.

Uses the repo's TET10 solver through docs/as_size/fe3d.py (gmsh OpenCASCADE geometry).

    python docs/tens_opt/wing_fe.py [h]   -> docs/tens_opt/wing_fe.json
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "as_size"))

E_6061, NU = 68900.0, 0.33
Z_BOT, Z_TOP, Z_MID, Z_CABLE = 12.9, 18.0, 15.45, 20.0
Y_FIX = 7.0
X_JOG = (-216.54, -199.5)


def build(outline, slot, profile, h, h_fine, knob, fill_y=None):
    """outline, slot: shapely polygons (plan); profile: shapely polygon in (y, z) of the joggle."""
    import gmsh
    from shapely.geometry import Polygon, box
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ

    def loop_from(coords):
        pts = [occ.addPoint(x, y, Z_BOT) for x, y in coords]
        ll = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
        return occ.addCurveLoop(ll)

    # wing plate: the outline above the joggle (y >= 18.0 over the joggle span, where the joggle profile takes over);
    # plate and joggle touch on shared faces (no overlap), and occ.fragment makes the mesh conformal there
    x0, x1 = X_JOG
    # plan blend (2 mm at 45 deg) where the joggle's front end meets the wing's inner edge: the CAD blends it; a
    # tangent arc here meets the joggle volume tangentially and gmsh makes degenerate elements
    if fill_y is None:
        blob = Polygon([(x1, 17.2), (x1, 15.03), (x1 + 2.0, 17.03), (x1 + 2.0, 17.2)])
        plate = outline.union(blob)
    else:  # the filled joggle's front face meets the wing's inner edge square (no plan blend: the blend made
        plate = outline  # zero-volume slivers against the fill at the joggle's front end; that corner is left out)
    plate = plate.difference(Polygon([(x0 - 1, 0), (x1, 0), (x1, 18.0), (x0 - 1, 18.0)])).buffer(0)
    if plate.geom_type != "Polygon":
        plate = max(plate.geoms, key=lambda g: g.area)
    ext = list(plate.exterior.coords)[:-1]
    hol = list(slot.exterior.coords)[:-1]
    sf = occ.addPlaneSurface([loop_from(ext), loop_from(hol)])
    wing = [d for d in occ.extrude([(2, sf)], 0, 0, Z_TOP - Z_BOT) if d[0] == 3]
    # joggle: (y, z) profile extruded along x; with fill_y, the underside of the S is filled (the wing's bottom face
    # carried inward to y = fill_y under the central block: the proposed solid root). fill_y is snapped to the
    # nearest vertex of the S underside, so the fill's inner face meets it without a sub-0.1 mm edge
    if fill_y is not None:
        under = [(y, z) for y, z in profile.exterior.coords if z < 17.95 and y > Y_FIX + 0.5 and z > Z_BOT + 0.5]
        yv, zv = min(under, key=lambda q: abs(q[0] - fill_y))
        prof = profile.union(Polygon([(yv, Z_BOT), (18.0, Z_BOT), (18.0, 18.0), (yv, zv)])).buffer(0)
        profile = (prof if prof.geom_type == "Polygon" else max(prof.geoms, key=lambda g: g.area)).simplify(0.01)
    pc = list(profile.exterior.coords)[:-1]
    pts = [occ.addPoint(X_JOG[0], y, z) for y, z in pc]
    ll = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
    sj = occ.addPlaneSurface([occ.addCurveLoop(ll)])
    jog = [d for d in occ.extrude([(2, sj)], X_JOG[1] - X_JOG[0], 0, 0) if d[0] == 3]
    body, _ = occ.fragment(wing, jog)  # conformal shared faces (fuse left two unglued volumes)
    occ.removeAllDuplicates()
    occ.synchronize()
    f = gmsh.model.mesh.field
    kx, ky = knob
    fid = f.add("MathEval")
    f.setString(fid, "F", f"Min({h}, {h_fine} + 0.25*Max(0, y-21.5) + 0.0*x)")
    fk = f.add("MathEval")
    f.setString(fk, "F", f"{h_fine} + 0.25*Max(0, Sqrt((x-({kx}))^2+(y-({ky}))^2)-9.0)")
    fm = f.add("Min")
    f.setNumbers(fm, "FieldsList", [fid, fk])
    f.setAsBackgroundMesh(fm)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.model.mesh.generate(3)
    mesh = _tet10_all_volumes(gmsh)
    gmsh.finalize()
    return mesh


def _tet10_all_volumes(gmsh):
    """fe3d.tet10_from_gmsh, but over every volume (OCC's fuse leaves the wing and the joggle as two volumes glued
    on a shared face, so the mesh is conformal but comes in two element blocks)."""
    from px2_twin.sims.carriage_statics import fe_tet10 as fe
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz = xyz.reshape(-1, 3)
    pos = {int(t): i for i, t in enumerate(tags)}
    blocks = []
    for _, vt in gmsh.model.getEntities(3):
        etypes, _, enodes = gmsh.model.mesh.getElements(3, vt)
        for et, en in zip(etypes, enodes):
            if et == 4:
                blocks.append(np.array([pos[int(t)] for t in en], dtype=np.int64).reshape(-1, 4))
    C = np.vstack(blocks)
    used = np.unique(C)
    remap = -np.ones(len(xyz), dtype=np.int64)
    remap[used] = np.arange(len(used))
    V = xyz[used]
    C = remap[C]
    x = V[C]
    vol = np.einsum("ij,ij->i", np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), x[:, 3] - x[:, 0])
    neg = vol < 0
    C[neg, 1], C[neg, 2] = C[neg, 2].copy(), C[neg, 1].copy()
    E = np.vstack([np.sort(C[:, list(e)], axis=1) for e in fe._EDGES])
    uniq, inv = np.unique(E, axis=0, return_inverse=True)
    inv = inv.reshape(6, -1).T
    mids = 0.5 * (V[uniq[:, 0]] + V[uniq[:, 1]])
    nodes = np.vstack([V, mids])
    return fe.Mesh(nodes=nodes, tets=np.hstack([C, inv + len(V)]), n_corner=len(V),
                   info=dict(n_tet=int(len(C)), n_node=int(len(nodes))))


def _solve_indefinite(K, f, fixed_dofs):
    """Fallback for the filled-root meshes: gmsh leaves a few near-zero-volume slivers where the fill, the plan blend
    and the plate meet at the joggle's front end (x -199.5, y 18), PARDISO's SPD factorisation stops on a zero pivot
    there, and the symmetric-indefinite factorisation solves it (residual reported). The slivers sit inside the
    'joggle front corner' region, which is left out of every reported stress."""
    import pypardiso
    import scipy.sparse as sp
    ndof = K.shape[0]
    keep = np.ones(ndof)
    keep[fixed_dofs] = 0.0
    Dk = sp.diags(keep)
    A = (Dk @ K @ Dk + sp.diags(1.0 - keep)).tocsr()
    b = f * keep
    s = pypardiso.PyPardisoSolver(mtype=-2)
    U = sp.triu(A, format="csr")
    U.sort_indices()
    u = s.solve(U, b)
    neg = int(s.get_iparm(23))
    s.free_memory(everything=True)
    res = float(np.linalg.norm(A @ u - b) / max(np.linalg.norm(b), 1e-30))
    return u, {"solver": "mkl-pardiso (symmetric indefinite)", "rel_residual_free": res, "negative_pivots": neg}


def run_case(args):
    """args: (label, outline_wkt, slot_wkt, knob, dirs {name: (dx, dy)}, h, h_fine)"""
    from shapely import wkt
    import fe3d
    from px2_twin.sims.carriage_statics import fe_tet10 as fe
    import wing_geom as W
    label, o_wkt, s_wkt, knob, dirs, h, h_fine = args[:7]
    parts = args[7] if len(args) > 7 and args[7] else ("bearing", "couple")
    fill_y = args[8] if len(args) > 8 else None
    t0 = time.time()
    outline, slot = wkt.loads(o_wkt), wkt.loads(s_wkt)
    mesh = build(outline, slot, W.joggle_profile(Y_FIX), h, h_fine, knob, fill_y)
    X = mesh.nodes
    faces = fe.boundary_faces(mesh)
    xc = fe3d.face_centroids(mesh, faces)
    P = X[faces[:, :3]]
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    # outward normals: flip those pointing into the solid (test a point slightly along the normal)
    from shapely.geometry import Point
    K = np.array(knob)
    rk = np.hypot(xc[:, 0] - K[0], xc[:, 1] - K[1])
    on_slot = np.array([slot.exterior.distance(Point(p[0], p[1])) < 0.05 for p in xc]) & (np.abs(nrm[:, 2]) < 0.2)
    # slot wall faces: outward normal points into the hole
    for i in np.where(on_slot)[0]:
        q = xc[i, :2] + 0.2 * nrm[i, :2]
        if not slot.contains(Point(q[0], q[1])):
            nrm[i] = -nrm[i]
    top = (np.abs(xc[:, 2] - Z_TOP) < 1e-3) & (np.abs(nrm[:, 2]) > 0.99)
    bot = (np.abs(xc[:, 2] - Z_BOT) < 1e-3) & (np.abs(nrm[:, 2]) > 0.99)
    fixed = np.where(X[:, 1] < Y_FIX + 1e-6)[0]
    K_ = fe.assemble_K(mesh, E_6061, NU)
    vm_dn = np.hypot(X[:, 0] - K[0], X[:, 1] - K[1])
    out = {}
    Mpre = None  # AMG-preconditioned CG (pyamg), built once per mesh; Pardiso needs more memory than this PC has free
    for name, d in dirs.items():
        d = np.array(d, float)
        d /= np.linalg.norm(d)
        # bearing: wall faces within 3.6 of the axis, on the +d side, traction along d
        selb = on_slot & (rk < 3.6) & ((xc[:, :2] - K) @ d > 0.3)

        def tb(x, d=d):
            r = x[:, :2] - K
            w = np.clip((r @ d) / np.maximum(np.hypot(r[:, 0], r[:, 1]), 1e-9), 0, None)
            return w[:, None] * np.array([d[0], d[1], 0.0])[None, :]
        fb = fe3d.traction_load(mesh, faces[selb], tb)
        Fb = np.array([fb[0::3].sum(), fb[1::3].sum()])
        fb *= 1000.0 / float(Fb @ d)
        # couple: top +d side pushed down, bottom -d side pushed up, cosine weighted
        selt = top & (rk > 3.2) & (rk < 7.5) & ((xc[:, :2] - K) @ d > 0)
        sels = bot & (rk > 3.2) & (rk < 6.0) & ((xc[:, :2] - K) @ d < 0)

        def tt(x, d=d, s=1.0):
            r = x[:, :2] - K
            w = np.clip(s * (r @ d) / np.maximum(np.hypot(r[:, 0], r[:, 1]), 1e-9), 0, None)
            return np.stack([0 * w, 0 * w, -s * w], axis=1)
        ft = fe3d.traction_load(mesh, faces[selt], lambda x: tt(x, s=1.0))
        fs = fe3d.traction_load(mesh, faces[sels], lambda x: tt(x, s=-1.0))
        ft /= abs(ft[2::3].sum())
        fs /= abs(fs[2::3].sum())
        fc = ft + fs
        axis = np.array([-d[1], d[0], 0.0])  # z x d
        Fz = fc.reshape(-1, 3)
        M = np.cross(X - np.array([K[0], K[1], Z_MID]), Fz).sum(0)
        fc *= 1000.0 * (Z_CABLE - Z_MID) / float(M @ axis)
        f = (fb if "bearing" in parts else 0 * fb) + (fc if "couple" in parts else 0 * fc)
        fixed_dofs = (3 * fixed[:, None] + np.arange(3)[None, :]).ravel()
        if fill_y is None:
            u, info, Mpre = fe.solve_identity(K_, f, fixed_dofs, mesh.nodes, M=Mpre, direct_max_dofs=0)
        else:  # PARDISO SPD refuses the filled-root meshes (zero pivot, error -4): see _solve_indefinite
            u, info = _solve_indefinite(K_, f, fixed_dofs)
        avg, elem = fe.nodal_stress(mesh, u, E_6061, NU)
        vm = fe.von_mises(avg)
        pr = fe.principal(avg)
        keep = X[:, 1] > Y_FIX + 1.0
        corner = (np.abs(X[:, 0] - X_JOG[1]) < 2.5) & (X[:, 1] < 18.5)  # joggle front end: a cusp in this model
        regs = {"wing (> 4.5 mm from the knob axis, y >= 21)": keep & (vm_dn > 4.5) & (X[:, 1] >= 21.0),
                "root: joggle and wing y < 21 (front corner left out)": keep & (X[:, 1] < 21.0) & ~corner & (vm_dn > 4.5),
                "bearing zone (< 4.5 mm from the knob axis)": vm_dn <= 4.5,
                "joggle front corner (modelling cusp, information only)": corner}
        res = {}
        for k, m in regs.items():
            i = np.where(m)[0]
            j = i[np.argmax(vm[i])]
            res[k] = dict(vm_per_kN=round(float(vm[j]), 2), at=[round(float(v), 2) for v in X[j]],
                          s1_per_kN=round(float(pr[i, 2].max()), 2))
        if os.environ.get("WING_FE_DUMP"):  # field dump for diagnosis (scratch only)
            np.save(Path(os.environ["WING_FE_DUMP"]) / f"{label[:12]}_{name}.npy".replace(" ", "_").replace(",", ""),
                    np.column_stack([X, vm]))
        res["solver"] = info.get("solver")
        res["solver_info"] = {k: v for k, v in info.items() if k != "solver"}
        res["max_disp_um_per_kN"] = round(float(np.abs(u).max() * 1000), 2)
        res["dir"] = [round(float(v), 4) for v in d]
        res["applied_check"] = dict(F_along_d=round(float((f.reshape(-1, 3)[:, :2].sum(0)) @ d), 2),
                                    Fz=round(float(f[2::3].sum()), 4))
        out[name] = res
    return dict(label=label, knob=list(knob), h=h, h_fine=h_fine, parts=list(parts), fill_y=fill_y, n_tet=mesh.info["n_tet"], secs=round(time.time() - t0, 1),
                cases=out)


def main():
    """One case at a time (memory: this PC is shared and short of it); each result is appended to
    wing_fe.jsonl as it finishes, then gathered into wing_fe.json."""
    import wing_geom as W
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    h_fine = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
    jobs = W.fe_jobs(h, h_fine)
    tag = "" if (h, h_fine) == (1.0, 0.45) else f"_h{h_fine:g}"
    part = HERE / f"wing_fe{tag}.jsonl"
    done = {}
    if part.exists():
        for line in part.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done[(r["label"], r["fill_y"])] = r
    res = []
    for j in jobs:
        key = (j[0], j[8])
        r = done.get(key) or run_case(j)
        if key not in done:
            with part.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(r) + "\n")
        res.append(r)
        print(r["label"], "root filled to y %s" % r["fill_y"] if r["fill_y"] else "root as drawn", r["knob"], r["n_tet"],
              r["secs"], flush=True)
        for n, c in r["cases"].items():
            print("   ", n, {k[:16]: v["vm_per_kN"] for k, v in c.items() if isinstance(v, dict) and "vm_per_kN" in v},
                  flush=True)
    (HERE / f"wing_fe{tag}.json").write_text(json.dumps(dict(note=__doc__.split("\n\n")[1], runs=res), indent=1) + "\n",
                                            encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
