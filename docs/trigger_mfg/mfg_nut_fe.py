"""TRIG-MFG: TRIG-CHK2 pass 3's metal-only retention check of the nut catch insert, re-run on the end-mill pocket.

Same physics and solver as docs/trigger_chk2/chk2v3_metal_nut.py (whole 7075 nut, pin arc, balancing string force,
dowel Hertz patch at 14 positions s -0.015..1.345, friction +-mu, N_ns = TRIG-FIX run maxima, rigid frictionless
unilateral contacts solved as an LCP on the condensed flexibility, glue counted as zero, the insert free to settle in
its clearances). The only change is the geometry input: the two bodies come from docs/trigger_mfg/nut_geom.py as
polygons (true arcs, cell-centre classification) instead of pass 3's hard-coded rectangles, so the same code runs

  old  TRIG-FIX + P3-3 (pass 3's geometry; reference, to show this code reproduces pass 3), and
  new  TRIG-MFG (heel 1.85, step 0.45, R0.6 / R0.8 pocket corners, 0.15 chamfers).

Contacts (insert face / 7075 face, 0.02 geometric layer, clearances as gap sets): deep floor, tip floor, hook face,
shoulder, riser (hook end face; the inboard stop, DESIGN P3-3), and on `old` the inboard wall. Only straight faces
carry contact pairs; every arc is clear by construction (checked in nut_geom.checks).
Stresses: insert tip (catch-face side, as pass 3's `tip_away`) and rebate root, dry, on identical meshes for old and new:
their new/old ratio carries pass 3's absolute values over. 7075 sections: von Mises / max principal in boxes.

    python docs/trigger_mfg/mfg_nut_fe.py old:1 new:1 new:2     -> docs/trigger_mfg/mfg_nut_fe.json
Loads simulated (2D twin, TRIG-FIX tables); stresses assumed (2D plane strain FE, rigid contact); nothing measured.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse.linalg import splu
from shapely.geometry import Point
from shapely.prepared import prep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "trigger_chk2"))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import nut_geom as NG  # noqa: E402
import chk2v3_metal_nut as M3  # noqa: E402
import chk2v2_peel_fullnut as FN  # noqa: E402

P = M3.P
T = M3.T_LAYER
W = M3.W
OUT = HERE / "mfg_nut_fe.json"
GEOMS = {"old": NG.OLD, "new": NG.NEW, "newB": NG.NEWB, "newC": NG.NEWC, "newD": NG.NEWD}


def _with_breaks(grid, exact, h_min):
    """P.graded drops a break point when its segment is 1.5-2 h_min long: put the exact contact coordinates back,
    removing grid lines closer than h_min / 4 to them."""
    exact = np.array(sorted(set(round(float(b), 9) for b in exact)))
    keep = np.array([np.min(np.abs(exact - x)) > h_min / 4 for x in grid])
    return np.unique(np.round(np.r_[grid[keep], exact], 9))


def _breakpoints(g, h_min):
    """(s breaks, exact s, z breaks, exact z, bond-layer rows) of the mesh for geometry g."""
    if "c_e" in g:
        (cs, cz), r = NG.b_centre(g)
        zd = g["z_deep"]
        sb = [NG.S_SH, NG.S_SH + T, NG.S_SH + 0.15 + T, NG.S_SH + 0.12, NG.S_CH, NG.S_OUT, cs, NG.S_HOOK - 0.05,
              NG.S_SH - 2 * g["r_rel"], FN.PIV[0] - FN.R_BORE, FN.PIV[0] + FN.R_BORE, FN.STR[0], g["s_e"],
              g["s_e"] + g["c_e"]]
        se = list(sb)
        sb += [s + d for s in M3.S_TRAVEL for d in (-P.A_HZ, P.A_HZ)] +             list(np.arange(-6.5, 1.6, 0.25)) + list(np.arange(g["s_e"] - 0.1, cs + 0.3, h_min)) +             list(np.arange(NG.S_SH - 1.3, NG.S_SH + 0.3, 0.1)) + list(np.arange(NG.S_SH - 0.7, NG.S_SH + 0.05, h_min))
        zb = [0.0, -T, NG.Z_TIP, NG.Z_TIP + T, 0.92, 0.97, zd, zd + T, cz, FN.PIV[1] - FN.R_BORE,
              FN.PIV[1] + FN.R_BORE, FN.STR[1]]
        ze = list(zb)
        zb += list(np.arange(-1.0, 3.6, 0.2)) + list(np.arange(-0.1, zd + 0.1, h_min))
        return sb, se, zb, ze, [NG.Z_TIP, zd, -T]
    zs, zd = g["z_step"], g["z_deep"]
    sb = [NG.S_SH, NG.S_SH + T, NG.S_SH + 0.15, NG.S_SH + 0.12, NG.S_CH, NG.S_OUT, NG.S_HOOK, NG.S_HOOK - T,
          NG.S_HOOK - 0.15, NG.S_HOOK - 0.12, g["s_ie"], g["s_ie"] - T, g["s_e"], FN.PIV[0] - FN.R_BORE,
          FN.PIV[0] + FN.R_BORE, FN.STR[0]]
    se = list(sb)
    sb += [s + d for s in M3.S_TRAVEL for d in (-P.A_HZ, P.A_HZ)] +         list(np.arange(-6.5, 1.6, 0.25)) + list(np.arange(g["s_e"], NG.S_HOOK, 0.1)) +         list(np.arange(NG.S_SH - 0.8, NG.S_SH + 0.3, 0.1))
    zb = [0.0, zs, zs - T, zs - 0.15, zs - 0.12, NG.Z_TIP, NG.Z_TIP + T, 0.92, 0.95, zd, zd + T, zd - 0.65,
          zd - 0.6, FN.PIV[1] - FN.R_BORE, FN.PIV[1] + FN.R_BORE, FN.STR[1]]
    ze = list(zb)
    zb += list(np.arange(-1.0, 3.6, 0.2)) + list(np.arange(zs, zd, 0.1))
    return sb, se, zb, ze, [NG.Z_TIP, zd, zs - T]


class PolyNut(FN.FullNut):
    """Whole nut, steel insert and 7075 body from polygons; 7075 kept >= T from the insert everywhere.
    common: a second geometry whose mesh lines are added (identical grids for a like-for-like stress ratio)."""

    def __init__(self, g, level, common=None):
        self.g = g
        ins, nut = NG.bodies(g, T)
        self._ins, self._nut, self._near = prep(ins), prep(nut), prep(ins.buffer(0.999 * T, quad_segs=32))
        b = nut.union(ins).bounds
        if common is not None:
            i2, n2 = NG.bodies(common, T)
            b2 = n2.union(i2).bounds
            b = (min(b[0], b2[0]), min(b[1], b2[1]), max(b[2], b2[2]), max(b[3], b2[3]))
        self._lo, self._hi = (b[0] - 0.1, b[1] - 0.1), (b[2] + 0.1, b[3] + 0.1)
        self.t = self.t2 = self.tw = self.t_h = T
        self.E_a, self.walls, self.level, self.substrate, self.hook = 3.0, "bonded", level, "7075", "bonded"
        h_min, nb, _ = P.LEVELS[level]
        h_max = FN.H_MAX_FAR[level]
        bps = [_breakpoints(g, h_min)] + ([_breakpoints(common, h_min)] if common is not None else [])
        sb, se, zb, ze, layers = ([x for bp in bps for x in bp[i]] for i in range(5))
        self.s = _with_breaks(P.graded(sb, self._lo[0], self._hi[0], h_min, h_max), se, h_min)
        z = _with_breaks(P.graded(zb, self._lo[1], self._hi[1], h_min, h_max), ze, h_min)
        for z0 in sorted(set(round(x, 9) for x in layers)):              # nb rows across each floor layer
            z = np.r_[z[(z <= z0 + 1e-9) | (z >= z0 + T - 1e-9)], np.linspace(z0, z0 + T, nb + 1)]
        self.z = np.unique(np.round(z, 9))
        self._cells()

    def _cells(self):
        super()._cells()
        ins = np.unique(self.cells[self.mats == 1])
        touch = (self.mats == 3) & np.isin(self.cells, ins).any(axis=1)   # staircase corners: drop the 7075 cell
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
        if self._ins.contains(pt):
            return 1, None
        if self._nut.contains(pt) and not self._near.contains(pt):
            return 3, None
        return 0, None


def contact_spec(g):
    """name: (orientation, insert coord, 7075 coord, along range on the straight overlap, normal insert->7075)."""
    zs, zd = g["z_step"], g["z_deep"]
    lo_end = g["r_ilo"] or g["ch_i"]
    lo_top = g["r_i"] or g["ch_i"]
    tip_lo = NG.S_SH + (g["notch"][0] if g["notch"] else g["c_tip"]) + T
    sh_lo = 0.92 if g["notch"] else NG.Z_TIP + g["c_tip"] + T
    edge = max(g["c_hook"], NG.R_ROOT)
    out = {"deep_floor": ("z", zd, zd + T, (g["s_ie"] + lo_end, NG.S_SH - g["r_is"]), (0.0, 1.0)),
           "tip_floor": ("z", NG.Z_TIP, NG.Z_TIP + T, (tip_lo, NG.S_CH), (0.0, 1.0)),
           "hook_face": ("z", zs, zs - T, (g["s_ie"] + lo_top, NG.S_HOOK - edge - (T if g["c_hook"] > NG.R_ROOT else 0)),
                         (0.0, -1.0)),
           "shoulder": ("s", NG.S_SH, NG.S_SH + T, (sh_lo, zd - g["r_is"]), (1.0, 0.0)),
           "riser": ("s", NG.S_HOOK, NG.S_HOOK - T, (0.0, zs - edge - (T if g["c_hook"] > NG.R_ROOT else 0)),
                     (-1.0, 0.0))}
    if g["name"] == "old":
        out["inboard_wall"] = ("s", g["s_ie"], g["s_ie"] - T, (zs + 0.30, zd - 0.30), (-1.0, 0.0))
    return out


def contact_spec_b(g):
    (cs, cz), r = NG.b_centre(g)
    zd = g["z_deep"]
    if g.get("r_sh"):
        rs = g["r_sh"]
        return {"deep_floor": ("z", zd, zd + T, (cs, NG.S_SH - rs), (0.0, 1.0)),
                "tip_floor": ("z", NG.Z_TIP, NG.Z_TIP + T, (NG.S_SH + g["c_tip"] + T, NG.S_CH), (0.0, 1.0)),
                "hook_face": ("z", 0.0, -T, (cs, NG.S_HOOK - g["hook_break"]), (0.0, -1.0))}
    return {"deep_floor": ("z", zd, zd + T, (cs, NG.S_SH - 2 * g["r_rel"]), (0.0, 1.0)),
            "tip_floor": ("z", NG.Z_TIP, NG.Z_TIP + T, (NG.S_SH + g["c_tip"] + T, NG.S_CH), (0.0, 1.0)),
            "hook_face": ("z", 0.0, -T, (cs, NG.S_HOOK - g["hook_break"]), (0.0, -1.0)),
            "shoulder": ("s", NG.S_SH, NG.S_SH + T, (NG.Z_TIP + g["c_tip"] + T, zd), (1.0, 0.0))}


def arc_pairs(M, g, ins, al, centre=None, r=None, angles=None):
    """Radial node pairs on the round inboard end (insert arc R, 7075 arc R + T, common centre), excluding the two
    tangent ends already carried by the hook face and the deep floor. Per-pair normal (radial, insert -> 7075) and
    per-pair initial gap g0 = radial separation - T (staircase offsets)."""
    if centre is None:
        (cs, cz), r = NG.b_centre(g)
        angles = (95.0, 265.0)
        side = lambda P_: P_[:, 0] < cs - 1e-9
    else:
        cs, cz = centre
        side = lambda P_: (P_[:, 0] > cs + 1e-9) & (P_[:, 1] > cz + 1e-9)
    Pu = M.P
    cand_i = np.array(sorted(ins))
    cand_a = np.array(sorted(al))
    di = np.hypot(Pu[cand_i, 0] - cs, Pu[cand_i, 1] - cz)
    da = np.hypot(Pu[cand_a, 0] - cs, Pu[cand_a, 1] - cz)
    h = float(np.min(np.diff(M.s)[np.abs(M.s[:-1] - cs) < r + 0.2])) if True else 0.02
    bi = cand_i[(di > r - 1.5 * h) & (di <= r + 1e-9) & side(Pu[cand_i])]
    ba = cand_a[(da >= r + T - 1e-9) & (da < r + T + 1.5 * h) & side(Pu[cand_a])]
    pairs, along, normals, g0 = [], [], [], []
    used_a = set()
    for th in np.radians(np.arange(angles[0], angles[1] + 0.01, 2.0)):
        n = np.array([np.cos(th), np.sin(th)])
        pi_ = bi[np.argmin(np.hypot(*(Pu[bi] - (np.array([cs, cz]) + r * n)).T))]
        pa = ba[np.argmin(np.hypot(*(Pu[ba] - (np.array([cs, cz]) + (r + T) * n)).T))]
        if pa in used_a:
            continue
        used_a.add(pa)
        pairs.append((M.map[pi_], M.map[pa]))
        along.append(np.degrees(th))
        normals.append(n)
        g0.append(float((Pu[pa] - Pu[pi_]) @ n) - T)
    along = np.array(along)
    trib = np.full(len(along), r * np.radians(2.0))
    return {"pairs": pairs, "along": along, "n": np.array(normals), "trib": trib, "g0": np.array(g0)}


def contact_lines(M, g):
    nz = len(M.z)
    ins, al = M3.node_sets(M)
    out = {}
    spec = contact_spec_b(g) if "c_e" in g else contact_spec(g)
    for name, (o, ci, ca, (lo, hi), n) in spec.items():
        pairs, along = [], []
        if o == "z":
            ji, ja = M3._idx(M.z, ci), M3._idx(M.z, ca)
            for i, sv in enumerate(M.s):
                if lo - 1e-9 <= sv <= hi + 1e-9:
                    a, b = i * nz + ji, i * nz + ja
                    if a in ins and b in al:
                        pairs.append((M.map[a], M.map[b]))
                        along.append(sv)
        else:
            ii, ia = M3._idx(M.s, ci), M3._idx(M.s, ca)
            for j, zv in enumerate(M.z):
                if lo - 1e-9 <= zv <= hi + 1e-9:
                    a, b = ii * nz + j, ia * nz + j
                    if a in ins and b in al:
                        pairs.append((M.map[a], M.map[b]))
                        along.append(zv)
        along = np.array(along)
        e = np.r_[along[0], 0.5 * (along[1:] + along[:-1]), along[-1]] if len(along) else np.array([0.0])
        out[name] = {"pairs": pairs, "along": along, "n": np.array(n), "trib": np.diff(e) if len(along) else
                     np.zeros(0), "g0": np.zeros(len(pairs))}
    if "c_e" in g:
        out["end_round"] = arc_pairs(M, g, ins, al)
    if g.get("r_sh"):
        rs = g["r_sh"]
        out["shoulder_arc"] = arc_pairs(M, g, ins, al, centre=(NG.S_SH - rs, g["z_deep"] - rs), r=rs,
                                        angles=(2.0, 88.0))
    return out


def c_matrix(lines, ndof):
    """As chk2v3_metal_nut.c_matrix, with a per-pair normal where L["n"] is an (npairs, 2) array."""
    from scipy.sparse import coo_matrix
    rows, cols, vals, meta = [], [], [], []
    r = 0
    for kind in ("n", "t"):
        for name, L in lines.items():
            N = np.atleast_2d(L["n"])
            for k, (pi, pa) in enumerate(L["pairs"]):
                n = N[k] if len(N) > 1 else N[0]
                if kind == "t":
                    n = np.array([-n[1], n[0]])
                for d in (0, 1):
                    rows += [r, r]
                    cols += [2 * pa + d, 2 * pi + d]
                    vals += [n[d], -n[d]]
                if kind == "n":
                    meta.append((name, k))
                r += 1
    return coo_matrix((vals, (rows, cols)), shape=(r, ndof)).tocsr(), meta


class Problem(M3.Problem):
    def __init__(self, g, level, common=None):
        M = PolyNut(g, level, common)
        self.M = M
        K = M3.assemble(M)
        self.lines = contact_lines(M, g)
        ndof = 2 * len(M.Pu)
        C, meta = c_matrix(self.lines, ndof)
        self.C, self.meta, self.m = C, meta, len(meta)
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
        Cf = C[:, self.free].toarray()
        Z = np.zeros((len(self.free), C.shape[0]))
        for j0 in range(0, C.shape[0], 200):
            Z[:, j0:j0 + 200] = self.lu.solve(np.ascontiguousarray(Cf[j0:j0 + 200].T))
        self.G = Cf @ Z
        del Z
        self.Cf = Cf
        self.dn = np.array([Cf @ self.lu.solve(f[self.free]) for f in self.fn])
        self.dt = np.array([Cf @ self.lu.solve(f[self.free]) for f in self.ft])
        self.ndof = ndof


def gap_sets(g):
    base = {}
    if "c_e" in g:
        for gt, gd in ((0.0, 0.0), (0.0, 0.01), (0.0, 0.02)):        # tip floor first (TRIG-MFG fit): heel 0-0.02 low
            for gh in (0.0, 0.02):
                for ge in (0.0, 0.02):
                    base[f"tip{gt}_deep{gd}_hook{gh}_end{ge}"] = {"tip_floor": gt, "deep_floor": gd, "hook_face": gh,
                                                                  "shoulder": 0.0, "shoulder_arc": 0.0,
                                                                  "end_round": ge}
        return base
    for gt, gd in ((0.0, 0.0), (0.01, 0.0), (0.02, 0.0), (0.0, 0.01)):
        for gh in (0.0, 0.02):
            gs = {"tip_floor": gt, "deep_floor": gd, "hook_face": gh, "shoulder": 0.0, "riser": 0.0}
            if g["name"] == "old":
                gs["inboard_wall"] = 0.04                       # P3-3: riser is the stop, inboard end clear
            base[f"tip{gt}_deep{gd}_hook{gh}"] = gs
    return base


SECTIONS_LOCAL = {   # (s0, z0, s1, z1) in the local frame
    "pocket end to bore": (-4.6, -1.2, -2.9, 1.3),
    "hook over the heel": (-3.6, -0.6, -2.9, 0.46),
    "floor lip, inboard end (pocket end to outline)": (-5.2, 1.2, -3.0, 4.6),
    "floor lip, under the deep floor": (-3.0, 1.2, -1.6, 4.9),
    "shoulder region to the R8 periphery": (-1.6, 0.9, 0.3, 3.8),
    "under the tip floor": (0.3, 0.8, 1.4, 2.6),
}
BORE_LIG_B = (-189.3, 14.8, -187.3, 17.2)          # pass 2/3 box, notch to bore


def stresses_and_sections(pb, g):
    M = pb.M
    rc = np.array([NG.S_SH, NG.Z_TIP + NG.R_ROOT])
    sel = np.where(M.mats == 3)[0]
    X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
    XB = NG.C_NS + X[:, :1] * NG.T_OUT - X[:, 1:] * NG.D_NS
    cn = np.array([M.Pu[a] for L in pb.lines.values() for (_, a) in L["pairs"]])
    dmin = np.min(np.hypot(X[:, None, 0] - cn[None, :, 0], X[:, None, 1] - cn[None, :, 1]), axis=1)
    excl = (np.hypot(*(XB - NG.PIV_B).T) < FN.R_BORE + 0.3) | (dmin < 0.1)
    boxes = {k: (X[:, 0] >= v[0]) & (X[:, 0] <= v[2]) & (X[:, 1] >= v[1]) & (X[:, 1] <= v[3])
             for k, v in SECTIONS_LOCAL.items()}
    x0, z0, x1, z1 = BORE_LIG_B
    boxes["bore ligament (notch to bore, pass 2/3 box)"] = (XB[:, 0] >= x0) & (XB[:, 0] <= x1) & \
        (XB[:, 1] >= z0) & (XB[:, 1] <= z1)
    import chk2v2_sections_fe as SF
    rows, sec = [], {}
    for F, mu in ((517, 0.3), (600, 0.3)):
        scale = M3.N_NS[(F, mu)] / W
        for k, sc in enumerate(M3.S_TRAVEL):
            for fdir in (+1, -1):
                fit = (("all_zero", {}), ("deep_low_0.02", {"deep_floor": 0.02})) if "c_e" in g else                     (("all_zero", {}), ("tip_low_0.02", {"tip_floor": 0.02}))
                for gname, gs in fit:
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, mu, fdir, gs, "free")
                    u = pb.displacement(k, scale, mu, fdir, lam, lam_t)
                    Xs, p1, _ = pb.stresses(u, 1)
                    d = np.hypot(*(Xs - rc).T)
                    away = (Xs[:, 0] > NG.S_SH) & (np.abs(Xs[:, 0] - sc) > 0.25) & (d > 0.24)
                    ia = int(np.argmax(np.where(away, p1, -1e9)))
                    fc = np.array([NG.S_SH + NG.R_ROOT, NG.Z_TIP + NG.R_ROOT])
                    dfc = np.hypot(*(Xs - fc).T)
                    arc = (dfc > NG.R_ROOT - 1e-9) & (dfc < NG.R_ROOT + 0.05) & (Xs[:, 0] < fc[0]) & (Xs[:, 1] < fc[1])
                    rows.append({"F": F, "mu": mu, "s": sc, "fdir": fdir, "gaps": gname,
                                 "tip_away_MPa": round(float(p1[ia]), 1),
                                 "tip_away_at": [round(float(Xs[ia, 0]), 3), round(float(Xs[ia, 1]), 3)],
                                 "root_MPa": round(float(p1[d < 0.15].max()), 1),
                                 "root_fillet_MPa": round(float(p1[arc].max()), 1) if arc.any() else None})
                    if F != 600:
                        continue
                    vm, smin, smax = SF.cell_stress(M, u, sel, 0.33)
                    for name, m in boxes.items():
                        mm = m & ~excl
                        if mm.sum() == 0:
                            continue
                        b = sec.setdefault(name, {"vm_max": 0.0, "vm_p95": 0.0, "s1_max": 0.0, "cells": int(mm.sum())})
                        b["vm_max"] = max(b["vm_max"], round(float(vm[mm].max()), 1))
                        b["vm_p95"] = max(b["vm_p95"], round(float(np.percentile(vm[mm], 95)), 1))
                        b["s1_max"] = max(b["s1_max"], round(float(smax[mm].max()), 1))
    summ = {}
    for F in (517, 600):
        sub = [r for r in rows if r["F"] == F]
        ta = max(sub, key=lambda r: r["tip_away_MPa"])
        summ[str(F)] = {"tip_away_max_MPa": ta["tip_away_MPa"], "at": ta["tip_away_at"], "s_c": ta["s"],
                        "gaps": ta["gaps"], "root_max_MPa": max(r["root_MPa"] for r in sub),
                        "root_max_s_le_0.6_MPa": max(r["root_MPa"] for r in sub if r["s"] <= 0.6 + 1e-9),
                        "root_fillet_max_MPa": max((r["root_fillet_MPa"] or 0) for r in sub)}
    return summ, sec


COMMON = {"old": "newD", "newD": "old"}


def run_tip(job):
    """Insert tip / root stress only, on the common old+newD grid (identical mesh lines for both geometries)."""
    gname, level = job[:2]
    pb = Problem(GEOMS[gname], level, GEOMS[COMMON[gname]])
    summ, sec = stresses_and_sections(pb, GEOMS[gname])
    return {"geom": gname, "level": level, "grid": f"common {gname}+{COMMON[gname]}", "n_nodes": int(len(pb.M.Pu)),
            "n_s": int(len(pb.M.s)), "n_z": int(len(pb.M.z)), "insert_stress": summ, "sections_600_0.3": sec}


def run(job):
    if len(job) > 2:
        return run_tip(job)
    gname, level = job
    g = GEOMS[gname]
    pb = Problem(g, level)
    M = pb.M
    res = {"geom": gname, "level": level, "n_nodes": int(len(M.Pu)),
           "pairs": {k: len(v["pairs"]) for k, v in pb.lines.items()},
           "spans": {k: [round(float(v["along"].min()), 4), round(float(v["along"].max()), 4)]
                     for k, v in pb.lines.items() if len(v["along"])}}
    cases = []
    for F, mu in sorted(M3.N_NS):
        scale = M3.N_NS[(F, mu)] / W
        for gsn, gs in gap_sets(g).items():
            for k, sc in enumerate(M3.S_TRAVEL):
                for fdir in (+1, -1):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, mu, fdir, gs, "free")
                    rep = {}
                    i0 = 0
                    for name, L in pb.lines.items():
                        n = len(L["pairs"])
                        lm = lam[i0:i0 + n]
                        R = float(lm.sum()) * W
                        cl = lm > 1e-9 * max(lm.max(), 1e-30) if n else np.zeros(0, bool)
                        rep[name] = {"R_N": round(R, 2),
                                     "contact": [round(float(L["along"][cl].min()), 4),
                                                 round(float(L["along"][cl].max()), 4)] if R > 1e-6 else None}
                        i0 += n
                    cases.append({"F": F, "mu": mu, "gaps": gsn, "s": sc, "fdir": fdir, "lines": rep,
                                  "lcp_viol_um": round(float(max(0.0, -w.min()) * 1e3), 5),
                                  "balance_rel": round(M3.insert_balance(pb, k, scale, mu, fdir, lam, lam_t), 6)})
    summ = {}
    for F, mu in sorted(M3.N_NS):
        sub = [c for c in cases if c["F"] == F and c["mu"] == mu]
        row = {"N_ns": M3.N_NS[(F, mu)]}
        for ln in pb.lines:
            best = max(sub, key=lambda c: c["lines"][ln]["R_N"])
            row[ln] = {"R_N_max": best["lines"][ln]["R_N"], "at": [best["gaps"], best["s"], best["fdir"]],
                       "contact_at_Rmax": best["lines"][ln]["contact"]}
        row["lcp_viol_um_max"] = max(c["lcp_viol_um"] for c in sub)
        row["balance_rel_max"] = max(c["balance_rel"] for c in sub)
        summ[f"{F}_{mu}"] = row
    res["summary"] = summ
    res["insert_stress"], res["sections_600_0.3"] = stresses_and_sections(pb, g)
    return res


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(a.split(":")[0], int(a.split(":")[1]), *a.split(":")[2:]) for a in argv] or [("old", 1), ("newD", 1)]
    with ProcessPoolExecutor(max_workers=min(4, len(jobs))) as ex:
        allres = list(ex.map(run, jobs))
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    out = {"doc": __doc__.split("\n\n")[0], "W_mm": W, "S_travel": M3.S_TRAVEL,
           "N_ns_run_max_N": {f"{k[0]}_{k[1]}": v for k, v in M3.N_NS.items()},
           "checks": {k: NG.checks(g) for k, g in GEOMS.items()},
           "flats_worst_mm": {k: NG.flats(g) for k, g in GEOMS.items()}, "runs": old.get("runs", {})}
    out["tip_common_grid"] = old.get("tip_common_grid", {})
    for r in allres:
        if "grid" in r:
            out["tip_common_grid"][f"{r['geom']}_L{r['level']}"] = r
        else:
            out["runs"][f"{r['geom']}_L{r['level']}"] = r
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for key, r in out["tip_common_grid"].items():
        print(key, r["grid"], r["n_nodes"], r["insert_stress"])
    for key, r in out["runs"].items():
        print(key, r["n_nodes"], r["pairs"], r["spans"])
        for k in ("600_0.3", "517_0.3"):
            v = r["summary"][k]
            print(" ", k, {ln: (v[ln]["R_N_max"], v[ln]["contact_at_Rmax"]) for ln in r["pairs"]},
                  v["lcp_viol_um_max"], v["balance_rel_max"])
        print("  insert", r["insert_stress"])
        for name, b in r["sections_600_0.3"].items():
            print("  ", name, b)


if __name__ == "__main__":
    main(sys.argv[1:])
