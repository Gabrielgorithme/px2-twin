"""MID-BR: 3D TET10 submodel of MidPlateV2's front (x_B >= -36), driven by the coupled 2D model, with the groove.

    python docs/carriage/MID-BR/bridge_fe3d.py      # -> bridge_fe3d_metrics.json   (two mesh levels, < 3 GB)

Why: the 2D model (bridge_study.py) is a membrane. A groove cut 2.7 of 4.0 from the inner face leaves a 1.3 web on
one side of the mid-plane, so the in-plane force through it also bends it out of plane. This submodel gets that.

Model:
- Geometry: MidPlateV2 section at |y| 5.0 (prismatic in front of x -60, checked in geom.py), x_B >= X_CUT, extruded
  over |y| 3.5-7.5 on the layer levels 3.5 4.85 6.2 6.85 7.5 (TET10: two quadratic layers across the 1.3 web); in-plane size 0.40 and 0.30 mm in the bridge zone, window x_B -30..9.5, z_B 6..23.6 (memory rule). Groove:
  CAD-CARW's sweep removed over |y| 3.5-6.2, its outer sliver over 6.2-7.5 (elements by centroid).
- Boundary: on the cut face and on the two front screw holes, u_x and u_z from the coupled 2D solution
  (MidPlateV2 + OutPlateV2 tied at the front screws) and u_y = 0 (the front block is clamped in the FrontSpacer /
  FrontLock stack; the plate behind the cut is held in y by its neighbours: assumed).
- Load: the governing L1 point of bridge_study.py (front pin and rear pin far behind the cut, so the submodel is
  driven by displacements only), MidPlateV2 share given on the command line (default: the bound 1.0).
- Reported: peak averaged-nodal von Mises and max principal in the bridge zone, and the ratio to the 2D value at the
  same load (the "3D factor").
"""

from __future__ import annotations

import argparse
import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import shapely
from scipy.interpolate import LinearNDInterpolator
from shapely.geometry import box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import bridge_study as BS  # noqa: E402
import fe2d  # noqa: E402
import geom  # noqa: E402
from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402

OUT = HERE / "bridge_fe3d_metrics.json"
X_CUT = -30.0
SUB_BOX = (-30.0, 6.0, 9.5, 23.6)       # submodel window: every cut edge driven by the 2D field
LEVELS = [3.5, 4.85, 6.2, 6.85, 7.5]
E, NU = BS.E, BS.NU


def extrude_levels(P2, T2, zs):
    """fe_tet10.extrude with given level values (non-uniform layers)."""
    m = fe.extrude(P2, T2, 1.0, len(zs) - 1)
    nv = len(P2)
    zmap = np.asarray(zs, float)
    corner = m.nodes[: m.n_corner]
    k = np.rint(corner[:, 2] * (len(zs) - 1)).astype(int)
    corner[:, 2] = zmap[k]
    V = corner
    C = m.tets[:, :4]
    mids = m.tets[:, 4:]
    # recompute the mid-edge nodes from the moved corners
    E_ = np.vstack([np.sort(C[:, list(e)], axis=1) for e in fe._EDGES])
    uniq, inv = np.unique(E_, axis=0, return_inverse=True)
    inv = inv.reshape(6, -1).T
    nodes = np.vstack([V, 0.5 * (V[uniq[:, 0]] + V[uniq[:, 1]])])
    return fe.Mesh(nodes=nodes, tets=np.hstack([C, inv + len(V)]), n_corner=len(V), info=dict(n_vert2d=nv))


def size_fn(h0):
    zone = BS.bridge_zone().buffer(1.5)
    def f(xy):
        xy = np.atleast_2d(xy)
        d = np.asarray(shapely.distance(zone, shapely.points(xy[:, 0], xy[:, 1])))
        return np.minimum(h0 + 0.35 * d, 1.6)
    return f


def remove_groove(mesh, g):
    cen = mesh.nodes[mesh.tets[:, :4]].mean(1)
    inner = shapely.contains_xy(g["inner"], cen[:, 0], cen[:, 1]) & (cen[:, 2] < 6.2)
    outer = shapely.contains_xy(g["outer"], cen[:, 0], cen[:, 1]) & (cen[:, 2] > 6.2)
    drop = inner | outer
    tets = mesh.tets[~drop]
    used = np.unique(tets)
    remap = -np.ones(len(mesh.nodes), int)
    remap[used] = np.arange(len(used))
    return fe.Mesh(nodes=mesh.nodes[used], tets=remap[tets], n_corner=0, info=dict(removed=int(drop.sum())))


def solve_prescribed(K, nodes, pdofs, pvals, rtol=1e-9, mem_cap_GB=2.8):
    """K_ff u_f = -K_fp u_p by CG with a Jacobi preconditioner: only K is stored (pyamg's hierarchy and a direct
    factor both went over the 3 GB rule on this mesh). Stops if the process passes mem_cap_GB."""
    import psutil
    n = K.shape[0]
    free = np.ones(n, bool)
    free[pdofs] = False
    idx = np.where(free)[0]
    up = np.zeros(n)
    up[pdofs] = pvals
    rhs = -(K @ up)[idx]
    Kff = K[idx][:, idx].tocsr()
    dinv = 1.0 / Kff.diagonal()
    M = spla.LinearOperator(Kff.shape, matvec=lambda v: dinv * v)
    it = [0]
    proc = psutil.Process()

    def cb(xk):
        it[0] += 1
        if it[0] % 500 == 0 and proc.memory_info().rss / 1e9 > mem_cap_GB:
            raise MemoryError("over the memory cap")
    x, info = spla.cg(Kff, rhs, rtol=rtol, M=M, maxiter=60000, callback=cb)
    if info != 0:
        raise RuntimeError(f"CG did not converge ({info}, {it[0]} iterations)")
    u = up.copy()
    u[idx] = x
    del Kff
    return u, it[0]


def two_d_field(share, groove, h0_2d=0.2, string_x=None):
    """Coupled 2D solution at the governing L1 point (or at string_x). Returns (interp(x,z)->(ux,uz), 2D bridge
    peak, the load row)."""
    geo, plate, cx = geom.load_all()
    g = geom.groove_polys(geo, plate, cx)
    so, no, to, tout = BS.build_out(geo, h0_2d)
    Ko = fe2d.assemble(no, to, tout, E, NU)
    dom, nodes, tris, t = BS.build(geo, g if groove else None, h0_2d)
    Km = fe2d.assemble(nodes, tris, t, E, NU)
    nm = len(nodes)
    ndof = 2 * (nm + len(no))
    K = sp.block_diag([Km, Ko]).tocsr() + BS.tie_matrix(nodes, no, nm, ndof)
    rh_m = BS.hole_nodes(nodes, BS.REAR_HOLES)
    rh_o = BS.hole_nodes(no, BS.REAR_HOLES) + nm
    sol = fe2d.Solver(K, np.concatenate([2 * rh_m, 2 * rh_m + 1, 2 * rh_o, 2 * rh_o + 1]))
    loads = BS.stroke_loads(1.0)
    zone = BS.bridge_zone()
    tn = np.zeros(nm)
    np.maximum.at(tn, tris.ravel(), np.repeat(t, 6))
    in_zone = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1]) & (tn > 0.5)
    best = None
    for p in loads:
        if string_x is not None and abs(p["string_x_B"] - string_x) > 0.05:
            continue
        f = np.zeros(ndof)
        f[:2 * nm] = share * (BS.flank_load(nodes, tris, p["xF"], BS.Z_FLANK[p["flank_front"]], p["f_front"])
                              + BS.flank_load(nodes, tris, p["xR"], BS.Z_FLANK[p["flank_rear"]], p["f_rear"]))
        f[2 * nm:] = (1 - share) * (BS.flank_load(no, to, p["xF"], BS.Z_FLANK[p["flank_front"]], p["f_front"])
                                    + BS.flank_load(no, to, p["xR"], BS.Z_FLANK[p["flank_rear"]], p["f_rear"]))
        u = sol.solve(f)
        pk = BS.peak(nodes, fe2d.stresses(nodes, tris, u[:2 * nm], E, NU), in_zone)
        if best is None or pk["vm_MPa"] > best[1]["vm_MPa"]:
            best = (u[:2 * nm].copy(), pk, p)
    sol.free()
    u, pk, p = best
    ip = LinearNDInterpolator(nodes, u.reshape(-1, 2))
    return ip, pk, p, g, geo


def run_level(ip, g, geo, h0, split, grooved):
    sec = geom.front_section(geo, 5.0, X_CUT).intersection(box(*SUB_BOX))
    if hasattr(sec, "geoms"):
        sec = max(sec.geoms, key=lambda q: q.area)
    P2, T2 = fe.mesh2d(sec, size_fn(h0))
    zs = LEVELS if not split else sorted(set(LEVELS + [0.5 * (a + b) for a, b in zip(LEVELS[:-1], LEVELS[1:])]))
    mesh = extrude_levels(P2, T2, zs)
    if grooved:
        mesh = remove_groove(mesh, g)
    nodes = mesh.nodes
    if 3 * len(nodes) > 600000:
        raise RuntimeError(f"{3 * len(nodes)} dof: over the memory budget (3 GB rule), coarsen")
    print("dof", 3 * len(nodes), flush=True)
    K = fe.assemble_K(mesh, E, NU)
    x0, z0, x1, z1 = SUB_BOX
    on_cut = ((np.abs(nodes[:, 0] - x0) < 1e-6) | (np.abs(nodes[:, 1] - z0) < 1e-6) | (np.abs(nodes[:, 0] - x1) < 1e-6))
    on_hole = np.zeros(len(nodes), bool)
    # the front screw holes lie outside the window (x > 9.5): the window's front edge carries the tie
    bc = np.where(on_cut | on_hole)[0]
    uv = ip(nodes[bc, 0], nodes[bc, 1])
    if np.isnan(uv).any():
        raise RuntimeError("2D field not defined at some boundary nodes")
    pd = np.concatenate([3 * bc, 3 * bc + 1, 3 * bc + 2])
    pv = np.concatenate([uv[:, 0], uv[:, 1], np.zeros(len(bc))])
    t0 = time.time()
    u, its = solve_prescribed(K, nodes, pd, pv)
    savg, _ = fe.nodal_stress(mesh, u, E, NU)
    vm = fe.von_mises(savg)
    p1 = fe.principal(savg)[:, 2]
    zone = BS.bridge_zone()
    inz = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1])
    k = int(np.argmax(np.where(inz, vm, -1)))
    k1 = int(np.argmax(np.where(inz, p1, -1e9)))
    import psutil
    out = dict(n_tets=int(len(mesh.tets)), n_dof=int(3 * len(nodes)), layers=len(zs) - 1, cg_iters=its,
               solve_s=round(time.time() - t0, 1), vm_peak_MPa=round(float(vm[k]), 1),
               vm_at_x_z_absy=[round(float(v), 2) for v in nodes[k]], p1_peak_MPa=round(float(p1[k1]), 1),
               p1_at=[round(float(v), 2) for v in nodes[k1]], rss_GB=round(psutil.Process().memory_info().rss / 1e9, 2))
    del K, u, savg, mesh
    gc.collect()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--share", type=float, default=1.0)
    ap.add_argument("--only", choices=["as drawn", "groove 66.1"], default=None)
    a = ap.parse_args(argv)
    res = {"task": "MID-BR", "doc": __doc__.split("\n\n")[2], "share_MidPlateV2": a.share, "cases": {}}
    for gname, grooved in (("groove 66.1", True), ("as drawn", False)):
        if a.only and gname != a.only:
            continue
        ip, pk2, p, g, geo = two_d_field(a.share, grooved)
        case = {"load_point": dict(string_x_B=round(p["string_x_B"], 2), F_E40_N=round(p["F_N"], 1),
                                   N1_N=round(p["N1_N"], 1), N2_N=round(p["N2_N"], 1)),
                "2D_bridge_vm_MPa": round(pk2["vm_MPa"], 1), "2D_bridge_p1_MPa": round(pk2["p1_MPa"], 1),
                "2D_at": pk2["at_vm"], "levels": {}}
        for lvl, (h0, split) in {"coarse (h 0.40, 4 layers)": (0.40, False), "fine (h 0.30, 4 layers)": (0.30, False)}.items():
            case["levels"][lvl] = run_level(ip, g, geo, h0, split, grooved)
            print(gname, lvl, case["levels"][lvl], flush=True)
        f = case["levels"]["fine (h 0.30, 4 layers)"]
        c = case["levels"]["coarse (h 0.40, 4 layers)"]
        case["mesh_change_pct"] = round(100 * (f["vm_peak_MPa"] / c["vm_peak_MPa"] - 1), 1)
        case["factor_3D_over_2D_vm"] = round(f["vm_peak_MPa"] / pk2["vm_MPa"], 3)
        case["factor_3D_over_2D_p1"] = round(f["p1_peak_MPa"] / pk2["p1_MPa"], 3)
        res["cases"][gname] = case
    res["labels"] = {"stress": "simulated (linear-elastic TET10 submodel)", "boundary": "simulated 2D field, assumed y "
                     "restraint", "loads": "simulated (twin carriage statics, E 40 scaled, assumed share)"}
    res["peak_memory"] = fe2d.peak_memory_GB()
    out = OUT if not a.only else OUT.with_name(OUT.stem + "_" + a.only.split()[0] + ".json")
    out.write_text(json.dumps(res, indent=1), encoding="utf-8", newline=chr(10))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
