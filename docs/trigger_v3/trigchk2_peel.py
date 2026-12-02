"""TRIG-CHK2: normal-direction (peel) check of the bonded latch inserts, 2D plane-strain continuum FE.

Replaces Run 1's Winkler point-load estimate (trig03_rework2.md: 37.1 drawn / 56.7 MPa worst, A4, 600 N) with a
continuum model of insert + adhesive layer + 7075 pocket on the TRIG-03 final geometry, converged over 3 meshes, with
the Winkler model recovered as a limit (same insert mesh, bond + pocket replaced by springs k = M(E_a)/t, G_a/t).

Model (stresses `assumed`; loads `simulated` (TRIG-03 v3b16 envelope N_ns); nothing validated):
  * Frame: catch-face local, s along the face (outboard +, s = 0 at the latched contact C_ns(-192.0682, 13.6922)),
    z depth below the face (into the nut, +). From docs/handoffs/TRIG-03.md section 4.3:
    insert deep part s -3.90..-0.9547 (1.25 thick), tip s -0.9547..1.4454 (0.80 thick), root corner square to z 0.92
    over the notch land s -0.9547..-0.8547, end-back chamfer 0.25 x 45 from s 1.1953.
  * Bond (epoxy, E_a 2 / 3 GPa, nu 0.38, `assumed`): deep floor t (0.02 / 0.05 / 0.08), tip floor t + fit (0 / 0.02)
    from s -0.8547 to the chamfer 1.1953; walls (inboard end, shoulder face) bonded with t ("butter the floors and walls",
    trig03_rework2.md) or free (bond on the walls lost) -- both run.
  * 7075-T6 (E 71.7 GPa, nu 0.33) = the TRIG-03 final nut outline in this frame (R8 periphery free), clamped on the
    cut s = S_CLAMP toward the pivot. Steel insert E 210 GPa, nu 0.29.
  * Rectilinear graded grid, bilinear Q4 cells, material by cell centre; bond lines are grid lines. Mesh levels:
    h_min 0.02 / 0.01 / 0.005 at every interface line, bond rows 2 / 4 / 8.
  * Load per mm of width: N_ns / W (W 6.4, least insert width) as an elliptic Hertz patch a = 0.05 at s_c on the face,
    friction mu N_ns along +s (dowel sliding out: release slide, creep out) or -s (creep in). Linear: unit normal and
    unit friction load solved once, combined per case.
  * Outputs on every bonded line: normal stress (+ = tension = peel), compression, shear; peak at cell centres and
    peak "away from the ends" (cells more than one bond thickness from a bond end: the bi-material corner is singular,
    its cell value grows with refinement), and the length of the line in tension.

    python docs/trigger_v3/trigchk2_peel.py        -> docs/trigger_v3/trigchk2_peel_tables.json (a few minutes)
"""
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from shapely.geometry import Polygon  # noqa: E402
from shapely.prepared import prep  # noqa: E402

SPEC = HERE / "trigger_v3_trig03_final_spec.json"
OUT = HERE / "trigchk2_peel_tables.json"

C_NS = np.array([-192.0682, 13.6922])
D_NS = np.array([-0.043619, 0.999048])            # catch-face outward normal (B)
T_OUT = np.array([-0.999048, -0.043619])          # outboard tangent (B)

S_IN, S_SH, S_NL, S_CH, S_OUT = -3.90, -0.9547, -0.8547, 1.1953, 1.4454
Z_DEEP, Z_TIP, Z_LAND = 1.25, 0.80, 0.92
Z_RELIEF = 0.15                                     # outer land relief (nut face) inboard of the pocket
S_CLAMP = -5.5
MAT = {1: (210e3, 0.29), 3: (71.7e3, 0.33)}         # steel insert, 7075-T6
NU_A = 0.38
W = 6.4
A_HZ = 0.05
S_C = (-0.015, 0.3, 0.6, 0.94, 1.2, 1.345)          # dowel contact positions on the face (TRIG-03 FE_LOADS)
N_NS = {(517, 0.05): 796.6, (517, 0.15): 825.0, (517, 0.30): 871.6,   # v3b16 envelope N_ns, TRIG-03 trig03_final.py
        (600, 0.05): 924.5, (600, 0.15): 957.4, (600, 0.30): 1011.5}
LEVELS = {1: (0.02, 2, 0.08), 2: (0.01, 4, 0.04), 3: (0.005, 8, 0.02)}   # h_min, bond rows, h_max


def nut_local() -> Polygon:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    piv = np.asarray(spec["pivots_B"]["nut"], float)
    xy = np.asarray(spec["profiles_rel_B"]["nut"], float) + piv
    v = xy - C_NS
    return Polygon(np.c_[v @ T_OUT, -(v @ D_NS)]).buffer(0)


def graded(breaks, lo, hi, h_min, h_max, r=1.25):
    """Grid lines through every break point, h_min at each break, growing by r up to h_max."""
    breaks = sorted(set([lo, hi] + [b for b in breaks if lo <= b <= hi]))
    pts = [lo]
    for a, b in zip(breaks[:-1], breaks[1:]):
        L = b - a
        if L <= 1.5 * h_min:
            n = max(1, int(round(L / h_min)))
            pts += list(np.linspace(a, b, n + 1)[1:])
            continue
        half, h, x, seg = L / 2, h_min, 0.0, [0.0]
        while x + h < half:
            x += h
            seg.append(x)
            h = min(h * r, h_max)
        seg = np.array(seg)
        seg = seg * (half / seg[-1]) if seg[-1] > 0 else seg
        left = a + seg
        right = b - seg[::-1]
        pts += list(left[1:]) + list(right[1:])
    out = np.unique(np.round(np.array(pts), 9))
    return out


class Model:
    def __init__(self, t, fit, E_a, walls, level, substrate="7075", s_clamp=S_CLAMP):
        self.t, self.t2, self.tw = t, t + fit, t
        self.E_a, self.walls, self.level, self.substrate = E_a, walls, level, substrate
        h_min, nb, h_max = LEVELS[level]
        t, t2, tw = self.t, self.t2, self.tw
        sb = [s_clamp, S_IN - tw, S_IN, S_SH, S_SH + tw, S_NL, S_CH, S_OUT] + [s + d for s in S_C for d in (-A_HZ, A_HZ)]
        zb = [-2.5, 0.0, Z_RELIEF, Z_TIP, Z_TIP + t2, Z_LAND, Z_LAND + t2, Z_DEEP, Z_DEEP + t]
        self.s = graded(sb, s_clamp, S_OUT, h_min, h_max)
        z = graded(zb, -2.5, 6.0, h_min, h_max)
        for z0, tt in ((Z_TIP, t2), (Z_DEEP, t), (Z_LAND, t2)):            # bond rows: nb uniform rows
            z = np.r_[z[(z <= z0 + 1e-9) | (z >= z0 + tt - 1e-9)], np.linspace(z0, z0 + tt, nb + 1)]
        self.z = np.unique(np.round(z, 9))
        self.nut = prep(nut_local())
        self._cells()

    # material of a point (cell centre): 0 void, 1 steel, 2 adhesive (tag tells which line), 3 7075
    def mat(self, s, z):
        t, t2, tw = self.t, self.t2, self.tw
        # insert
        if S_IN < s < S_SH and 0 < z < Z_DEEP:
            return 1, None
        if S_SH < s < S_NL and 0 < z < Z_LAND:
            return 1, None
        if S_SH < s < S_OUT and 0 < z < Z_TIP:
            if s > S_CH and z > Z_TIP - (s - S_CH):
                return 0, None
            return 1, None
        # bond lines
        if S_IN < s < S_SH and Z_DEEP < z < Z_DEEP + t:
            return 2, "deep_floor"
        if S_NL < s < S_CH and Z_TIP < z < Z_TIP + t2:
            return 2, "tip_floor"
        if S_IN - tw < s < S_IN and Z_RELIEF < z < Z_DEEP + t:
            return (2, "inboard_wall") if self.walls == "bonded" else (0, None)
        if S_SH < s < S_SH + tw and Z_LAND < z < Z_DEEP + t:
            return (2, "shoulder_wall") if self.walls == "bonded" else (0, None)
        # voids around the insert
        if S_SH < s < S_NL and Z_LAND <= z < Z_LAND + t2:
            return 0, None                                               # unbonded root-notch land
        if S_CH <= s < S_OUT and z < Z_TIP + t2:
            return 0, None                                               # under the chamfer: no bond
        if S_IN - tw <= s <= S_OUT and z < Z_TIP:
            return 0, None
        if s < S_IN - tw and z < Z_RELIEF:                                 # land relief: 0.15 deep to s -3.95
            return (3, None) if (s < S_IN - 0.05 and self.nut.contains(_pt(s, z))) else (0, None)
        if self.nut.contains(_pt(s, z)):
            return 3, None
        return 0, None

    def _cells(self):
        s, z = self.s, self.z
        sc, zc = 0.5 * (s[:-1] + s[1:]), 0.5 * (z[:-1] + z[1:])
        ns, nz = len(s), len(z)
        cells, mats, tags = [], [], []
        for i, scv in enumerate(sc):
            for j, zcv in enumerate(zc):
                m, tag = self.mat(scv, zcv)
                if m == 0:
                    continue
                n0 = i * nz + j
                cells.append([n0, n0 + nz, n0 + nz + 1, n0 + 1])            # (s_i,z_j) (s_i+1,z_j) (s_i+1,z_j+1) (s_i,z_j+1)
                mats.append(m)
                tags.append(tag)
        self.cells = np.array(cells)
        self.mats = np.array(mats)
        self.tags = np.array(tags, dtype=object)
        S, Z = np.meshgrid(s, z, indexing="ij")
        self.P = np.c_[S.ravel(), Z.ravel()]
        used = np.unique(self.cells)
        self.map = -np.ones(len(self.P), int)
        self.map[used] = np.arange(len(used))
        self.nodes = used
        self.Pu = self.P[used]

    def D(self, m):
        if m == 2:
            E, nu = self.E_a * 1e3, NU_A
        else:
            E, nu = MAT[m]
            if self.substrate == "rigid" and m == 3:
                E = E * 1e4
        c = E / ((1 + nu) * (1 - 2 * nu))
        return c * np.array([[1 - nu, nu, 0], [nu, 1 - nu, 0], [0, 0, (1 - 2 * nu) / 2]])

    def solve(self, loads):
        """loads: list of nodal force vectors (2*n). Returns displacement arrays."""
        cn = self.map[self.cells]
        X = self.Pu[cn]                                                     # (ne, 4, 2)
        a = X[:, 1, 0] - X[:, 0, 0]
        b = X[:, 3, 1] - X[:, 0, 1]
        g = 1 / math.sqrt(3)
        xi_n = np.array([-1, 1, 1, -1.0])
        et_n = np.array([-1, -1, 1, 1.0])
        Ke = np.zeros((len(cn), 8, 8))
        Dm = np.array([self.D(m) for m in self.mats])
        for xi, et in ((-g, -g), (g, -g), (g, g), (-g, g)):
            dNx = (xi_n * (1 + et * et_n) / 4)[None, :] * (2 / a)[:, None]
            dNy = (et_n * (1 + xi * xi_n) / 4)[None, :] * (2 / b)[:, None]
            B = np.zeros((len(cn), 3, 8))
            B[:, 0, 0::2] = dNx
            B[:, 1, 1::2] = dNy
            B[:, 2, 0::2] = dNy
            B[:, 2, 1::2] = dNx
            Ke += np.einsum("eki,ekl,elj->eij", B, Dm, B) * (a * b / 4)[:, None, None]
        dof = np.stack([2 * cn, 2 * cn + 1], axis=2).reshape(len(cn), 8)
        n = 2 * len(self.Pu)
        K = coo_matrix((Ke.ravel(), (np.repeat(dof, 8, axis=1).ravel(), np.tile(dof, (1, 8)).ravel())), shape=(n, n)).tocsc()
        fixed = np.where(np.abs(self.Pu[:, 0] - self.s[0]) < 1e-9)[0]
        fd = np.r_[2 * fixed, 2 * fixed + 1]
        free = np.setdiff1d(np.arange(n), fd)
        lu = splu(K[free][:, free])
        out = []
        for f in loads:
            u = np.zeros(n)
            u[free] = lu.solve(f[free])
            out.append(u)
        self._B0 = None
        self._dof, self._Dm, self._a, self._b = dof, Dm, a, b
        return out

    def face_load(self, s_c, kind):
        """Nodal forces of a unit (1 N per mm width) elliptic patch at s_c on z = 0: kind 'n' (+z) or 't' (+s)."""
        n = 2 * len(self.Pu)
        f = np.zeros(n)
        top = np.where(np.abs(self.Pu[:, 1]) < 1e-9)[0]
        top = top[np.argsort(self.Pu[top, 0])]
        ss = self.Pu[top, 0]
        q = lambda x: np.where(np.abs(x - s_c) < A_HZ, np.sqrt(np.clip(1 - ((x - s_c) / A_HZ) ** 2, 0, None)), 0.0)
        for k in range(len(top) - 1):
            x0, x1 = ss[k], ss[k + 1]
            if x1 <= s_c - A_HZ or x0 >= s_c + A_HZ:
                continue
            xs = np.linspace(x0, x1, 21)
            w0 = np.trapezoid(q(xs) * (x1 - xs) / (x1 - x0), xs)
            w1 = np.trapezoid(q(xs) * (xs - x0) / (x1 - x0), xs)
            d = 1 if kind == "n" else 0
            f[2 * top[k] + d] += w0
            f[2 * top[k + 1] + d] += w1
        tot = f.sum()
        return f / tot

    def bond_stresses(self, u):
        """Per bond cell: tag, centre (s, z), normal stress to its line (+ tension), shear, distance to line end."""
        sel = np.where(self.mats == 2)[0]
        dof = self._dof[sel]
        a, b = self._a[sel], self._b[sel]
        dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
        dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
        B = np.zeros((len(sel), 3, 8))
        B[:, 0, 0::2] = dNx
        B[:, 1, 1::2] = dNy
        B[:, 2, 0::2] = dNy
        B[:, 2, 1::2] = dNx
        sig = np.einsum("eij,ejk,ek->ei", self._Dm[sel], B, u[dof])
        X = self.Pu[self.map[self.cells[sel]]].mean(axis=1)
        tags = self.tags[sel]
        rows = {}
        for tag in ("deep_floor", "tip_floor", "inboard_wall", "shoulder_wall"):
            m = tags == tag
            if not m.any():
                continue
            floor = tag.endswith("floor")
            sn = sig[m, 1] if floor else sig[m, 0]
            along = X[m, 0] if floor else X[m, 1]
            lo, hi = along.min(), along.max()
            t_line = self.t2 if tag == "tip_floor" else self.t
            dist_end = np.minimum(along - lo, hi - along)
            rows[tag] = {"sn": sn, "tau": sig[m, 2], "along": along, "dist_end": dist_end, "t": t_line,
                         "mid": _mid_rows(X[m, 1] if floor else X[m, 0])}
        return rows


def _pt(s, z):
    from shapely.geometry import Point
    return Point(s, z)


def _mid_rows(across):
    """Mask of the cells in the middle row(s) of a bond line."""
    lv = np.unique(np.round(across, 9))
    mid = lv[len(lv) // 2] if len(lv) % 2 else lv[len(lv) // 2 - 1: len(lv) // 2 + 1]
    return np.isin(np.round(across, 9), np.atleast_1d(mid))


def tilt_factor(N, theta, L=W, R=1.5):
    """Peak / uniform line load for the Ø3 nose dowel on a flat tilted by theta over L (handcalc_review.misaligned)."""
    E_star = 1.0 / (2 * (1 - 0.30 ** 2) / 210000.0)
    q_u = N / L
    bh = math.sqrt(4 * q_u * R / (math.pi * E_star))
    k_l = math.pi * E_star / (2 * math.log(4 * R / bh) - 1)
    if theta * L <= 2 * q_u / k_l:
        return (q_u + k_l * theta * L / 2) / q_u
    Lc = min(math.sqrt(2 * N / (k_l * theta)), L)
    return (2 * N / Lc) / q_u


def run_combo(args):
    t, fit, E_a, walls, level, substrate = args
    M = Model(t, fit, E_a, walls, level, substrate)
    loads = [M.face_load(sc, k) for sc in S_C for k in ("n", "t")]
    us = M.solve(loads)
    res = {}
    for i, sc in enumerate(S_C):
        rn, rt = M.bond_stresses(us[2 * i]), M.bond_stresses(us[2 * i + 1])
        for mu in (0.05, 0.15, 0.30):
            for fdir in (+1, -1):
                key = f"s{sc}_mu{mu}_f{fdir:+d}"
                lines = {}
                for tag in rn:
                    sn = rn[tag]["sn"] + fdir * mu * rt[tag]["sn"]
                    tau = rn[tag]["tau"] + fdir * mu * rt[tag]["tau"]
                    far = rn[tag]["dist_end"] > rn[tag]["t"]
                    mid = rn[tag]["mid"]
                    al = rn[tag]["along"][mid]
                    order = np.argsort(al)
                    smid = sn[mid][order]
                    alm = al[order]
                    ds = np.gradient(alm) if len(alm) > 1 else np.array([0.0])
                    lines[tag] = {
                        "peel_peak_cell": float(sn.max()), "peel_peak_away": float(sn[far].max()) if far.any() else 0.0,
                        "peel_mid_peak": float(smid.max()),
                        "peel_mid_at": float(alm[np.argmax(smid)]),
                        "comp_peak_away": float(-sn[far].min()) if far.any() else 0.0, "comp_peak_cell": float(-sn.min()),
                        "shear_peak_away": float(np.abs(tau[far]).max()) if far.any() else 0.0,
                        "shear_peak_cell": float(np.abs(tau).max()),
                        "tension_len_mid": float(ds[smid > 0].sum()),
                    }
                res[key] = lines                                           # per 1 N/mm of width
    return {"t": t, "fit": fit, "E_a": E_a, "walls": walls, "level": level, "substrate": substrate,
            "n_nodes": int(len(M.Pu)), "n_cells": int(len(M.cells)), "per_Nmm": res}


def winkler(t, fit, E_a, level):
    """Winkler limit on the same insert mesh: bond + 7075 replaced by springs on the bonded floors (k = M/t, G/t)."""
    M = Model(t, fit, E_a, "free", level, "7075")
    keep = M.mats == 1
    M.cells, M.mats, M.tags = M.cells[keep], M.mats[keep], M.tags[keep]
    used = np.unique(M.cells)
    M.map = -np.ones(len(M.P), int)
    M.map[used] = np.arange(len(used))
    M.Pu = M.P[used]
    Ea = E_a * 1e3
    Mc = Ea * (1 - NU_A) / ((1 + NU_A) * (1 - 2 * NU_A))
    G = Ea / (2 * (1 + NU_A))
    # springs on back nodes of the floors
    springs = []
    for zf, s0, s1, tt in ((Z_DEEP, S_IN, S_SH, M.t), (Z_TIP, S_NL, S_CH, M.t2)):
        idx = np.where((np.abs(M.Pu[:, 1] - zf) < 1e-9) & (M.Pu[:, 0] >= s0 - 1e-9) & (M.Pu[:, 0] <= s1 + 1e-9))[0]
        idx = idx[np.argsort(M.Pu[idx, 0])]
        ss = M.Pu[idx, 0]
        trib = np.zeros(len(ss))
        trib[:-1] += np.diff(ss) / 2
        trib[1:] += np.diff(ss) / 2
        springs.append((idx, trib, tt, zf))
    loads = [M.face_load(sc, k) for sc in S_C for k in ("n", "t")]
    # assemble insert + springs, no clamp
    cn = M.map[M.cells]
    X = M.Pu[cn]
    a = X[:, 1, 0] - X[:, 0, 0]
    b = X[:, 3, 1] - X[:, 0, 1]
    g = 1 / math.sqrt(3)
    xi_n = np.array([-1, 1, 1, -1.0])
    et_n = np.array([-1, -1, 1, 1.0])
    Dm = np.array([M.D(1)] * len(cn))
    Ke = np.zeros((len(cn), 8, 8))
    for xi, et in ((-g, -g), (g, -g), (g, g), (-g, g)):
        dNx = (xi_n * (1 + et * et_n) / 4)[None, :] * (2 / a)[:, None]
        dNy = (et_n * (1 + xi * xi_n) / 4)[None, :] * (2 / b)[:, None]
        B = np.zeros((len(cn), 3, 8))
        B[:, 0, 0::2] = dNx
        B[:, 1, 1::2] = dNy
        B[:, 2, 0::2] = dNy
        B[:, 2, 1::2] = dNx
        Ke += np.einsum("eki,ekl,elj->eij", B, Dm, B) * (a * b / 4)[:, None, None]
    dof = np.stack([2 * cn, 2 * cn + 1], axis=2).reshape(len(cn), 8)
    n = 2 * len(M.Pu)
    rows, cols, vals = [np.repeat(dof, 8, axis=1).ravel()], [np.tile(dof, (1, 8)).ravel()], [Ke.ravel()]
    for idx, trib, tt, _ in springs:
        rows += [2 * idx + 1, 2 * idx]
        cols += [2 * idx + 1, 2 * idx]
        vals += [Mc / tt * trib, G / tt * trib]
    K = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsc()
    lu = splu(K)
    res = {}
    for i, sc in enumerate(S_C):
        un, ut = lu.solve(loads[2 * i]), lu.solve(loads[2 * i + 1])
        for mu in (0.05, 0.15, 0.30):
            for fdir in (+1, -1):
                u = un + fdir * mu * ut
                peel = 0.0
                for idx, trib, tt, _ in springs:
                    peel = max(peel, float((-(u[2 * idx + 1]) * Mc / tt).max()))   # node moving up (-z) = tension
                res[f"s{sc}_mu{mu}_f{fdir:+d}"] = peel
    return res


def _worst(rows, line_keys=("deep_floor", "tip_floor", "inboard_wall", "shoulder_wall"), field="peel_mid_peak"):
    best = (-1e9, None, None)
    for key, lines in rows.items():
        for tag in line_keys:
            if tag in lines and lines[tag][field] > best[0]:
                best = (lines[tag][field], key, tag)
    return best


def main():
    from concurrent.futures import ProcessPoolExecutor
    combos = [(t, fit, E_a, walls, 2, "7075") for t in (0.02, 0.05, 0.08) for fit in (0.0, 0.02) for E_a in (2.0, 3.0)
              for walls in ("bonded", "free")]
    with ProcessPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_combo, combos))
    # worst combo by mid-layer peel (per N/mm), then 3-level convergence on it and on the nominal combo
    worst = max(results, key=lambda r: _worst(r["per_Nmm"])[0])
    nominal = next(r for r in results if (r["t"], r["fit"], r["E_a"], r["walls"]) == (0.05, 0.0, 3.0, "bonded"))
    worst_free = max((r for r in results if r["walls"] == "free"), key=lambda r: _worst(r["per_Nmm"])[0])
    nominal_free = next(r for r in results if (r["t"], r["fit"], r["E_a"], r["walls"]) == (0.05, 0.0, 3.0, "free"))
    conv_jobs = []
    for r in (worst, nominal, worst_free, nominal_free):
        for lv in (1, 2, 3):
            conv_jobs.append((r["t"], r["fit"], r["E_a"], r["walls"], lv, "7075"))
        conv_jobs.append((r["t"], r["fit"], r["E_a"], r["walls"], 2, "rigid"))
    with ProcessPoolExecutor(max_workers=4) as ex:
        conv = list(ex.map(run_combo, conv_jobs))
    wink = {f"{r['t']}_{r['fit']}_{r['E_a']}": winkler(r["t"], r["fit"], r["E_a"], 2) for r in (worst, nominal)}
    summary = {"model": __doc__.split("\n\n")[1], "W_mm": W, "N_ns_env_N": {f"{k[0]}N_mu{k[1]}": v for k, v in N_NS.items()},
               "tilt_factor": {f"{th * 1e3:.1f}mrad": round(tilt_factor(1011.5, th), 3) for th in (0.002, 0.0056)},
               "combos": [], "convergence": [], "winkler": {}}

    def scale(val, F, mu):
        return val * N_NS[(F, mu)] / W

    for r in results + conv:
        rec = {k: r[k] for k in ("t", "fit", "E_a", "walls", "level", "substrate", "n_nodes", "n_cells")}
        for F in (517, 600):
            for mu in (0.05, 0.15, 0.30):
                sub = {k: v for k, v in r["per_Nmm"].items() if f"_mu{mu}_" in k}
                for field in ("peel_mid_peak", "peel_peak_away", "peel_peak_cell", "comp_peak_away", "comp_peak_cell",
                              "shear_peak_away", "shear_peak_cell", "tension_len_mid"):
                    v, key, tag = _worst(sub, field=field)
                    rec[f"{F}N_mu{mu}_{field}"] = round(v if field == "tension_len_mid" else scale(v, F, mu), 2)
                    rec[f"{F}N_mu{mu}_{field}_at"] = f"{key} {tag}"
                    for ln in ("deep_floor", "tip_floor", "inboard_wall", "shoulder_wall"):
                        v, key, _ = _worst(sub, line_keys=(ln,), field=field)
                        if key is None:
                            continue
                        rec[f"{F}N_mu{mu}_{ln}_{field}"] = round(v if field == "tension_len_mid" else scale(v, F, mu), 2)
                        rec[f"{F}N_mu{mu}_{ln}_{field}_at"] = key
        (summary["convergence"] if r in conv else summary["combos"]).append(rec)
    for k, res in wink.items():
        summary["winkler"][k] = {f"600N_mu0.3": round(max(v for kk, v in res.items() if "_mu0.3_" in kk) * N_NS[(600, 0.30)] / W, 2),
                                 f"517N_mu0.3": round(max(v for kk, v in res.items() if "_mu0.3_" in kk) * N_NS[(517, 0.30)] / W, 2)}
    summary["worst_combo"] = {k: worst[k] for k in ("t", "fit", "E_a", "walls")}
    summary["worst_combo_walls_free"] = {k: worst_free[k] for k in ("t", "fit", "E_a", "walls")}
    summary["per_case_worst_combo_level2"] = {k: {tag: {kk: round(vv * N_NS[(600, 0.30)] / W, 2) if kk != "tension_len_mid" and kk != "peel_mid_at" else round(vv, 3)
                                                        for kk, vv in d.items()} for tag, d in v.items()}
                                              for k, v in worst["per_Nmm"].items() if "_mu0.3_" in k}
    OUT.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"worst_combo": summary["worst_combo"], "tilt": summary["tilt_factor"], "winkler": summary["winkler"]}, indent=1))
    for rec in summary["convergence"]:
        print({k: rec[k] for k in ("t", "fit", "E_a", "walls", "level", "substrate", "n_nodes")},
              {k: rec[k] for k in rec if k.startswith("600N_mu0.3_") and not k.endswith("_at")})


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "one":
        import time
        t0 = time.time()
        r = run_combo((0.05, 0.0, 3.0, "bonded", int(sys.argv[2]) if len(sys.argv) > 2 else 1, "7075"))
        print("nodes", r["n_nodes"], "cells", r["n_cells"], round(time.time() - t0, 1), "s")
        v, key, tag = _worst(r["per_Nmm"])
        print("worst mid peel per N/mm", v, key, tag, "-> 600N mu0.3 MPa", v * 1011.5 / W)
        for key in ("s-0.015_mu0.3_f+1", "s1.345_mu0.3_f+1", "s-0.015_mu0.3_f-1"):
            print(key, {tag: {k: round(x * 1011.5 / W, 2) if k not in ("tension_len_mid", "peel_mid_at") else round(x, 3) for k, x in d.items()} for tag, d in r["per_Nmm"][key].items()})
    else:
        main()
