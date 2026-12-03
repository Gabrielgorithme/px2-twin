"""TRIG-NUT: whole-nut 2D plane-strain FE with any insert / nut polygons and any contact faces.

Same physics, mesh rules and solver as TRIG-MFG (docs/trigger_mfg/mfg_nut_fe.py, itself TRIG-CHK2 pass 3): whole nut,
pin arc fixed where the pin pushes (mid-travel normal load), string force balancing the moment about the pivot, sear
load as the dowel Hertz patch at the 14 positions s -0.015..1.345 (N_ns = TRIG-FIX run maxima) with friction +-mu,
rigid frictionless unilateral contacts solved as an LCP on the condensed flexibility, glue counted as zero.
What is new: the two bodies and every contact face are inputs (Geometry objects from tn_geom.py), so the same code
runs every TRIG-NUT option; the nut body may be 7075 (mat 3) or steel (mat 4).
Loads simulated (2D twin, TRIG-FIX tables); stresses assumed (2D plane strain FE, rigid contact); nothing measured.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from scipy.sparse.linalg import splu
from shapely.geometry import Point
from shapely.prepared import prep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE, ROOT / "docs" / "trigger_mfg", ROOT / "docs" / "trigger_chk2", ROOT / "docs" / "trigger_v3"):
    sys.path.insert(0, str(p))

import nut_geom as NG  # noqa: E402
import chk2v3_metal_nut as M3  # noqa: E402
import chk2v2_peel_fullnut as FN  # noqa: E402
import chk2v2_sections_fe as SF  # noqa: E402
import mfg_nut_fe as MF  # noqa: E402

P = M3.P
T = M3.T_LAYER
W = M3.W
P.MAT.setdefault(4, (210e3, 0.29))          # steel nut body (TRIG-NUT steel options)


class GenNut(FN.FullNut):
    """Structured grid, cell-centre classification. Bodies: insert (mat_i) and nut (mat_n), nut kept >= T from the
    insert. sb/zb: grid break points; se/ze: exact coordinates restored after grading; layers: z rows split in nb."""

    def __init__(self, geo, level):
        self.geo = geo
        ins, nut = geo.ins_fe, geo.nut_fe
        self._ins = prep(ins) if ins is not None else None
        self._nut = prep(nut)
        self._near = prep(ins.buffer(0.999 * T, quad_segs=32)) if ins is not None else None
        b = nut.union(ins).bounds if ins is not None else nut.bounds
        self._lo, self._hi = (b[0] - 0.1, b[1] - 0.1), (b[2] + 0.1, b[3] + 0.1)
        self.t = self.t2 = self.tw = self.t_h = T
        self.E_a, self.walls, self.level, self.substrate, self.hook = 3.0, "bonded", level, "7075", "bonded"
        h_min, nb, _ = P.LEVELS[level]
        h_max = FN.H_MAX_FAR[level]
        sb, se, zb, ze, layers = geo.breaks(h_min)
        sb = list(sb) + [FN.PIV[0] - FN.R_BORE, FN.PIV[0] + FN.R_BORE, FN.STR[0]] + \
            [s + d for s in M3.S_TRAVEL for d in (-P.A_HZ, P.A_HZ)] + list(np.arange(-6.5, 1.6, 0.25))
        zb = list(zb) + [0.0, FN.PIV[1] - FN.R_BORE, FN.PIV[1] + FN.R_BORE, FN.STR[1]] + list(np.arange(-1.0, 4.8, 0.2))
        self.s = MF._with_breaks(P.graded(sb, self._lo[0], self._hi[0], h_min, h_max), se, h_min)
        z = MF._with_breaks(P.graded(zb, self._lo[1], self._hi[1], h_min, h_max), ze, h_min)
        for z0 in sorted(set(round(x, 9) for x in layers)):
            z = np.r_[z[(z <= z0 + 1e-9) | (z >= z0 + T - 1e-9)], np.linspace(z0, z0 + T, nb + 1)]
        self.z = np.unique(np.round(z, 9))
        self._cells()

    def _cells(self):
        super()._cells()
        if self._ins is not None:
            ins = np.unique(self.cells[self.mats == 1])
            touch = (self.mats == self.geo.mat_nut) & np.isin(self.cells, ins).any(axis=1)
            self.cells, self.mats, self.tags = self.cells[~touch], self.mats[~touch], self.tags[~touch]
        used = np.unique(self.cells)
        self.map = -np.ones(len(self.P), int)
        self.map[used] = np.arange(len(used))
        self.nodes = used
        self.Pu = self.P[used]

    def mat(self, s, z):
        if (s - FN.PIV[0]) ** 2 + (z - FN.PIV[1]) ** 2 < FN.R_BORE ** 2:
            return 0, None
        pt = Point(s, z)
        if self._ins is not None and self._ins.contains(pt):
            return 1, None
        if self._nut.contains(pt) and (self._near is None or not self._near.contains(pt)):
            return self.geo.mat_nut, None
        return 0, None


def straight_pairs(M, o, ci, ca, lo, hi, ins, al):
    nz = len(M.z)
    pairs, along = [], []
    if o == "z":
        ji, ja = M3._idx(M.z, ci), M3._idx(M.z, ca)
        assert ji is not None and ja is not None, (o, ci, ca)
        for i, sv in enumerate(M.s):
            if lo - 1e-9 <= sv <= hi + 1e-9:
                a, b = i * nz + ji, i * nz + ja
                if a in ins and b in al:
                    pairs.append((M.map[a], M.map[b]))
                    along.append(sv)
    else:
        ii, ia = M3._idx(M.s, ci), M3._idx(M.s, ca)
        assert ii is not None and ia is not None, (o, ci, ca)
        for j, zv in enumerate(M.z):
            if lo - 1e-9 <= zv <= hi + 1e-9:
                a, b = ii * nz + j, ia * nz + j
                if a in ins and b in al:
                    pairs.append((M.map[a], M.map[b]))
                    along.append(zv)
    return pairs, np.array(along)


def contact_lines(M, geo):
    ins = set(np.unique(M.cells[M.mats == 1]).tolist())
    al = set(np.unique(M.cells[M.mats == geo.mat_nut]).tolist())
    out = {}
    for name, c in geo.contacts().items():
        if c[0] == "arc":
            _, centre, r, angles = c
            L = arc_pairs(M, ins, al, centre, r, angles)
        else:
            o, ci, ca, (lo, hi), n = c
            pairs, along = straight_pairs(M, o, ci, ca, lo, hi, ins, al)
            e = np.r_[along[0], 0.5 * (along[1:] + along[:-1]), along[-1]] if len(along) else np.array([0.0])
            L = {"pairs": pairs, "along": along, "n": np.array(n, float),
                 "trib": np.diff(e) if len(along) else np.zeros(0), "g0": np.zeros(len(pairs))}
        if len(L["pairs"]):
            out[name] = L
    return out


def arc_pairs(M, ins, al, centre, r, angles, step=2.0):
    """Radial pairs between an insert arc R and a nut arc R + T (common centre), angles in deg (s, z plane);
    per-pair normal (radial outward, insert -> nut) and initial gap from the staircase."""
    cs, cz = centre
    Pu = M.P
    ci = np.array(sorted(ins))
    ca = np.array(sorted(al))
    di = np.hypot(Pu[ci, 0] - cs, Pu[ci, 1] - cz)
    da = np.hypot(Pu[ca, 0] - cs, Pu[ca, 1] - cz)
    h = float(np.min(np.diff(M.s)[np.abs(M.s[:-1] - cs) < r + 0.2]))
    bi = ci[(di > r - 1.5 * h) & (di <= r + 1e-9)]
    ba = ca[(da >= r + T - 1e-9) & (da < r + T + 1.5 * h)]
    pairs, along, normals, g0, used = [], [], [], [], set()
    a0, a1 = angles
    for th in np.radians(np.arange(a0, a1 + 0.01, step)):
        n = np.array([np.cos(th), np.sin(th)])
        pi_ = bi[np.argmin(np.hypot(*(Pu[bi] - (np.array([cs, cz]) + r * n)).T))]
        pa = ba[np.argmin(np.hypot(*(Pu[ba] - (np.array([cs, cz]) + (r + T) * n)).T))]
        if pa in used:
            continue
        used.add(pa)
        pairs.append((M.map[pi_], M.map[pa]))
        along.append(np.degrees(th))
        normals.append(n)
        g0.append(float((Pu[pa] - Pu[pi_]) @ n) - T)
    return {"pairs": pairs, "along": np.array(along), "n": np.array(normals),
            "trib": np.full(len(along), r * np.radians(step)), "g0": np.array(g0)}


class Problem(M3.Problem):
    def __init__(self, geo, level):
        M = GenNut(geo, level)
        self.M, self.geo = M, geo
        K = M3.assemble(M)
        self.lines = contact_lines(M, geo)
        ndof = 2 * len(M.Pu)
        C, meta = MF.c_matrix(self.lines, ndof)
        self.C, self.meta, self.m = C, meta, len(meta)
        if self.m:
            K = K + M3.K_REG * (C.T @ C)
        self.fn, self.ft = [], []
        for sc in M3.S_TRAVEL:
            self.fn.append(M.balanced(M.face_load(sc, "n"))[0])
            self.ft.append(M.balanced(M.face_load(sc, "t"))[0])
        f0 = self.fn[len(M3.S_TRAVEL) // 2]
        Fs = np.array([f0[0::2].sum(), f0[1::2].sum()])
        rdir = -Fs / np.linalg.norm(Fs)
        d = M.Pu - FN.PIV
        rr = np.hypot(d[:, 0], d[:, 1])
        on = (np.abs(rr - FN.R_BORE) < 0.6 * (M.s[1] - M.s[0] + 0.2)) & (rr < FN.R_BORE + 0.25)
        fixed = np.where(on & ((d @ rdir) / np.maximum(rr, 1e-12) > 0.5))[0]
        fd = np.r_[2 * fixed, 2 * fixed + 1]
        self.free = np.setdiff1d(np.arange(ndof), fd)
        self.K = K
        self.lu = splu(K[self.free][:, self.free].tocsc())
        self.ndof = ndof
        if self.m:
            Cf = C[:, self.free].toarray()
            Z = np.zeros((len(self.free), C.shape[0]))
            for j0 in range(0, C.shape[0], 200):
                Z[:, j0:j0 + 200] = self.lu.solve(np.ascontiguousarray(Cf[j0:j0 + 200].T))
            self.G = Cf @ Z
            del Z
            self.Cf = Cf
            self.dn = np.array([Cf @ self.lu.solve(f[self.free]) for f in self.fn])
            self.dt = np.array([Cf @ self.lu.solve(f[self.free]) for f in self.ft])

    def gaps(self, g):
        return np.array([g.get(name, 0.0) + self.lines[name]["g0"][k] for name, k in self.meta])

    def solve_case(self, k, scale, mu, fdir, g, mode="free"):
        if not self.m:
            return np.zeros(0), np.zeros(0), np.zeros(0), None
        return super().solve_case(k, scale, mu, fdir, g, mode)

    def displacement(self, k, scale, mu, fdir, lam, lam_t):
        f = scale * (self.fn[k] + fdir * mu * self.ft[k])
        u = np.zeros(self.ndof)
        rhs = f[self.free] + (self.Cf.T @ np.r_[lam, lam_t] if self.m else 0.0)
        u[self.free] = self.lu.solve(rhs)
        return u

    def line_forces(self, lam):
        out, i0 = {}, 0
        for name, L in self.lines.items():
            n = len(L["pairs"])
            lm = lam[i0:i0 + n]
            R = float(lm.sum()) * W
            cl = lm > 1e-9 * max(lm.max(), 1e-30) if n else np.zeros(0, bool)
            out[name] = {"R_N": round(R, 2), "contact": [round(float(L["along"][cl].min()), 4),
                                                         round(float(L["along"][cl].max()), 4)] if R > 1e-6 else None}
            i0 += n
        return out


def nut_stress(pb, u, mat=None):
    """Cell centres (local), von Mises, max principal of the nut body cells."""
    M = pb.M
    mat = mat or pb.geo.mat_nut
    sel = np.where(M.mats == mat)[0]
    X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
    vm, smin, smax = SF.cell_stress(M, u, sel, P.MAT[mat][1])
    return X, vm, smax, smin


def contact_nodes(pb):
    if not pb.m:
        return np.zeros((0, 2))
    return np.array([pb.M.Pu[a] for L in pb.lines.values() for (_, a) in L["pairs"]])
