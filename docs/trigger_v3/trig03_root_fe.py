"""TRIG-03 rework 4: 2D plane-strain FE of the nut catch insert (A6) around the shoulder, to settle the rebate root.

Why: the drag the shoulder carries (bond lost: all of it) is reacted on the heel's end face, right under the root
radius, 0.35-0.0 below the tip's axis. The root is loaded like a bolt-head fillet. A beam with a point couple at the
step (trig03_rework4.bend_friction) represents that local bending crudely and then multiplies it by a stepped-bar Kt
again; the stepped-bar chart alone (load far away on the axis) leaves the eccentricity out. This model resolves it.

Model (every stress `assumed`; loads `simulated`; nothing validated):
  * Geometry: the generator's insert polygon (A6, nominal), local frame s (outboard +) and z (depth from the face +),
    linear triangles (CST), plane strain, steel E 210 GPa nu 0.29. Graded Delaunay mesh: h_root at the root radius,
    0.02 along the face over the contact path, 0.06 far away. Two mesh levels for convergence.
  * Load: N_ns (simulated) over a Hertz width 2a (a 0.05) at the contact s_c on the face, elliptic; friction mu N_ns
    outboard (release / creep out) at the same nodes. Per unit width: W 6.6 (6.4 scales stresses by 1.031).
  * Back: Winkler springs normal to the back, k = M(E_a)/line per area, line = deep bond line + fit under the tip +
    the drawn gap (floor reliefs). "lost": compression only, no shear (iterated). "intact": normal both ways and shear
    G_a/line. No support under the tip where the 7075 below is thinner than 0.35 outboard of s 0 (`no_wedge`, as the
    beam studies) in the "nowedge" case.
  * Shoulder: compression-only springs on the heel's end face over the bearing band z in [0.65 + g + c, 1.0 - e]
    (A6: g 0.02-0.10, c 0.05, e 0.01), film stiffness E_film/film or rigid. The 7075 step does not touch the root
    radius (clearance c >= r - g).
  * Output: largest principal stress at the root (within 0.12 of the root radius), nodal average; in the tip away
    from the root and from the contact patch (> 0.25 from s_c); compression at the face is the contact rules' domain.

    python docs/trigger_v3/trig03_root_fe.py            (a few minutes)
Writes docs/trigger_v3/trig03_root_fe_tables.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.spatial import Delaunay

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trig03_rework4 as RW  # noqa: E402
import trig03_tip_root as TR  # noqa: E402

E_ST, NU_ST = 210e3, 0.29
NU_A = 0.38
W = 6.6
MU = 0.30
A_HERTZ = 0.05
N_NS = {"517": 823.8, "517_runmax": 847.7, "600": 956.0, "600_runmax": 983.8}
PARAMS = "docs/trigger_v3/trig03_optA6_params.json"


def local_insert(params):
    g = RW.sections(params)
    p, L = g["p"], g["L"]
    N, C, d, t, out_len = RW.frame(L, p)
    blade = L["_nut_blade"]
    xy = np.asarray(blade.exterior.coords)[:-1]
    loc = np.c_[(xy - C) @ t, (xy - C) @ (-d)]
    keep = np.r_[True, np.linalg.norm(np.diff(loc, axis=0), axis=1) > 1e-9]       # the outline repeats vertices
    loc = loc[keep]
    return g, loc


def _resample(poly, hfun):
    pts = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        L_ = float(np.linalg.norm(b - a))
        h = float(min(hfun(a), hfun(b)))
        k = max(1, int(math.ceil(L_ / h)))
        for j in range(k):
            pts.append(a + (b - a) * j / k)
    return np.asarray(pts)


def mesh(loc, s_root, z_root, h_root, s_face=(-0.2, 1.5), r_arc=0.0):
    from shapely.geometry import Point, Polygon
    poly = Polygon(loc)
    rc = np.array([s_root, z_root])

    def hfun(q):
        q = np.atleast_2d(q)
        dr = np.maximum(np.linalg.norm(q - rc, axis=1) - r_arc, 0.0)      # distance to the root radius
        h = np.minimum(h_root + 0.12 * dr, 0.06)
        face = (q[:, 1] < 0.15) & (q[:, 0] > s_face[0]) & (q[:, 0] < s_face[1])
        h = np.where(face, np.minimum(h, 0.02), h)
        return h if len(h) > 1 else h[0]

    bpts = _resample(loc, hfun)
    xmin, zmin = loc.min(axis=0)
    xmax, zmax = loc.max(axis=0)
    ipts = []
    for hs in (0.06, 0.03, 0.015, 0.0075, 0.00375, 0.0019, 0.001):
        if hs < h_root * 0.7:
            break
        xs = np.arange(xmin + hs / 2, xmax, hs)
        zs = np.arange(zmin + hs / 2, zmax, hs)
        X, Z = np.meshgrid(xs, zs)
        q = np.c_[X.ravel(), Z.ravel()]
        hq = hfun(q)
        keep = (hq <= hs * 1.5) & (hq > hs / 1.5 if hs < 0.06 else True)
        q = q[keep]
        inner = poly.buffer(-0.6 * hs)
        ok = np.array([inner.contains(Point(*c)) for c in q], dtype=bool) if len(q) else np.zeros(0, bool)
        ipts.append(q[ok])
    P = np.vstack([bpts] + ipts)
    tri = Delaunay(P).simplices
    cen = P[tri].mean(axis=1)
    inside = np.array([poly.contains(Point(*c)) for c in cen])
    tri = tri[inside]
    a = P[tri]
    area = 0.5 * ((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
    tri = np.where(area[:, None] < 0, tri[:, [0, 2, 1]], tri)
    # drop slivers (collinear boundary points) and nodes no element uses
    a = P[tri]
    area = 0.5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
    el = np.max(np.linalg.norm(a - np.roll(a, 1, axis=1), axis=2), axis=1)
    tri = tri[area > 1e-6 * el ** 2]                     # zero-area slivers only (collinear boundary points)
    # keep the largest connected piece (a lone triangle can be left at a 0.01 edge break)
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    # elements joined through a shared EDGE (a piece hanging on one node is a hinge: singular)
    for _ in range(3):
        ne = len(tri)
        ed = np.sort(np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
        eid = np.tile(np.arange(ne), 3)
        key = ed[:, 0] * (len(P) + 1) + ed[:, 1]
        order = np.argsort(key)
        k_s, e_s = key[order], eid[order]
        same = k_s[1:] == k_s[:-1]
        adj = sp.coo_matrix((np.ones(same.sum()), (e_s[:-1][same], e_s[1:][same])), shape=(ne, ne))
        nc, lab = connected_components(adj, directed=False)
        tri = tri[lab == np.bincount(lab).argmax()]
        # a node shared by two element fans only through that node is still a hinge: split check by degree
        if nc == 1:
            break
    used = np.unique(tri)
    remap = -np.ones(len(P), int)
    remap[used] = np.arange(len(used))
    P, tri = P[used].copy(), remap[tri]
    # Laplacian smoothing of the interior nodes (boundary nodes fixed): removes the near-degenerate triangles that
    # Delaunay leaves between the boundary samples and the grid points
    bnd = np.zeros(len(P), bool)
    bnd[np.unique(boundary_edges(tri))] = True
    nbr_r = np.r_[tri[:, 0], tri[:, 1], tri[:, 2], tri[:, 1], tri[:, 2], tri[:, 0]]
    nbr_c = np.r_[tri[:, 1], tri[:, 2], tri[:, 0], tri[:, 0], tri[:, 1], tri[:, 2]]
    import scipy.sparse as sp2
    Adj = sp2.coo_matrix((np.ones(len(nbr_r)), (nbr_r, nbr_c)), shape=(len(P), len(P))).tocsr()
    Adj.data[:] = 1.0
    deg = np.asarray(Adj.sum(axis=1)).ravel()
    for _ in range(8):
        Pn = (Adj @ P) / deg[:, None]
        P = np.where(bnd[:, None], P, 0.5 * P + 0.5 * Pn)
    a = P[tri]
    ar = 0.5 * ((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
    assert (ar > 0).all(), "smoothing inverted an element"
    return P, tri, len(bpts)


def assemble(P, tri):
    lam = E_ST * NU_ST / ((1 + NU_ST) * (1 - 2 * NU_ST))
    mu_ = E_ST / (2 * (1 + NU_ST))
    D = np.array([[lam + 2 * mu_, lam, 0], [lam, lam + 2 * mu_, 0], [0, 0, mu_]])
    x, z = P[tri][:, :, 0], P[tri][:, :, 1]
    b = np.c_[z[:, 1] - z[:, 2], z[:, 2] - z[:, 0], z[:, 0] - z[:, 1]]
    c = np.c_[x[:, 2] - x[:, 1], x[:, 0] - x[:, 2], x[:, 1] - x[:, 0]]
    A = 0.5 * (b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0])
    ne = len(tri)
    B = np.zeros((ne, 3, 6))
    B[:, 0, 0::2] = b
    B[:, 1, 1::2] = c
    B[:, 2, 0::2] = c
    B[:, 2, 1::2] = b
    B /= (2 * A)[:, None, None]
    Ke = np.einsum("eji,jk,ekl->eil", B, D, B) * A[:, None, None]
    dofs = np.stack([2 * tri[:, 0], 2 * tri[:, 0] + 1, 2 * tri[:, 1], 2 * tri[:, 1] + 1, 2 * tri[:, 2], 2 * tri[:, 2] + 1], axis=1)
    rows = np.repeat(dofs, 6, axis=1).ravel()
    cols = np.tile(dofs, (1, 6)).ravel()
    K = coo_matrix((Ke.ravel(), (rows, cols)), shape=(2 * len(P), 2 * len(P))).tocsr()
    return K, B, D, A


def boundary_edges(tri):
    e = np.sort(np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    u, cnt = np.unique(e, axis=0, return_counts=True)
    return u[cnt == 1]


def solve_case(P, tri, K0, g, s_c, P_ns, mode, case, E_a, line_deep, fit, band, k_sh, direction=+1):
    """mode 'lost' / 'intact'. Returns nodal principal stress field."""
    n = len(P)
    edges = boundary_edges(tri)
    a, b = P[edges[:, 0]], P[edges[:, 1]]
    mid = 0.5 * (a + b)
    Le = np.linalg.norm(b - a, axis=1)
    horiz = np.abs(b[:, 1] - a[:, 1]) < 0.2 * np.abs(b[:, 0] - a[:, 0]) + 1e-12
    vert = np.abs(b[:, 0] - a[:, 0]) < 0.2 * np.abs(b[:, 1] - a[:, 1]) + 1e-12
    s_sh = g["s_sh"]
    back = horiz & (mid[:, 1] > 0.5)
    # support and line from the generator's sections (gap to the 7075 under the back), case as the beam studies
    line_s, sup_s = RW.line_of(g, line_deep, fit, case)
    li = np.interp(mid[:, 0], g["s"], np.where(np.isfinite(line_s), line_s, 1e3))
    su = np.interp(mid[:, 0], g["s"], sup_s.astype(float)) > 0.5
    back = back & su & (li < 1e2)
    M_ = TR._M(E_a)
    G_ = E_a * 1e3 / (2 * (1 + NU_A))
    kn = np.where(back, M_ / li * Le, 0.0)
    ks = np.where(back & (mode == "intact"), G_ / li * Le, 0.0)
    shoulder = vert & (np.abs(mid[:, 0] - s_sh) < 0.02) & (mid[:, 1] >= band[0]) & (mid[:, 1] <= band[1])
    ksh = np.where(shoulder, k_sh * Le, 0.0)
    # loads: elliptic over |s - s_c| <= a on face nodes (z < 0.02)
    f = np.zeros(2 * n)
    face_nodes = np.where((P[:, 1] < 0.01) & (np.abs(P[:, 0] - s_c) <= A_HERTZ))[0]
    if len(face_nodes) < 3:
        face_nodes = np.argsort(np.abs(P[:, 0] - s_c) + 10 * (P[:, 1] > 0.01))[:3]
    wts = np.sqrt(np.maximum(1 - ((P[face_nodes, 0] - s_c) / A_HERTZ) ** 2, 0.05))
    wts /= wts.sum()
    Pw = P_ns / W
    f[2 * face_nodes + 1] += Pw * wts                      # +z: into the nut
    f[2 * face_nodes] += direction * MU * Pw * wts          # friction along s
    active_n = np.ones(len(edges), bool)
    active_sh = np.ones(len(edges), bool)
    for it in range(20):
        rows, cols, vals = [], [], []
        for k_e, comp, act in ((kn, 1, active_n), (ks, 0, np.ones(len(edges), bool)), (ksh, 0, active_sh)):
            kk = np.where(act, k_e, 0.0) * 0.5
            for col in (0, 1):
                nd = edges[:, col]
                rows.append(2 * nd + comp)
                cols.append(2 * nd + comp)
                vals.append(kk)
        Ks = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=K0.shape).tocsr()
        u = spsolve((K0 + Ks).tocsc(), f)
        uz = 0.5 * (u[2 * edges[:, 0] + 1] + u[2 * edges[:, 1] + 1])
        us = 0.5 * (u[2 * edges[:, 0]] + u[2 * edges[:, 1]])
        new_n = active_n.copy()
        new_sh = active_sh.copy()
        if mode == "lost":
            new_n = ~(back & (uz < 0))                     # back lifting off: no tension without the bond
        new_sh = ~(shoulder & (direction * us < 0))        # shoulder only pushes
        if np.array_equal(new_n, active_n) and np.array_equal(new_sh, active_sh):
            break
        active_n, active_sh = new_n, new_sh
    sh_force = float(np.sum(np.where(active_sh, ksh, 0) * us)) * W
    return u, sh_force, it


def stresses(P, tri, B, D, A, u):
    dofs = np.stack([2 * tri[:, 0], 2 * tri[:, 0] + 1, 2 * tri[:, 1], 2 * tri[:, 1] + 1, 2 * tri[:, 2], 2 * tri[:, 2] + 1], axis=1)
    eps = np.einsum("eij,ej->ei", B, u[dofs])
    sig = eps @ D.T
    sx, sz, txz = sig[:, 0], sig[:, 1], sig[:, 2]
    s1 = 0.5 * (sx + sz) + np.sqrt((0.5 * (sx - sz)) ** 2 + txz ** 2)
    # nodal average (area weighted)
    n = len(P)
    acc = np.zeros(n)
    wsum = np.zeros(n)
    a = P[tri]
    el = np.max(np.linalg.norm(a - np.roll(a, 1, axis=1), axis=2), axis=1)
    w = A * (A / el ** 2 > 0.05)                          # near-degenerate elements do not vote
    for k in range(3):
        np.add.at(acc, tri[:, k], s1 * w)
        np.add.at(wsum, tri[:, k], w)
    return s1, acc / np.maximum(wsum, 1e-30)


def run(h_root, params, loads=(-0.015, 0.3, 0.6, 0.94, 1.2, 1.345), quick=False):
    """Every combination is solved once at a unit N_ns and scaled: the load is proportional (N_ns and mu N_ns
    together), so the contact pattern of the compression-only springs does not change with its size."""
    g, loc = local_insert(params)
    st = g["step"]
    r = float(st["root_r_mm"])
    tb, h = g["tb"], float(st["h_mm"])
    s_sh = g["s_sh"]
    rc = (s_sh + r, tb - h + r)                     # root radius centre (z = depth from the face; rebate is z > tb - h)
    P, tri, nb = mesh(loc, rc[0], rc[1], h_root, r_arc=r)
    K0, B, D, A = assemble(P, tri)
    dist = np.linalg.norm(P - np.array(rc), axis=1)
    near_root = dist < r + 0.12
    out = {"h_root": h_root, "nodes": int(len(P)), "elements": int(len(tri)), "per_kN": {}, "rows": [],
           "tipping_cases_no_bond": []}
    c_ch = float(st.get("top_chamfer_mm", 0.0))
    e_h = float(st.get("shoulder_break_mm", 0.0))
    worst = {"root_lost": 0.0, "root_intact": 0.0, "tip_away_lost": 0.0, "tip_away_intact": 0.0,
             "where_root_lost": None, "where_root_intact": None}
    tipping = []
    combos = [(m, c, ea, ln, gt, k) for m in ("lost", "intact") for c in ("drawn", "no_wedge")
              for ea, ln in ((3.0, 0.02), (2.0, 0.08)) for gt in (0.02, 0.10) for k in (3e3 / 0.05, 1e7)]
    if quick:
        combos = [(m, "drawn", 2.0, 0.08, gt, k) for m in ("lost", "intact") for gt in (0.02, 0.10) for k in (3e3 / 0.05, 1e7)]
    for mode, case, E_a, ln, g_tip, k_sh in combos:
        band = (tb - h + g_tip + c_ch, tb - e_h)
        for s_c in loads:
            u, shf, it = solve_case(P, tri, K0, g, s_c, 1000.0, mode, case, E_a, ln, 0.0, band, k_sh)
            if np.abs(u).max() > 0.5:
                # no equilibrium without the bond: the load lies outboard of the last 7075 under the tip and the heel
                # lifts (tipping); recorded, not a stress result
                tipping.append((mode, case, s_c))
                continue
            s1e, s1n = stresses(P, tri, B, D, A, u)
            away = (np.abs(P[:, 0] - s_c) > 0.25) & ~near_root & (P[:, 0] > s_sh)
            v = float(s1n[near_root].max())
            if v > worst[f"root_{mode}"]:
                i = int(np.argmax(np.where(near_root, s1n, -1e9)))
                worst[f"where_root_{mode}"] = {"s": round(float(P[i, 0]), 4), "z": round(float(P[i, 1]), 4),
                                               "on_root_radius": bool(abs(dist[i] - r) < 0.003), "s_c": s_c,
                                               "case": case, "E_a": E_a, "line": ln, "g_tip": g_tip, "k_sh": k_sh}
            worst[f"root_{mode}"] = max(worst[f"root_{mode}"], v)
            worst[f"tip_away_{mode}"] = max(worst[f"tip_away_{mode}"], float(s1n[away].max()))
    out["per_kN"] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in worst.items()}
    out["tipping_cases_no_bond"] = sorted({t for t in tipping if t[0] == "lost"})
    for key, Pn in N_NS.items():
        f = Pn / 1000.0
        row = {"load": key, "N_ns": Pn, **{k: round(worst[k] * f, 1) for k in ("root_lost", "root_intact",
                                                                              "tip_away_lost", "tip_away_intact")}}
        out["rows"].append(row)
    print(f"  h_root {h_root}: nodes {len(P)}", out["rows"], out["per_kN"]["where_root_lost"], flush=True)
    return out


ALTS = {
    "A6 (chosen; r 0.05, c 0.05)": {},
    "A6 r 0.10 (c 0.10)": {"root_r_mm": 0.10, "top_chamfer_mm": 0.10},
    "A7 insert 1.2, rebate 0.45, tip 0.75, r 0.10, c 0.10": {"t": 1.2, "h_mm": 0.45, "root_r_mm": 0.10,
                                                             "top_chamfer_mm": 0.10},
    "A8 insert 1.2, rebate 0.55, tip 0.65, r 0.10, c 0.10": {"t": 1.2, "h_mm": 0.55, "root_r_mm": 0.10,
                                                             "top_chamfer_mm": 0.10},
}


def alt_params(base, over):
    import copy
    p = copy.deepcopy(base)
    o = dict(over)
    if "t" in o:
        p["ns_blade_t_mm"] = o.pop("t")
    p["ns_blade_end_step"].update(o)
    return p


def flat_worst(p):
    """Analytic shoulder flat, worst over the bands (as trig03_rework4.flat_table): step read h..h+0.02 (true -0.01),
    b 0.08, chamfer up to r - 0.02 + 0.03 (its minimum r - 0.02 clears the root radius at the thinnest line), e 0.02."""
    st = p["ns_blade_end_step"]
    h_min = st["h_mm"] - 0.01
    c_max = max(st["root_r_mm"] - 0.02, 0.02) + 0.03
    flat = h_min - 0.08 - c_max - 0.02
    return {"h_true_min": round(h_min, 3), "c_max": round(c_max, 3), "flat": round(flat, 3),
            "R9b_286.8N_w6.4": round(286.8 / (6.4 * flat), 1) if flat > 0 else None,
            "R9b_295.1N_w6.4": round(295.1 / (6.4 * flat), 1) if flat > 0 else None}


def main(levels=(0.004, 0.002, 0.001)):
    import trig03_bond_asbuilt as BA
    params = json.loads((ROOT / PARAMS).read_text(encoding="utf-8"))
    out = {"provenance": ("N_ns simulated (legacy true runs and TRIG-12 run maximum); 2D plane-strain CST FE of the "
                          "generated inserts; springs and films assumed; every stress assumed; nothing validated"),
           "allowables": {"static_600": 1000.0, "fatigue_517_ground": 763.5, "W_mm": W,
                          "w6.4_factor": round(6.6 / 6.4, 4)},
           "A6_levels": [], "alternatives": {}}
    for h_root in levels:
        out["A6_levels"].append(run(h_root, params))
    _, _, _, rel = BA.build({})
    for name, over in ALTS.items():
        pa = alt_params(params, over)
        geo, bond = BA.rows(pa, rel)
        fe = run(0.002, pa)
        out["alternatives"][name] = {"params_over": over, "fe_h0.002": fe["rows"],
                                     "where": fe["per_kN"]["where_root_lost"],
                                     "flat": flat_worst(pa), "R11_bore_wall_mm": geo["R11_bore_wall_mm"],
                                     "R9c_segment_rule_956_w6.4": bond.get("600N_mu0.30", {}).get("w6.4")}
        print(name, out["alternatives"][name]["flat"], "R11", geo["R11_bore_wall_mm"], flush=True)
    (HERE / "trig03_root_fe_tables.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8",
                                                     newline="\n")


if __name__ == "__main__":
    main()
