"""TRIG-CHK2 pass 3: metal-only retention of the trigger release block (DESIGN_LOCK section 3, R9c retired 12-03).

Glue counted as ZERO. Same whole-trigger 2D model as chk2v2_peel_block.py (exact O1 block polygon, generated 7075
trigger, pin arc, finger at the groove balancing the moment), with the back bond layer (t 0.02) made a void: the block
touches the trigger only through unilateral node-to-node contacts (LCP, no tension, frictionless = upper bound on the
end-wall load), on

  the pocket floor behind the back (v = 0 / -t, wherever the 7075 backs it), and
  the pocket lower end wall (u = 3.7388 / 3.7388 + t).

The lips over the side steps (|y| 2.75-3.5) are out of plane. They are needed only if no seated equilibrium exists
(the LCP then has no solution); the result says whether the block stays seated with the lips unloaded.

Loads: roller normal to the R6 face arc at 7 points from the latch contact to the release tangent, N_st = TRIG-FIX run
maxima (and the D12 corner maxima), per mm over the 5.0 roller width, friction +-0.005.

    python docs/trigger_chk2/chk2v3_metal_block.py [level ...]  -> docs/trigger_chk2/chk2v3_metal_block.json
Loads simulated; stresses assumed (2D plane strain, rigid contact); nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import chk2v2_peel_block as PB  # noqa: E402

OUT = HERE / "chk2v3_metal_block.json"
T = 0.02
K_REG = 1e-3
U_END = 3.7387692134                                 # block lower end (max u of the O1 polygon)
TAB = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_tables.json").read_text())
N_ST = {517: 327.6, 600: 380.4}                               # TRIG-FIX run maxima
N_ST_CORNER = {F: max(float(r["N_st"]) for r in TAB[f"corners_{F}"]) for F in (517, 600)}


class DryBlock(PB.Block):
    def __init__(self, level, blade, body):
        h_min, nb, h_max = PB.LEVELS[level]
        orig = PB.P.graded

        def graded(breaks, lo, hi, a, b, r=1.25):             # add the end-wall gap line to the u breaks
            if lo < U_END < hi and any(abs(x - PB.LBACK) < 1e-9 for x in breaks):
                breaks = list(breaks) + [U_END, U_END + T]
            return orig(breaks, lo, hi, a, b, r)
        PB.P.graded = graded
        self._blade_B = blade
        try:
            super().__init__(T, 3.0, level, blade, body)
        finally:
            PB.P.graded = orig

    def mat(self, u, v):
        if not hasattr(self, "_near"):
            from shapely.prepared import prep as _prep
            from shapely.geometry import Polygon as _Poly
            self._near = _prep(_Poly([PB.to_uv(q) for q in self._blade_B.exterior.coords]).buffer(0.999 * T))
        m = super().mat(u, v)
        if m == 2:
            return 0
        if m == 3 and self._near.contains(PB.Point(u, v)):
            return 0                                        # keep the 7075 at least T away from the block everywhere
        return m

    def _cells(self):
        super()._cells()
        blk = np.unique(self.cells[self.mats == 1])
        touch = (self.mats == 3) & np.isin(self.cells, blk).any(axis=1)   # staircase corners: drop the 7075 cell
        self.cells, self.mats = self.cells[~touch], self.mats[~touch]
        used = np.unique(self.cells)
        self.map = -np.ones(len(self.P), int)
        self.map[used] = np.arange(len(used))
        self.Pu = self.P[used]


def _idx(arr, x):
    i = int(np.argmin(np.abs(arr - x)))
    return i if abs(arr[i] - x) < 1e-7 else None


def contact_pairs(M):
    blk = set(np.unique(M.cells[M.mats == 1]).tolist())
    al = set(np.unique(M.cells[M.mats == 3]).tolist())
    assert not (blk & al), "block and trigger share nodes"
    nv = len(M.v)
    lines = {}
    j0, j1 = _idx(M.v, 0.0), _idx(M.v, -T)
    pairs, along = [], []
    for i, u in enumerate(M.u):
        a, b = i * nv + j0, i * nv + j1
        if a in blk and b in al:
            pairs.append((M.map[a], M.map[b]))
            along.append(u)
    lines["floor"] = (pairs, np.array(along), np.array([0.0, -1.0]))
    i0, i1 = _idx(M.u, U_END), _idx(M.u, U_END + T)
    pairs, along = [], []
    for j, v in enumerate(M.v):
        a, b = i0 * nv + j, i1 * nv + j
        if a in blk and b in al:
            pairs.append((M.map[a], M.map[b]))
            along.append(v)
    lines["end_wall"] = (pairs, np.array(along), np.array([1.0, 0.0]))
    out = {}
    for k, (pairs, along, n) in lines.items():
        e = np.r_[along[0], 0.5 * (along[1:] + along[:-1]), along[-1]]
        out[k] = {"pairs": pairs, "along": along, "n": n, "trib": np.diff(e)}
    return out


def run(level):
    blade, body = PB.geometry()
    M = DryBlock(level, blade, body)
    M.assemble()
    lines = contact_pairs(M)
    ndof = 2 * len(M.Pu)
    rows, cols, vals, meta = [], [], [], []
    r = 0
    for kind in ("n", "t"):
        for name, L in lines.items():
            n = L["n"] if kind == "n" else np.array([-L["n"][1], L["n"][0]])
            for k, (pb_, pa) in enumerate(L["pairs"]):
                for d in (0, 1):
                    rows += [r, r]
                    cols += [2 * pa + d, 2 * pb_ + d]
                    vals += [n[d], -n[d]]
                if kind == "n":
                    meta.append((name, k))
                r += 1
    C = coo_matrix((vals, (rows, cols)), shape=(r, ndof)).tocsr()
    m = len(meta)
    K = (M.K + K_REG * (C.T @ C)).tocsc()
    arm = PB.FINGER - PB.T_PIV
    fdir_f = np.array([-arm[1], arm[0]]) / np.linalg.norm(arm)
    ff = M.point_load(PB.FINGER, fdir_f, 1.0, half=0.3, solid=3)
    loads = []
    for c, n_in in PB.contacts():
        tang = np.array([-n_in[1], n_in[0]])
        for mu in (0.0, 0.005, -0.005):
            f = M.point_load(c, n_in + mu * tang, 1.0 / PB.W_ROLL)
            f = f - PB.moment_about_pivot(M, f) / PB.moment_about_pivot(M, ff) * ff
            loads.append((c, mu, f))
    # pin arc from the latch load
    f0 = loads[0][2]
    Fs = np.array([f0[0::2].sum(), f0[1::2].sum()])
    Fs_B = Fs[0] * PB.EU + Fs[1] * PB.EV
    rdir = -Fs_B / np.linalg.norm(Fs_B)
    piv = PB.to_uv(PB.T_PIV)
    d = M.Pu - piv
    rr = np.hypot(d[:, 0], d[:, 1])
    rdir_uv = np.array([rdir @ PB.EU, rdir @ PB.EV])
    fixed = np.where((rr < PB.R_BORE + 0.3) & (rr > PB.R_BORE - 0.05) & ((d @ rdir_uv) / np.maximum(rr, 1e-9) > 0.5))[0]
    fd = np.r_[2 * fixed, 2 * fixed + 1]
    free = np.setdiff1d(np.arange(ndof), fd)
    lu = splu(K[free][:, free])
    Cf = C[:, free].toarray()
    Z = lu.solve(np.ascontiguousarray(Cf.T))
    G = Cf @ Z
    Lc = np.linalg.cholesky(0.5 * (G[:m, :m] + G[:m, :m].T))
    res = []
    for c, mu, f in loads:
        for F in (517, 600):
            for tag, Nst in (("run_max", N_ST[F]), ("corner_max", N_ST_CORNER[F])):
                fs = f * Nst
                q = (Cf @ lu.solve(fs[free]))[:m]
                lam, _ = nnls(Lc.T, -np.linalg.solve(Lc, q), maxiter=50 * m)
                w = q + G[:m, :m] @ lam
                u = np.zeros(ndof)
                u[free] = lu.solve(fs[free] + Cf[:m].T @ lam)
                rec = {"contact_B": [round(float(x), 4) for x in c], "mu": mu, "F": F, "N_st": Nst, "case": tag,
                       "lcp_viol_um": round(float(max(0.0, -w.min()) * 1e3), 5)}
                i0 = 0
                for name, L in lines.items():
                    k = len(L["pairs"])
                    lm = lam[i0:i0 + k]
                    p = lm / L["trib"]
                    cl = lm > 1e-9
                    inner = np.ones(k, bool)
                    inner[[0, -1]] = False
                    rec[name] = {"R_N_per_mm": round(float(lm.sum()), 3),
                                 "R_N_over_roller_width": round(float(lm.sum() * PB.W_ROLL), 2),
                                 "p_peak_inner_MPa": round(float(p[inner].max()), 1),
                                 "p_peak_MPa": round(float(p.max()), 1),
                                 "contact_from_to": [round(float(L["along"][cl].min()), 3),
                                                     round(float(L["along"][cl].max()), 3)] if cl.any() else None,
                                 "contact_len_mm": round(float(L["trib"][cl].sum()), 4)}
                    i0 += k
                rec["sum_applied_per_mm"] = round(float(np.hypot(fs[0::2].sum(), fs[1::2].sum())), 3)
                # 7075 stresses (von Mises), whole trigger and behind the floor
                sel = np.where(M.mats == 3)[0]
                dof = M._dof[sel]
                a, b = M._a[sel], M._b[sel]
                dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
                dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
                Bm = np.zeros((len(sel), 3, 8))
                Bm[:, 0, 0::2], Bm[:, 1, 1::2], Bm[:, 2, 0::2], Bm[:, 2, 1::2] = dNx, dNy, dNy, dNx
                sig = np.einsum("eij,ejk,ek->ei", M._Dm[sel], Bm, u[dof])
                X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
                sx, sy, txy = sig.T
                sz = 0.33 * (sx + sy)
                vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * txy ** 2)
                near = (X[:, 0] > -0.2) & (X[:, 0] < U_END + 1.0) & (X[:, 1] < 2.1) & (X[:, 1] > -2.0)
                rec["al_vm_near_max_MPa"] = round(float(vm[near].max()), 1)
                rec["al_vm_near_p95_MPa"] = round(float(np.percentile(vm[near], 95)), 1)
                res.append(rec)
    return {"level": level, "n_nodes": int(len(M.Pu)), "pairs": {k: len(v["pairs"]) for k, v in lines.items()},
            "floor_backed_u": [round(float(lines["floor"]["along"].min()), 3),
                               round(float(lines["floor"]["along"].max()), 3)],
            "end_wall_v": [round(float(lines["end_wall"]["along"].min()), 3),
                           round(float(lines["end_wall"]["along"].max()), 3)],
            "cases": res}


def rigid_statics():
    """Line of action of the roller force (through the R6 centre) against the backed floor span."""
    out = []
    for c, n in PB.contacts():
        p = PB.to_uv(c)
        d = np.array([n @ PB.EU, n @ PB.EV])
        t = -p[1] / d[1]
        out.append({"contact_B": [round(float(x), 4) for x in c], "floor_intercept_u": round(float(p[0] + t * d[0]), 3),
                    "along_back_fraction": round(float(d[0]), 4)})
    return out


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    levels = [int(x) for x in argv] if argv else [1, 2, 3]
    with ProcessPoolExecutor(max_workers=2) as ex:
        allres = list(ex.map(run, levels))
    out = {"doc": __doc__.split("\n\n")[0], "N_st_run_max_N": N_ST, "N_st_corner_max_N": N_ST_CORNER,
           "W_roller_mm": PB.W_ROLL, "rigid_statics": rigid_statics(), "levels": {}}
    for r in allres:
        summ = {}
        for F in (517, 600):
            for tag in ("run_max", "corner_max"):
                sub = [c for c in r["cases"] if c["F"] == F and c["case"] == tag]
                summ[f"{F}_{tag}"] = {
                    "floor_R_N_max": max(c["floor"]["R_N_over_roller_width"] for c in sub),
                    "floor_p_peak_inner_MPa": max(c["floor"]["p_peak_inner_MPa"] for c in sub),
                    "floor_p_peak_MPa": max(c["floor"]["p_peak_MPa"] for c in sub),
                    "floor_contact_len_min_mm": min(c["floor"]["contact_len_mm"] for c in sub),
                    "floor_contact_spans": sorted({tuple(c["floor"]["contact_from_to"]) for c in sub}),
                    "end_R_N_max": max(c["end_wall"]["R_N_over_roller_width"] for c in sub),
                    "end_p_peak_inner_MPa": max(c["end_wall"]["p_peak_inner_MPa"] for c in sub),
                    "end_contact_len_max_mm": max(c["end_wall"]["contact_len_mm"] for c in sub),
                    "al_vm_near_max_MPa": max(c["al_vm_near_max_MPa"] for c in sub),
                    "al_vm_near_p95_MPa": max(c["al_vm_near_p95_MPa"] for c in sub),
                    "lcp_viol_um_max": max(c["lcp_viol_um"] for c in sub)}
        out["levels"][str(r["level"])] = {k: r[k] for k in ("n_nodes", "pairs", "floor_backed_u", "end_wall_v")}
        out["levels"][str(r["level"])]["summary"] = summ
        out["levels"][str(r["level"])]["cases_600_run_max"] = [c for c in r["cases"] if c["F"] == 600 and c["case"] == "run_max"]
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for lv, r in out["levels"].items():
        print("level", lv, r["n_nodes"], r["pairs"], r["floor_backed_u"], r["end_wall_v"])
        for k, v in r["summary"].items():
            print(" ", k, v)


if __name__ == "__main__":
    main(sys.argv[1:])
