"""TENS-ROOT: 3D FE of the Tensioner (half model, +Y wing) under the cable load, per kN of cable tension.

Geometry: `geom.py` (the CAD export's Tensioner, cut at the mirror plane y -0.05; variants by mesh booleans). The
triangles go straight to gmsh as a discrete surface (classified at 40 deg, reparametrised, remeshed), then TET10
(straight-sided: curved faces are faceted at the local mesh size). 6061-T6 E 68.9 GPa, nu 0.33 (assumed; linear, so
the stress per kN is the same in 7075, E 71.7).

Supports (assumed, two variants for sensitivity):
- "clamp" (baseline): the rear block's outer side face (y 10.5, x < -224.5) fixed: the handle cheek pressed on it by
  the M4x30 through-bolt (x -226.4) and the riser's two M4 screws; plus the mirror plane (u_y = 0 at y -0.05).
- "bolts": only the M4x30 cross-hole wall (r < 2.3 about x -226.39, z 17.67) and the two riser M4 tapped-hole walls
  (r < 2.0 about x -241.6, y +-5.3) fixed, plus the mirror plane.

Load (per kN of cable, in-plane direction d = knob -> cam): as TENS-OPT (docs/tens_opt/wing_fe.py): the M6 shank
bears on the slot wall over the +d half within 3.6 mm of the knob axis; the cable's height (groove z 20.0) above the
wing mid-plane (15.45) is a couple through the knob flange (top face, R 3.2-7.5, +d side) and the washer (bottom
face, R 3.2-6.0, -d side). The root is > 10 mm from the knob: only the resultant matters there (Saint-Venant).

Mesh: a background size h_far (1.6) graded down to h_root in the root box (x -219.5..-196.5, y 9..22) and to h_ball
in balls around the peaks found at the previous level (local halving for the convergence table).

TENS-ROOT2 additions (backward compatible): a job may give "cases", a list of load cases on the same mesh, each
{name, knob, d, washer_r (6.0), flange_r (7.5), dist}: dist "cos" is the model above (pressure ~ cos about the knob
axis, constant along the radius); "stiff" is a rigid flange / washer tilting about the knob axis on the plate
(Winkler contact: pressure ~ the distance along d, so it gathers at the outer rim). The mesh is refined round every
knob of the cases. The "wing" region is the plate y >= 21 more than 4.5 mm from that case's knob.

    python docs/tens_root/root_fe.py <job.json>   (one job; results appended to the job's out file)
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "as_size"))

E_AL, NU = 68900.0, 0.33
Z_TOP, Z_BOT, Z_MID, Z_CABLE = 18.0, 12.9, 15.45, 20.0
ROOT_BOX = (-219.5, -196.5, 9.0, 22.0)


def peak_gb():
    """Peak working set of this process, GB (Windows; 0 elsewhere)."""
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                               "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                               "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        c = PMC()
        c.cb = ctypes.sizeof(PMC)
        k32, psapi = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
        if not psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb):
            return 0.0
        return round(c.PeakWorkingSetSize / 2**30, 2)
    except Exception:
        return 0.0


def make_solver(K, fixed, nodes):
    """K u = f with u[fixed] = 0: CG preconditioned by pyamg aggregation AMG (rigid-body modes, no prolongator
    smoothing: about 1/3 of the memory of smoothed aggregation on these meshes, same answer to 1e-9). Returns
    solve(f) -> u."""
    import pyamg
    import scipy.sparse.linalg as spla
    from px2_twin.sims.carriage_statics import fe_tet10 as fe
    free = np.ones(K.shape[0], bool)
    free[fixed] = False
    idx = np.where(free)[0]
    Kff = K[idx][:, idx].tocsr()
    ml = pyamg.smoothed_aggregation_solver(Kff, B=fe.rigid_body_modes(nodes)[idx], symmetry="hermitian",
                                           strength="symmetric", smooth=None, max_coarse=1000)
    M = ml.aspreconditioner(cycle="V")

    def solve(f):
        cnt = []
        x, it = spla.cg(Kff, f[idx], rtol=1e-10, M=M, maxiter=5000, callback=lambda xk: cnt.append(1))
        if it != 0:
            raise RuntimeError(f"CG did not converge (info {it})")
        u = np.zeros(K.shape[0])
        u[idx] = x
        r = Kff @ x - f[idx]
        return u, dict(solver="pyamg aggregation + CG", iters=len(cnt),
                       rel_residual_free=float(np.linalg.norm(r) / max(np.linalg.norm(f[idx]), 1e-30)))
    return solve


def clean_surface(V, F, snap=2e-3):
    """Collapse the boolean's float32 slivers (edges ~1e-4 mm) before gmsh: vertices closer than `snap` merged (grid
    rounding), faces left with a repeated vertex dropped, coincident opposite face pairs dropped. Kept only if every
    edge is still shared by exactly two faces (closed 2-manifold); otherwise the input is returned unchanged."""
    key = np.round(V / snap).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    V2, F2 = V[first], inv[F]
    F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 2] != F2[:, 0])]
    srt = np.sort(F2, axis=1)
    _, idx, cnt = np.unique(srt, axis=0, return_index=True, return_counts=True)
    F2 = F2[np.isin(np.arange(len(F2)), idx[cnt == 1]) | ~np.isin(np.arange(len(F2)), idx)]
    srt = np.sort(F2, axis=1)
    u, c = np.unique(srt, axis=0, return_counts=True)
    F2 = F2[np.isin(np.arange(len(F2)), np.unique(srt, axis=0, return_index=True)[1][c == 1])]
    E = np.sort(np.concatenate([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]]), axis=1)
    _, ec = np.unique(E, axis=0, return_counts=True)
    if not (ec == 2).all():
        print("clean_surface: not closed after snapping, input kept", flush=True)
        return V, F
    used = np.unique(F2)
    remap = -np.ones(len(V2), np.int64)
    remap[used] = np.arange(len(used))
    return V2[used], remap[F2]


# (simplify tolerance, vertex snap) tried in turn: gmsh's discrete-surface classification is fragile on boolean
# results; each pair moves the surface by at most ~0.02 mm (well under the 0.075 mm finest element)
CLEAN_TRIES = ((0.02, 0.002), (0.02, 0.01), (0.01, 0.005), (0.01, 0.002), (0.03, 0.005), (0.005, 0.002))


def mesh_from_manifold(m, **kw):
    import gmsh
    err = None
    for simplify, snap in CLEAN_TRIES:
        try:
            out = _mesh_once(m, simplify=simplify, snap=snap, **kw)
            # sliver guard: a boolean seam can leave micron-sized faces that gmsh keeps as near-zero-volume tets;
            # they make K near-singular and CG stalls (O4/O4w, 12-04). Such a mesh is rejected: next cleaning pair.
            P = out.nodes[out.tets[:, :4]]
            vol = np.einsum("ij,ij->i", np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), P[:, 3] - P[:, 0]) / 6
            h_min = min([kw.get("h_root", 0.6)] + [b[4] for b in kw.get("balls", ())])
            if vol.min() < 1e-3 * h_min ** 3 / 6:
                raise RuntimeError(f"sliver tet {vol.min():.2e} mm3 (h_min {h_min})")
            out.info["surface_clean"] = [simplify, snap]
            return out
        except Exception as e:  # gmsh classification / HXT failure: next cleaning pair
            err = e
            try:
                gmsh.finalize()
            except Exception:
                pass
    raise RuntimeError(f"meshing failed for every cleaning pair: {err}")


def _mesh_once(m, h_far=1.6, h_root=0.6, balls=(), h_bear=0.8, knob=None, grad=0.3, simplify=0.02, snap=0.002):
    import gmsh
    import fe3d
    m = m.set_tolerance(simplify).simplify(simplify)  # drop the CAD tessellation's degenerate slivers
    mesh = m.to_mesh()
    V, F = clean_surface(np.asarray(mesh.vert_properties, float)[:, :3], np.asarray(mesh.tri_verts, np.int64), snap)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("t")
    s = gmsh.model.addDiscreteEntity(2)
    gmsh.model.mesh.addNodes(2, s, list(range(1, len(V) + 1)), V.ravel().tolist())
    gmsh.model.mesh.addElementsByType(s, 2, [], (F + 1).ravel().tolist())
    gmsh.model.mesh.classifySurfaces(40 * math.pi / 180, True, True, math.pi)
    gmsh.model.mesh.createGeometry()
    surfs = [e[1] for e in gmsh.model.getEntities(2)]
    sl = gmsh.model.geo.addSurfaceLoop(surfs)
    gmsh.model.geo.addVolume([sl])
    gmsh.model.geo.synchronize()
    return _field_generate(h_far, h_root, balls, h_bear, knob, grad)


def _field_generate(h_far, h_root, balls, h_bear, knob, grad):
    """Size field (root box, knob, balls) on the current gmsh model, TET10 mesh; finalises gmsh."""
    import gmsh
    import fe3d
    f = gmsh.model.mesh.field
    x0, x1, y0, y1 = ROOT_BOX
    # distance to the root box (0 inside), graded
    dbox = f"Sqrt(Max(0,{x0}-x,x-({x1}))^2 + Max(0,{y0}-y,y-({y1}))^2)"
    expr = [f"Min({h_far}, {h_root} + {grad}*{dbox})"]
    knobs = [] if knob is None else ([knob] if np.isscalar(knob[0]) else knob)
    for kn in knobs:
        expr.append(f"Min({h_far}, {h_bear} + {grad}*Max(0, Sqrt((x-({kn[0]}))^2+(y-({kn[1]}))^2)-8))")
    for (bx, by, bz, br, bh) in balls:
        expr.append(f"Min({h_far}, {bh} + {grad}*Max(0, Sqrt((x-({bx}))^2+(y-({by}))^2+(z-({bz}))^2)-{br}))")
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
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)  # HXT
    gmsh.model.mesh.generate(3)
    out = fe3d.tet10_from_gmsh(gmsh)
    gmsh.finalize()
    return out


def mesh_occ(params, h_far=1.6, h_root=0.6, balls=(), h_bear=0.8, knob=None, grad=0.3):
    """Mesh the exact OCC half part of geom_occ (the redesigned root) with the same size field."""
    import gmsh
    import geom_occ
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("occ")
    geom_occ.build_occ(params)
    out = _field_generate(h_far, h_root, balls, h_bear, knob, grad)
    out.info["geometry_path"] = "occ"
    return out


def loads(mesh, faces, knob, d, washer_r=6.0, flange_r=7.5, dist="cos"):
    """Consistent nodal loads for 1 kN of cable along d (in-plane unit), bearing + height couple."""
    import fe3d
    X = mesh.nodes
    xc = fe3d.face_centroids(mesh, faces)
    P = X[faces[:, :3]]
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    K = np.asarray(knob, float)
    r = xc[:, :2] - K
    rk = np.hypot(r[:, 0], r[:, 1])
    d = np.asarray(d, float) / np.linalg.norm(d)
    # slot wall: near-vertical faces within 3.6 mm of the knob axis, whose outward normal points to the axis
    wall = (np.abs(nrm[:, 2]) < 0.2) & (rk < 3.6) & ((nrm[:, :2] * r).sum(1) < 0) & (xc[:, 2] > Z_BOT - 0.01) & (xc[:, 2] < Z_TOP + 0.01)
    selb = wall & (r @ d > 0.3)

    def tb(x):
        rr = x[:, :2] - K
        w = np.clip((rr @ d) / np.maximum(np.hypot(rr[:, 0], rr[:, 1]), 1e-9), 0, None)
        return w[:, None] * np.array([d[0], d[1], 0.0])[None, :]
    fb = fe3d.traction_load(mesh, faces[selb], tb)
    fb *= 1000.0 / float(fb.reshape(-1, 3)[:, :2].sum(0) @ d)
    top = (np.abs(xc[:, 2] - Z_TOP) < 0.02) & (nrm[:, 2] > 0.99) & (rk > 3.2) & (rk < flange_r) & (r @ d > 0)
    bot = (np.abs(xc[:, 2] - Z_BOT) < 0.02) & (nrm[:, 2] < -0.99) & (rk > 3.2) & (rk < washer_r) & (r @ d < 0)

    def tt(s):
        def fn(x):
            rr = x[:, :2] - K
            den = 1.0 if dist == "stiff" else np.maximum(np.hypot(rr[:, 0], rr[:, 1]), 1e-9)
            w = np.clip(s * (rr @ d) / den, 0, None)
            return np.stack([0 * w, 0 * w, -s * w], axis=1)
        return fn
    ft = fe3d.traction_load(mesh, faces[top], tt(1.0))
    fs = fe3d.traction_load(mesh, faces[bot], tt(-1.0))
    ft /= abs(ft[2::3].sum())
    fs /= abs(fs[2::3].sum())
    fc = ft + fs
    axis = np.array([-d[1], d[0], 0.0])
    M = np.cross(X - np.array([K[0], K[1], Z_MID]), fc.reshape(-1, 3)).sum(0)
    fc *= 1000.0 * (Z_CABLE - Z_MID) / float(M @ axis)
    f = fb + fc
    chk = dict(n_bear=int(selb.sum()), n_top=int(top.sum()), n_bot=int(bot.sum()),
               F=[round(float(v), 3) for v in f.reshape(-1, 3).sum(0)],
               M_about_cable_point=[round(float(v), 3) for v in
                                    np.cross(X - np.array([K[0], K[1], Z_CABLE]), f.reshape(-1, 3)).sum(0)])
    return f, chk


def supports(mesh, kind):
    X = mesh.nodes
    sym = np.where(X[:, 1] < -0.05 + 1e-4)[0]
    if kind == "clamp":
        fx = np.where((X[:, 1] > 10.5 - 0.02) & (X[:, 0] < -224.5) & (X[:, 1] < 10.6))[0]
    elif kind == "bolts":
        r1 = np.hypot(X[:, 0] + 226.387, X[:, 2] - 17.668)
        r2 = np.hypot(X[:, 0] + 241.6, X[:, 1] - 5.3)
        fx = np.where((r1 < 2.3) | ((r2 < 2.0) & (X[:, 2] > 13.4)))[0]
    elif kind == "block":  # the whole rear block fixed (upper bound on stiffness)
        fx = np.where(X[:, 0] < -224.5)[0]
    else:
        raise ValueError(kind)
    dofs = np.concatenate([3 * fx[:, None] + np.arange(3)[None, :], 3 * sym[:, None] + 1]
                          if False else [(3 * fx[:, None] + np.arange(3)[None, :]).ravel(), 3 * sym + 1])
    return np.unique(dofs), dict(n_fixed_nodes=int(len(fx)), n_sym_nodes=int(len(sym)))


REGIONS = {
    "root": lambda X, rk: (X[:, 0] > -219.5) & (X[:, 0] < -196.5) & (X[:, 1] > 9.0) & (X[:, 1] < 21.0) & (rk > 4.5),
    "wing": lambda X, rk: (X[:, 1] >= 21.0) & (rk > 4.5),
    "bearing zone": lambda X, rk: rk <= 4.5,
    "central plate and block": lambda X, rk: (X[:, 1] <= 9.0) | (X[:, 0] <= -219.5) | ((X[:, 0] >= -196.5) & (X[:, 1] < 21.0) & (rk > 4.5)),
}


def top_peaks(X, vm, mask, n=6, sep=1.5):
    """The n largest local peaks (nodal-averaged von Mises) at least `sep` mm apart."""
    i = np.where(mask)[0]
    i = i[np.argsort(-vm[i])]
    out = []
    for j in i:
        if all(np.linalg.norm(X[j] - X[k]) > sep for k in out):
            out.append(j)
            if len(out) == n:
                break
    return out


def run(job):
    import geom
    from px2_twin.sims.carriage_statics import fe_tet10 as fe
    t0 = time.time()
    cases = job.get("cases") or [dict(name=n, knob=job["knob"], d=d) for n, d in job["dirs"].items()]
    knobs = []
    for c in cases:
        if list(c["knob"]) not in knobs:
            knobs.append(list(c["knob"]))
    kw = dict(h_far=job.get("h_far", 1.6), h_root=job["h_root"], balls=[tuple(b) for b in job.get("balls", [])],
              knob=knobs, h_bear=job.get("h_bear", 0.8))
    if "step" in job["geometry"]:  # CAD-SYNC: the part as drawn, from its STEP export (sync_fe.py)
        import sync_fe
        mesh = sync_fe.mesh_step(job["geometry"]["step"], **kw)
    elif "occ" in job["geometry"]:
        mesh = mesh_occ(job["geometry"]["occ"], **kw)
    else:
        mesh = mesh_from_manifold(geom.build(job["geometry"]), **kw)
    mem = {"mesh": peak_gb()}
    X = mesh.nodes
    faces = fe.boundary_faces(mesh)
    K = fe.assemble_K(mesh, E_AL, NU, chunk=8000)
    mem["K"] = peak_gb()
    fixed, sinfo = supports(mesh, job.get("support", "clamp"))
    solve = make_solver(K, fixed, X)
    res = dict(job=job, n_tet=mesh.info["n_tet"], n_node=mesh.info["n_node"], surface_clean=mesh.info.get("surface_clean"),
               supports=sinfo, cases={})
    for cs in cases:
        name, d = cs["name"], cs["d"]
        rk = np.hypot(X[:, 0] - cs["knob"][0], X[:, 1] - cs["knob"][1])
        f, chk = loads(mesh, faces, cs["knob"], d, cs.get("washer_r", 6.0), cs.get("flange_r", 7.5),
                       cs.get("dist", "cos"))
        u, info = solve(f)
        mem[f"solve {name}"] = peak_gb()
        avg, _ = fe.nodal_stress(mesh, u, E_AL, NU)
        vm = fe.von_mises(avg)
        pr = fe.principal(avg)
        c = dict(load_check=chk, solver=info, max_disp_um=round(float(np.abs(u).max() * 1000), 2), regions={})
        for reg, fn in REGIONS.items():
            msk = fn(X, rk)
            pk = top_peaks(X, vm, msk)
            c["regions"][reg] = [dict(vm=round(float(vm[j]), 1), s1=round(float(pr[j, 2]), 1),
                                      s3=round(float(pr[j, 0]), 1), at=[round(float(v), 2) for v in X[j]])
                                 for j in pk]
        res["cases"][name] = c
        if job.get("dump"):
            np.save(Path(job["dump"]) / f"{job['tag']}_{name.replace(' ', '_')}.npy",
                    np.column_stack([X[: mesh.n_corner], vm[: mesh.n_corner]]).astype(np.float32))
    res["secs"] = round(time.time() - t0, 1)
    res["peak_mem_GB"] = peak_gb()
    res["mem_stages_GB"] = mem
    return res


if __name__ == "__main__":
    job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    r = run(job)
    with open(job["out"], "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(r) + "\n")
    for n, c in r["cases"].items():
        print(job["tag"], n, r["n_tet"], r["secs"], {k: v[0]["vm"] for k, v in c["regions"].items() if v},
              c["regions"]["root"][0]["at"] if c["regions"]["root"] else None, flush=True)
