"""CAD-STOW Round 3: verified coupled 2D (two-density h0=0.35 & h0=0.20) and 3D TET10 submodel FE
on the EXACT as-drawn SliderBody_MidPlateV2 geometry (Cut-MidPocket, Cut-StowGroove, Cut-StowStep1, Cut-StowStep2).

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/cad/CAD-STOW/bridge_fe_verify.py

Outputs: docs/cad/CAD-STOW/bridge_fe_verify.json
Memory-safe: < 2.5 GB RAM, 1 process, arrays freed between cases.
Labels: stresses 'simulated', stroke loads 'simulated' (twin carriage statics E40),
        handling/stowing/overload magnitudes and allowables 'assumed' (per MID-BR).
"""
from __future__ import annotations

import gc
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import psutil
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import shapely
from scipy.interpolate import LinearNDInterpolator
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "MID-BR"))
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "CAR-W"))
sys.path.insert(0, str(HERE))

import bridge_stow_cases as BSC  # noqa: E402
import bridge_study as BS  # noqa: E402
import car_w_study as S  # noqa: E402
import fe2d  # noqa: E402
import geom  # noqa: E402
import stow_steps as SS  # noqa: E402
from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402
from px2_twin.sims.carriage_statics.plate_notch_fe import YIELD, fatigue_7075  # noqa: E402

OUT = HERE / "bridge_fe_verify.json"

# Exact CAD sketch segments from SliderBody_MidPlateV2.SLDPRT (Frame B, mm)
STOW_STEP1_SEGS = [
    ("L", (-12.7299, 23.6), (-10.9543, 22.7531)),
    ("A", (-23.55969, -3.67457), 29.27999, (-10.9543, 22.7531), (0.37964, 13.18444), -1),
    ("L", (0.37964, 13.18444), (1.80064, 11.16664)),
    ("A", (2.69996, 11.80014), 1.10005, (1.80064, 11.16664), (3.7713, 12.0498), 1),
    ("L", (3.7713, 12.0498), (3.2, 14.5)),
    ("L", (3.2, 14.5), (-6.0, 23.6)),
    ("L", (-6.0, 23.6), (-12.7299, 23.6)),
]
STOW_STEP2_SEGS = [
    ("L", (-11.4227, 23.6), (-9.35541, 22.4996)),
    ("A", (-23.55971, -3.67459), 29.78003, (-9.35541, 22.4996), (0.82249, 13.4239), -1),
    ("L", (0.82249, 13.4239), (1.86853, 11.844)),
    ("A", (2.84, 12.36), 1.1, (1.86853, 11.844), (3.78453, 12.92377), 1),
    ("L", (3.78453, 12.92377), (3.0, 15.0)),
    ("L", (3.0, 15.0), (-6.0, 23.6)),
    ("L", (-6.0, 23.6), (-11.4227, 23.6)),
]

# MID-BR load magnitudes and allowables
SY_7075 = YIELD["7075-T6"]["Sy_B209_plate_min"]  # 455.0 MPa
NOTCH = 1.3
OVERLOAD = 600.0 / 517.0
L3_PER_SIDE_N = 2.6 * 9.81 * 2.0 / 2.0  # 25.493 N
STOW_NORMAL_N = 20.0
STOW_ABUSE_N = 100.0
# Lever share across 1.10/0.75 mm web (MidPlateV2 outer web centroid ~6.85) and OutPlateV2 (11.5)
SHARE_LEVER_STOW = (11.5 - 9.05) / (11.5 - 6.85)


def load_as_drawn_polys():
    pk = SS.exact_cad_midpocket()
    sc = json.loads((HERE / "stow_contours.json").read_text(encoding="utf-8"))
    gg = sc["groove"]["geometry"]
    a_fin = math.radians(gg["fin_line_deg"])
    uf = np.array([math.sin(a_fin), math.cos(a_fin)])
    p_f17 = np.array([-15.2097, 0.0]) + 17.0 * uf
    a_h0 = math.atan2(gg["hump_in_slot"][0] + 15.2097, gg["hump_in_slot"][1])
    p_s17 = np.array([-15.2097, 0.0]) + 17.0 * np.array([math.sin(a_h0 + math.radians(1.0)), math.cos(a_h0 + math.radians(1.0))])
    gv = SS.chain_poly([
        ("L", p_f17, gg["nose_in_slot"]),
        ("A", gg["nose_centre"], gg["nose_r"], gg["nose_in_slot"], gg["tail_touch"], 1),
        ("A", gg["tail_centre"], gg["tail_r"], gg["tail_touch"], gg["tail_at_z23"], 1),
        ("L", gg["tail_at_z23"], [gg["tail_at_z23"][0], 23.6]),
        ("L", [gg["tail_at_z23"][0], 23.6], [-7.6, 23.6]),
        ("L", [-7.6, 23.6], [3.2, 15.5]),
        ("L", [3.2, 15.5], gg["hump_in_bowl"]),
        ("A", gg["hump_centre"], gg["hump_r"], gg["hump_in_bowl"], gg["hump_in_slot"], 1),
        ("L", gg["hump_in_slot"], p_s17),
        ("A", [-15.2097, 0.0], 17.0, p_s17, p_f17, 1),
    ])
    step1 = SS.chain_poly(STOW_STEP1_SEGS)
    step2 = SS.chain_poly(STOW_STEP2_SEGS)
    return pk, gv, step1, step2


def build_mid_true_domain(geo, pk, gv, step1, step2, h0):
    """Mesh the TRUE as-drawn MidPlateV2 2D domain (dom_base - pk) so no t=0.004 void triangles
    exist inside Cut-MidPocket."""
    secs = [S.xz_section(geo["SliderBody_MidPlateV2#1"], 0.5 * (a + b)) for a, b in BS.LAYERS]
    dom = unary_union(secs).buffer(0)
    if hasattr(dom, "geoms"):
        dom = max(dom.geoms, key=lambda g: g.area)
    dom_new = dom.difference(pk).buffer(0)
    if hasattr(dom_new, "geoms"):
        dom_new = max(dom_new.geoms, key=lambda g: g.area)
    P2, T2 = fe.mesh2d(dom_new, BS.size_fn(h0))
    nodes, tris = fe2d.lst_mesh(P2, T2)
    cen = nodes[tris[:, :3]].mean(1)
    sec_in = S.xz_section(geo["SliderBody_MidPlateV2#1"], 5.0).difference(pk)
    sec_out = S.xz_section(geo["SliderBody_MidPlateV2#1"], 7.0).difference(pk)
    layers = [
        (sec_in.difference(gv), 2.70),      # |y| 3.50..6.20
        (sec_out.difference(step1), 0.20),  # |y| 6.20..6.40
        (sec_out.difference(step2), 0.35),  # |y| 6.40..6.75
        (sec_out, 0.75),                    # |y| 6.75..7.50
    ]
    t = np.maximum(fe2d.thickness_field(cen, layers), 1e-3 * 4.0)
    return dom_new, nodes, tris, t


def run_2d_level(geo, pk, gv, step1, step2, h0):
    so, no, to, tout = BS.build_out(geo, h0)
    Ko = fe2d.assemble(no, to, tout, BS.E, BS.NU)
    dom_new, nodes, tris, t = build_mid_true_domain(geo, pk, gv, step1, step2, h0)
    Km = fe2d.assemble(nodes, tris, t, BS.E, BS.NU)
    nm = len(nodes)
    ndof = 2 * (nm + len(no))
    K = sp.block_diag([Km, Ko]).tocsr() + BS.tie_matrix(nodes, no, nm, ndof)
    rh_m = BS.hole_nodes(nodes, BS.REAR_HOLES)
    rh_o = BS.hole_nodes(no, BS.REAR_HOLES) + nm
    sol = fe2d.Solver(K, np.concatenate([2 * rh_m, 2 * rh_m + 1, 2 * rh_o, 2 * rh_o + 1]))

    zone = BS.bridge_zone()
    tn = np.zeros(nm)
    np.maximum.at(tn, tris.ravel(), np.repeat(t, 6))
    inz = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1]) & (tn > 0.5)

    # L1 cocking over full 17-point stroke sweep
    loads = BS.stroke_loads(1.0)
    l1_by_share = {}
    best_l1_u = None
    best_l1_row = None
    for sh_name, sh in BS.SHARES.items():
        rows = []
        for p in loads:
            f = np.zeros(ndof)
            f[:2 * nm] = sh * (BS.flank_load(nodes, tris, p["xF"], BS.Z_FLANK[p["flank_front"]], p["f_front"])
                               + BS.flank_load(nodes, tris, p["xR"], BS.Z_FLANK[p["flank_rear"]], p["f_rear"]))
            f[2 * nm:] = (1.0 - sh) * (BS.flank_load(no, to, p["xF"], BS.Z_FLANK[p["flank_front"]], p["f_front"])
                                       + BS.flank_load(no, to, p["xR"], BS.Z_FLANK[p["flank_rear"]], p["f_rear"]))
            u = sol.solve(f)
            pk_r = BS.peak(nodes, fe2d.stresses(nodes, tris, u[:2 * nm], BS.E, BS.NU), inz)
            row = dict(string_x_B=round(p["string_x_B"], 2), F_E40_N=round(p["F_N"], 1),
                       vm_MPa=round(pk_r["vm_MPa"], 3), p1_MPa=round(pk_r["p1_MPa"], 3),
                       at_vm=pk_r["at_vm"], at_p1=pk_r["at_p1"])
            rows.append(row)
            if sh == 1.0 and (best_l1_row is None or pk_r["vm_MPa"] > best_l1_row["vm_MPa"]):
                best_l1_row = row
                best_l1_u = u[:2 * nm].copy()
        l1_by_share[sh_name] = max(rows, key=lambda r: r["vm_MPa"])

    # L4 hand stowing (25, 40, 55 deg)
    l4 = {}
    u_l4_40 = None
    for ang in (25.0, 40.0, 55.0):
        f = np.zeros(ndof)
        f[:2 * nm] = BSC.arc_flank_load(nodes, tris, ang)
        u = sol.solve(f)
        pk_r = BS.peak(nodes, fe2d.stresses(nodes, tris, u[:2 * nm], BS.E, BS.NU), inz)
        l4[f"L4_{int(ang)}"] = dict(vm_per_N=round(pk_r["vm_MPa"], 3), p1_per_N=round(pk_r["p1_MPa"], 3),
                                    at_vm=pk_r["at_vm"], at_p1=pk_r["at_p1"])
        if ang == 40.0:
            u_l4_40 = u[:2 * nm].copy()

    # L3 handling (1 N down on lower front screw)
    f = np.zeros(ndof)
    f[:2 * nm], _ = fe2d.edge_load(nodes, tris, lambda a, b: (np.hypot(a[:, 0] - 9.5, a[:, 1] - 0.97) < 1.75)
                                   & (np.hypot(b[:, 0] - 9.5, b[:, 1] - 0.97) < 1.75), [0.0, -1.0])
    pk_l3 = BS.peak(nodes, fe2d.stresses(nodes, tris, sol.solve(f)[:2 * nm], BS.E, BS.NU), inz)
    l3 = dict(vm_per_N=round(pk_l3["vm_MPa"], 3), p1_per_N=round(pk_l3["p1_MPa"], 3), at_vm=pk_l3["at_vm"])

    sol.free()
    del sol, K, Km, Ko
    gc.collect()

    out = dict(
        n_nodes_mid=int(nm), n_dof=int(ndof),
        L1_worst_by_share=l1_by_share, L4=l4, L3=l3,
        mem=fe2d.peak_memory_GB(),
    )
    fields = None
    if h0 <= 0.21:
        ip_l1 = LinearNDInterpolator(nodes, best_l1_u.reshape(-1, 2))
        ip_l4 = LinearNDInterpolator(nodes, u_l4_40.reshape(-1, 2))
        fields = (ip_l1, ip_l4)
    return out, fields


def extrude_levels(P2, T2, zs):
    m = fe.extrude(P2, T2, 1.0, len(zs) - 1)
    nv = len(P2)
    zmap = np.asarray(zs, float)
    corner = m.nodes[: m.n_corner]
    k = np.rint(corner[:, 2] * (len(zs) - 1)).astype(int)
    corner[:, 2] = zmap[k]
    V = corner
    C = m.tets[:, :4]
    E_ = np.vstack([np.sort(C[:, list(e)], axis=1) for e in fe._EDGES])
    uniq, inv = np.unique(E_, axis=0, return_inverse=True)
    inv = inv.reshape(6, -1).T
    nodes = np.vstack([V, 0.5 * (V[uniq[:, 0]] + V[uniq[:, 1]])])
    return fe.Mesh(nodes=nodes, tets=np.hstack([C, inv + len(V)]), n_corner=len(V), info=dict(n_vert2d=nv))


def remove_cuts_3d(mesh, gv, step1, step2):
    cen = mesh.nodes[mesh.tets[:, :4]].mean(1)
    y = cen[:, 2]
    drop_gv = shapely.contains_xy(gv, cen[:, 0], cen[:, 1]) & (y < 6.20)
    drop_s1 = shapely.contains_xy(step1, cen[:, 0], cen[:, 1]) & (y >= 6.20) & (y < 6.40)
    drop_s2 = shapely.contains_xy(step2, cen[:, 0], cen[:, 1]) & (y >= 6.40) & (y < 6.75)
    drop = drop_gv | drop_s1 | drop_s2
    tets = mesh.tets[~drop]
    used = np.unique(tets)
    remap = -np.ones(len(mesh.nodes), int)
    remap[used] = np.arange(len(used))
    return fe.Mesh(nodes=mesh.nodes[used], tets=remap[tets], n_corner=0, info=dict(removed=int(drop.sum())))


def arc_flank_load_3d(mesh, ang_deg=40.0, F=1.0, R=geom.R_SLOT_OUT, flat=BS.FLAT):
    """Consistent 3D TET10 nodal load for F (N) radial outward over the R19.1 outer-web flank (|y| >= 6.2)."""
    tets = mesh.tets
    nodes = mesh.nodes
    # 4 triangular faces per TET10: (c0,c1,c2, m01,m12,m20)
    # _EDGES = ((0,1),(1,2),(2,0),(0,3),(1,3),(2,3)) -> mids 4..9
    f_idx = np.array([
        [0, 1, 2, 4, 5, 6],
        [0, 1, 3, 4, 8, 7],
        [1, 2, 3, 5, 9, 8],
        [2, 0, 3, 6, 7, 9],
    ])
    all_f = tets[:, f_idx].reshape(-1, 6)
    keys = np.sort(all_f[:, :3], axis=1)
    _, idx, cnt = np.unique(keys, axis=0, return_index=True, return_counts=True)
    bnd = all_f[idx[cnt == 1]]

    cx, cz = geom.ARC_C
    a = math.radians(ang_deg)
    half = 0.5 * flat / R
    P = nodes[bnd[:, :3]]  # (nf, 3, 3)
    rr = np.hypot(P[:, :, 0] - cx, P[:, :, 1] - cz)
    th = np.arctan2(P[:, :, 0] - cx, P[:, :, 1] - cz)
    ok = np.all((np.abs(rr - R) < 0.14) & (np.abs(th - a) < half) & (P[:, :, 2] >= 6.19), axis=1)
    sel = bnd[ok]
    assert len(sel) > 0, "No 3D arc flank faces selected"
    Ps = nodes[sel[:, :3]]
    areas = 0.5 * np.linalg.norm(np.cross(Ps[:, 1] - Ps[:, 0], Ps[:, 2] - Ps[:, 0]), axis=1)
    A_tot = float(areas.sum())
    q = np.array([F * math.sin(a), F * math.cos(a), 0.0]) / A_tot
    f = np.zeros(3 * len(nodes))
    # For quadratic TRI6, consistent load weight is 0 on corners and 1/3 * area on each mid-edge node
    for m_col in (3, 4, 5):
        for comp in range(3):
            np.add.at(f, 3 * sel[:, m_col] + comp, q[comp] * (areas / 3.0))
    return f, A_tot, len(sel)


def solve_prescribed(K, nodes, pdofs, pvals, f_ext=None, rtol=1e-9, mem_cap_GB=2.5):
    n = K.shape[0]
    free = np.ones(n, bool)
    free[pdofs] = False
    idx = np.where(free)[0]
    up = np.zeros(n)
    up[pdofs] = pvals
    rhs = -(K @ up)[idx]
    if f_ext is not None:
        rhs = rhs + f_ext[idx]
    Kff = K[idx][:, idx].tocsr()
    dinv = 1.0 / Kff.diagonal()
    M = spla.LinearOperator(Kff.shape, matvec=lambda v: dinv * v)
    it = [0]
    proc = psutil.Process()

    def cb(_xk):
        it[0] += 1
        if it[0] % 500 == 0 and proc.memory_info().rss / 1e9 > mem_cap_GB:
            raise MemoryError("over memory cap")

    x, info = spla.cg(Kff, rhs, rtol=rtol, M=M, maxiter=60000, callback=cb)
    if info != 0:
        raise RuntimeError(f"CG failed ({info}, {it[0]} iters)")
    u = up.copy()
    u[idx] = x
    del Kff
    return u, it[0]


def run_3d_submodel(geo, pk, gv, step1, step2, ip_l1, ip_l4, h0):
    X_CUT = -30.0
    SUB_BOX = (-30.0, 6.0, 9.5, 23.6)
    LEVELS = [3.5, 4.85, 6.2, 6.4, 6.75, 7.5]
    sec = geom.front_section(geo, 5.0, X_CUT).difference(pk).intersection(box(*SUB_BOX)).buffer(0)
    if hasattr(sec, "geoms"):
        sec = max(sec.geoms, key=lambda q: q.area)
    zone = BS.bridge_zone()

    def sfn(xy):
        xy = np.atleast_2d(xy)
        d = np.asarray(shapely.distance(zone.buffer(1.2), shapely.points(xy[:, 0], xy[:, 1])))
        return np.minimum(h0 + 0.35 * d, 1.6)

    P2, T2 = fe.mesh2d(sec, sfn)
    mesh = extrude_levels(P2, T2, LEVELS)
    mesh = remove_cuts_3d(mesh, gv, step1, step2)
    nodes = mesh.nodes
    ndof = 3 * len(nodes)
    print(f"3D mesh h0={h0}: tets={len(mesh.tets)}, dof={ndof}", flush=True)
    assert ndof < 580000, f"Too many DOFs: {ndof}"

    K = fe.assemble_K(mesh, BS.E, BS.NU)
    x0, z0, x1, _z1 = SUB_BOX
    bc = np.where((np.abs(nodes[:, 0] - x0) < 1e-6) | (np.abs(nodes[:, 1] - z0) < 1e-6) | (np.abs(nodes[:, 0] - x1) < 1e-6))[0]
    pd = np.concatenate([3 * bc, 3 * bc + 1, 3 * bc + 2])
    inz = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1])

    out = {"n_tets": int(len(mesh.tets)), "n_dof": int(ndof), "layers": len(LEVELS) - 1}
    for name, ip, do_flank in (("L1", ip_l1, False), ("L4_40", ip_l4, True)):
        uv = ip(nodes[bc, 0], nodes[bc, 1])
        if np.isnan(uv).any():
            raise RuntimeError(f"2D field NaN at boundary for {name}")
        pv = np.concatenate([uv[:, 0], uv[:, 1], np.zeros(len(bc))])
        f_ext = None
        if do_flank:
            f_ext, area_f, n_faces = arc_flank_load_3d(mesh, 40.0, 1.0)
            out["L4_40_flank_faces"] = int(n_faces)
            out["L4_40_flank_area_mm2"] = round(area_f, 3)
        t0 = time.time()
        u, its = solve_prescribed(K, nodes, pd, pv, f_ext=f_ext)
        savg, _ = fe.nodal_stress(mesh, u, BS.E, BS.NU)
        vm = fe.von_mises(savg)
        p1 = fe.principal(savg)[:, 2]
        k = int(np.argmax(np.where(inz, vm, -1)))
        k1 = int(np.argmax(np.where(inz, p1, -1e9)))
        out[name] = {
            "cg_iters": int(its), "solve_s": round(time.time() - t0, 1),
            "vm_peak_MPa": round(float(vm[k]), 3),
            "vm_at_x_z_absy": [round(float(v), 2) for v in nodes[k]],
            "p1_peak_MPa": round(float(p1[k1]), 3),
            "p1_at_x_z_absy": [round(float(v), 2) for v in nodes[k1]],
            "rss_GB": round(psutil.Process().memory_info().rss / 1e9, 2),
        }
        del u, savg
        gc.collect()

    del K, mesh
    gc.collect()
    return out


def main():
    t_start = time.time()
    geo, _plate, _cx = geom.load_all()
    pk, gv, step1, step2 = load_as_drawn_polys()

    r35, _ = run_2d_level(geo, pk, gv, step1, step2, 0.35)
    print("2D h0=0.35:", json.dumps(r35), flush=True)
    r20, (ip_l1, ip_l4) = run_2d_level(geo, pk, gv, step1, step2, 0.20)
    print("2D h0=0.20:", json.dumps(r20), flush=True)

    # 3D TET10 submodel at two mesh densities
    m3d_c = run_3d_submodel(geo, pk, gv, step1, step2, ip_l1, ip_l4, 0.42)
    print("3D h0=0.42:", json.dumps(m3d_c), flush=True)
    m3d_f = run_3d_submodel(geo, pk, gv, step1, step2, ip_l1, ip_l4, 0.34)
    print("3D h0=0.34:", json.dumps(m3d_f), flush=True)

    # Factors 3D/2D (from h0=0.34 3D vs h0=0.20 2D)
    l1_2d = r20["L1_worst_by_share"]["bound: all on MidPlateV2"]
    l4_40_2d = r20["L4"]["L4_40"]
    k_vm_l1 = round(m3d_f["L1"]["vm_peak_MPa"] / l1_2d["vm_MPa"], 3)
    k_p1_l1 = round(m3d_f["L1"]["p1_peak_MPa"] / l1_2d["p1_MPa"], 3)
    k_vm_l4 = round(m3d_f["L4_40"]["vm_peak_MPa"] / l4_40_2d["vm_per_N"], 3)
    k_p1_l4 = round(m3d_f["L4_40"]["p1_peak_MPa"] / l4_40_2d["p1_per_N"], 3)

    # Verified design values (including 1.3 notch allowance per MID-BR D4)
    l1_vm_des = m3d_f["L1"]["vm_peak_MPa"] * NOTCH
    l1_p1_des = m3d_f["L1"]["p1_peak_MPa"] * NOTCH
    l3_vm_des = r20["L3"]["vm_per_N"] * L3_PER_SIDE_N * max(1.0, k_vm_l1) * NOTCH
    l4_max_ang = max(r20["L4"].items(), key=lambda kv: kv[1]["vm_per_N"])
    l4_vm_2d_max = l4_max_ang[1]["vm_per_N"]
    # For L4_40 use direct 3D value; for any higher L4 angle use 2D * k_vm_l4 (or max of direct 3D L4_40 & scaled)
    l4_perN_3d_eff = max(m3d_f["L4_40"]["vm_peak_MPa"], l4_vm_2d_max * max(1.0, k_vm_l4))

    cases = {
        "L1_cocking_E40": {
            "vm_MPa": round(l1_vm_des, 1), "p1_MPa": round(l1_p1_des, 1),
            "SF_7075": round(SY_7075 / l1_vm_des, 2),
        },
        "L1_cocking_600N": {
            "vm_MPa": round(l1_vm_des * OVERLOAD, 1), "p1_MPa": round(l1_p1_des * OVERLOAD, 1),
            "SF_7075": round(SY_7075 / (l1_vm_des * OVERLOAD), 2),
        },
        "L3_handling_2g": {
            "vm_MPa": round(l3_vm_des, 1), "per_side_N": round(L3_PER_SIDE_N, 1),
            "SF_7075": round(SY_7075 / l3_vm_des, 2),
        },
        "L4_stow_normal_20N_lever": {
            "vm_MPa": round(l4_perN_3d_eff * (STOW_NORMAL_N / 2.0) * SHARE_LEVER_STOW * NOTCH, 1),
            "SF_7075": round(SY_7075 / (l4_perN_3d_eff * (STOW_NORMAL_N / 2.0) * SHARE_LEVER_STOW * NOTCH), 2),
        },
        "L4_stow_abuse_100N_lever": {
            "vm_MPa": round(l4_perN_3d_eff * (STOW_ABUSE_N / 2.0) * SHARE_LEVER_STOW * NOTCH, 1),
            "SF_7075": round(SY_7075 / (l4_perN_3d_eff * (STOW_ABUSE_N / 2.0) * SHARE_LEVER_STOW * NOTCH), 2),
        },
        "L4_stow_abuse_100N_bound": {
            "vm_MPa": round(l4_perN_3d_eff * (STOW_ABUSE_N / 2.0) * NOTCH, 1),
            "SF_7075": round(SY_7075 / (l4_perN_3d_eff * (STOW_ABUSE_N / 2.0) * NOTCH), 2),
        },
    }
    fat = fatigue_7075(l1_p1_des)["machined_ka"]
    out = {
        "task": "CAD-STOW",
        "round": 3,
        "geometry": "as-drawn MidPlateV2: Cut-MidPocket, Cut-StowGroove (|y| 3.5-6.2), Cut-StowStep1 (|y| 6.2-6.4), Cut-StowStep2 (|y| 6.4-6.75), outer web (|y| 6.75-7.5)",
        "assumed_inputs": {
            "Sy_7075_B209_plate_min_MPa": SY_7075, "notch_allowance": NOTCH,
            "overload": round(OVERLOAD, 3), "L3_per_side_N": round(L3_PER_SIDE_N, 2),
            "stow_normal_total_N": STOW_NORMAL_N, "stow_abuse_total_N": STOW_ABUSE_N,
            "share_lever_stow": round(SHARE_LEVER_STOW, 3),
        },
        "fe2d": {"h0_0.35": r35, "h0_0.20": r20},
        "fe3d": {"h0_0.42": m3d_c, "h0_0.34": m3d_f},
        "factors_3d_over_2d": {
            "L1_vm": k_vm_l1, "L1_p1": k_p1_l1,
            "L4_40_vm": k_vm_l4, "L4_40_p1": k_p1_l4,
        },
        "design_cases_7075": cases,
        "fatigue_L1_1e5_R0_machined_7075": fat,
        "peak_memory": fe2d.peak_memory_GB(),
        "runtime_s": round(time.time() - t_start, 1),
        "labels": {"stresses": "simulated", "loads": "simulated (stroke) / assumed (handling, stowing, overload)", "allowables": "assumed (handbook)"},
    }
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("DONE in", out["runtime_s"], "s; peak mem:", out["peak_memory"])
    print("Design cases:", json.dumps(cases, indent=1))
    print("Fatigue 7075:", json.dumps(fat, indent=1))


if __name__ == "__main__":
    main()
