"""TRIG-CHK2 pass 3: metal-only retention of the nut catch insert (DESIGN_LOCK section 3, R9c retired 12-03).

Glue counted as ZERO. The steel insert and the 7075 nut are two separate bodies of the whole-nut model of
chk2v2_peel_fullnut.py (same outline, insert, hook, pin arc, balancing string force). Every former bond line becomes a
unilateral node-to-node contact across a 0.02 mm geometric layer, with a physical clearance g (the insert is free to
settle in its pocket):

  deep floor (+z), tip floor (+z), hook face over the heel step (-z), inboard wall (-s), shoulder (+s), heel riser
  against the hook end (-s).

Contact law: no tension, no penetration (rigid contact, LCP on the condensed contact flexibility G = C K^-1 C^T).
Tangential: frictionless (upper bound on the wall / shoulder loads: all drag goes to the walls); Coulomb friction
mu_f 0.3 / 0.6 on a few cases as sensitivity; "tied" (every pair glued rigidly) as the bonded reference for the insert
stresses. Weak regularisation springs (1e-3 N/mm per pair) hold the floating insert;
their force is reported and is negligible.

Loads: dowel Hertz patch at 14 positions over the whole contact travel s -0.015 .. 1.345, N_ns = TRIG-FIX run maxima
per (F, mu) (and the D12 tolerance-corner maxima for the shoulder spread), friction +-mu along the face.

    python docs/trigger_chk2/chk2v3_metal_nut.py [level]   -> docs/trigger_chk2/chk2v3_metal_nut.json
Loads simulated (2D twin); stresses assumed (2D plane-strain FE, rigid contact); nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import lsq_linear, nnls
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import chk2v2_peel_nut as H  # noqa: E402
import chk2v2_peel_fullnut as FN  # noqa: E402

P = H.P
OUT = HERE / "chk2v3_metal_nut.json"
S_TRAVEL = tuple(round(float(x), 4) for x in np.linspace(-0.015, 1.345, 14))
T_LAYER = 0.02            # geometric layer between the bodies (all lines); clearances are separate gaps
K_REG = 1e-3              # N/mm per pair, per direction (per mm of width)
W = 6.55                  # least insert width (TRIG-FIX 5.2)
TAB = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_tables.json").read_text())


def _nmax(rows):
    out = {}
    for r in rows:
        k = (int(r["F"]), round(r["mu"], 2))
        out[k] = max(out.get(k, 0.0), max(v["N"] for v in r["R9a"]["ns"].values()), float(r["N_ns"]))
    return out


N_NS = _nmax(TAB["nominal"])                                  # run maxima per (F, mu)
N_NS_CORNER = _nmax(TAB["corners_517"] + TAB["corners_600"])  # D12 one-at-a-time band ends (mu 0.05 / 0.30)


R_END = 0.40              # pocket-end corner radius that a cutter able to enter the 0.85 slot leaves (Ø0.8)


class DryNut(FN.FullNut):
    """Whole nut with the bond layers as voids: insert and 7075 touch nowhere.

    Pocket inboard end: a straight wall at S_IN - T_LAYER in the mesh (the R0.5 fillets of TRIG-FIX overlap in the
    0.85 slot and are not cut: see the handoff); its true profile (corners R_END) enters as per-pair gaps.
    Root notch: the 7075 step side face at S_NL is kept clear of the insert root land (TRIG-03 F1 notch, no fouling)."""

    def __init__(self, level):
        P.S_C = S_TRAVEL                                      # grid breaks at every load patch
        super().__init__(T_LAYER, 0.0, 3.0, "bonded", level, T_LAYER, hook="bonded")

    def mat(self, s, z):
        m, tag = super().mat(s, z)
        if m in (2, 4):
            return 0, None
        if m == 3 and P.S_IN - T_LAYER < s < P.S_IN - T_LAYER + H.R_POCKET and                 H.Z_STEP - T_LAYER < z < P.Z_DEEP + T_LAYER:
            return 0, None                                    # pocket end: straight wall, no fillet cells
        if m == 3 and P.S_NL < s < P.S_NL + T_LAYER and P.Z_TIP < z < P.Z_LAND + T_LAYER:
            return 0, None                                    # root notch side face clear of the insert
        return m, tag


def end_setback(z):
    """Horizontal setback (mm) of the R_END pocket-end profile from the straight wall, at height z."""
    zt = H.Z_STEP - T_LAYER + R_END
    zb = P.Z_DEEP + T_LAYER - R_END
    dz = max(zt - z, z - zb, 0.0)
    return R_END - math.sqrt(max(R_END ** 2 - dz ** 2, 0.0))


def floor_setback(s):
    """Vertical setback (mm) of the hook face / deep floor near the R_END pocket-end corners, at station s."""
    ds = max(P.S_IN - T_LAYER + R_END - s, 0.0)
    return R_END - math.sqrt(max(R_END ** 2 - ds ** 2, 0.0))


def node_sets(M):
    ins = set(np.unique(M.cells[M.mats == 1]).tolist())
    al = set(np.unique(M.cells[M.mats == 3]).tolist())
    return ins, al


def _idx(arr, x):
    i = int(np.argmin(np.abs(arr - x)))
    return i if abs(arr[i] - x) < 1e-7 else None


def contact_lines(M):
    """{name: dict(pairs=[(ins_node, al_node)], n=(ns, nz), along=[...], trib=[...])} with used-node indices."""
    t, th, G = T_LAYER, T_LAYER, H.G_RISER
    S_IN, S_SH, S_NL, S_CH = P.S_IN, P.S_SH, P.S_NL, P.S_CH
    Z_DEEP, Z_TIP, Z_LAND, Z_STEP, CH = P.Z_DEEP, P.Z_TIP, P.Z_LAND, H.Z_STEP, H.CH
    nz = len(M.z)
    ins, al = node_sets(M)
    spec = {   # name: (orientation, insert coord, 7075 coord, along range, normal insert->7075)
        "deep_floor": ("z", Z_DEEP, Z_DEEP + t, (S_IN + CH, S_SH), (0.0, 1.0)),
        "tip_floor": ("z", Z_TIP, Z_TIP + t, (S_NL, S_CH), (0.0, 1.0)),
        "hook_face": ("z", Z_STEP, Z_STEP - th, (S_IN + CH, H.S_HOOK - G), (0.0, -1.0)),
        "inboard_wall": ("s", S_IN, S_IN - t, (Z_STEP + CH, Z_DEEP - CH), (-1.0, 0.0)),
        "shoulder": ("s", S_SH, S_SH + t, (Z_LAND, Z_DEEP), (1.0, 0.0)),
        "riser": ("s", H.S_HOOK, H.S_HOOK - G, (-1.0, Z_STEP), (-1.0, 0.0)),
    }
    out = {}
    for name, (o, ci, ca, (lo, hi), n) in spec.items():
        pairs, along = [], []
        if o == "z":
            ji, ja = _idx(M.z, ci), _idx(M.z, ca)
            for i, sv in enumerate(M.s):
                if lo - 1e-9 <= sv <= hi + 1e-9:
                    a, b = i * nz + ji, i * nz + ja
                    if a in ins and b in al:
                        pairs.append((M.map[a], M.map[b]))
                        along.append(sv)
        else:
            ii, ia = _idx(M.s, ci), _idx(M.s, ca)
            for j, zv in enumerate(M.z):
                if lo - 1e-9 <= zv <= hi + 1e-9:
                    a, b = ii * nz + j, ia * nz + j
                    if a in ins and b in al:
                        pairs.append((M.map[a], M.map[b]))
                        along.append(zv)
        along = np.array(along)
        e = np.r_[along[0], 0.5 * (along[1:] + along[:-1]), along[-1]]
        if name == "inboard_wall":
            g0 = np.array([end_setback(z) for z in along])
        elif name in ("deep_floor", "hook_face"):
            g0 = np.array([floor_setback(x) for x in along])
        else:
            g0 = np.zeros(len(along))
        out[name] = {"pairs": pairs, "n": np.array(n), "along": along, "trib": np.diff(e), "g0": g0}
    return out


def assemble(M):
    cn = M.map[M.cells]
    X = M.Pu[cn]
    a = X[:, 1, 0] - X[:, 0, 0]
    b = X[:, 3, 1] - X[:, 0, 1]
    g = 1 / math.sqrt(3)
    xi_n, et_n = np.array([-1, 1, 1, -1.0]), np.array([-1, -1, 1, 1.0])
    Dm = np.array([M.D(m) for m in M.mats])
    Ke = np.zeros((len(cn), 8, 8))
    for xi, et in ((-g, -g), (g, -g), (g, g), (-g, g)):
        dNx = (xi_n * (1 + et * et_n) / 4)[None, :] * (2 / a)[:, None]
        dNy = (et_n * (1 + xi * xi_n) / 4)[None, :] * (2 / b)[:, None]
        B = np.zeros((len(cn), 3, 8))
        B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = dNx, dNy, dNy, dNx
        Ke += np.einsum("eki,ekl,elj->eij", B, Dm, B) * (a * b / 4)[:, None, None]
    dof = np.stack([2 * cn, 2 * cn + 1], axis=2).reshape(len(cn), 8)
    n = 2 * len(M.Pu)
    K = coo_matrix((Ke.ravel(), (np.repeat(dof, 8, axis=1).ravel(), np.tile(dof, (1, 8)).ravel())), shape=(n, n))
    M._dof, M._Dm, M._a, M._b = dof, Dm, a, b
    return K.tocsr()


def c_matrix(lines, ndof):
    """Rows: normal of every pair (opening +), then tangential (+90 deg). Returns C (sparse), pair index list."""
    rows, cols, vals, meta = [], [], [], []
    r = 0
    for kind in ("n", "t"):
        for name, L in lines.items():
            n = L["n"] if kind == "n" else np.array([-L["n"][1], L["n"][0]])
            for k, (pi, pa) in enumerate(L["pairs"]):
                for d in (0, 1):
                    rows += [r, r]
                    cols += [2 * pa + d, 2 * pi + d]
                    vals += [n[d], -n[d]]
                if kind == "n":
                    meta.append((name, k))
                r += 1
    C = coo_matrix((vals, (rows, cols)), shape=(r, ndof)).tocsr()
    return C, meta


class Problem:
    def __init__(self, level):
        M = DryNut(level)
        self.M = M
        K = assemble(M)
        self.lines = contact_lines(M)
        ndof = 2 * len(M.Pu)
        C, meta = c_matrix(self.lines, ndof)
        self.C, self.meta, self.m = C, meta, len(meta)
        K = K + K_REG * (C.T @ C)
        # loads (balanced by the string force), and the pin arc from the mid-travel normal load
        self.fn, self.ft = [], []
        for sc in S_TRAVEL:
            self.fn.append(M.balanced(M.face_load(sc, "n"))[0])
            self.ft.append(M.balanced(M.face_load(sc, "t"))[0])
        f0 = self.fn[len(S_TRAVEL) // 2]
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
        self.dn = np.array([Cf @ self.lu.solve(f[self.free]) for f in self.fn])   # (npos, 2m)
        self.dt = np.array([Cf @ self.lu.solve(f[self.free]) for f in self.ft])
        self.ndof = ndof

    def gaps(self, g):
        """g: {line: clearance mm}. Vector over the normal rows."""
        return np.array([g.get(name, 0.0) + self.lines[name]["g0"][k] for name, k in self.meta])

    def solve_case(self, k, scale, mu, fdir, g, mode="free"):
        """Contact forces (N per mm width) for load position k, total normal scale (N/mm), friction mu*fdir."""
        m = self.m
        d0 = scale * (self.dn[k] + fdir * mu * self.dt[k])
        q = d0[:m] + self.gaps(g)
        if mode == "free":
            if not hasattr(self, "_L"):
                Gnn = self.G[:m, :m]
                self._L = np.linalg.cholesky(0.5 * (Gnn + Gnn.T))
            b = -np.linalg.solve(self._L, q)
            lam, _ = nnls(self._L.T, b, maxiter=50 * m)
            lam_t = np.zeros(m)
        elif mode == "tied":
            lam_all = np.linalg.solve(self.G, -np.r_[q, d0[m:]])
            lam, lam_t = lam_all[:m], lam_all[m:]
        elif mode.startswith("epoxy"):           # every pair bonded by an epoxy line: "epoxy:E_a_GPa:t_mm"
            _, Ea, ta = mode.split(":")
            Ea, ta, nu = float(Ea) * 1e3, float(ta), 0.38
            trib = np.array([self.lines[name]["trib"][k] for name, k in self.meta])
            kn = Ea * (1 - nu) / ((1 + nu) * (1 - 2 * nu)) / ta * trib
            kt = Ea / (2 * (1 + nu)) / ta * trib
            lam_all = np.linalg.solve(self.G + np.diag(1.0 / np.r_[kn, kt]), -np.r_[q, d0[m:]])
            lam, lam_t = lam_all[:m], lam_all[m:]
        else:                                  # Coulomb friction mu_f = float(mode): alternate normal LCP / tangential box QP
            mu_f = float(mode)
            if not hasattr(self, "_L"):
                Gnn = self.G[:m, :m]
                self._L = np.linalg.cholesky(0.5 * (Gnn + Gnn.T))
            if not hasattr(self, "_Lt"):
                Gtt = self.G[m:, m:]
                self._Lt = np.linalg.cholesky(0.5 * (Gtt + Gtt.T))
            lam_t = np.zeros(m)
            lam = np.zeros(m)
            for it in range(200):
                qn = q + self.G[:m, m:] @ lam_t
                lam_new, _ = nnls(self._L.T, -np.linalg.solve(self._L, qn), maxiter=50 * m)
                qt = d0[m:] + self.G[m:, :m] @ lam_new
                bnd = mu_f * lam_new + 1e-12
                r = lsq_linear(self._Lt.T, -np.linalg.solve(self._Lt, qt), bounds=(-bnd, bnd), method="bvls")
                lt_new = r.x
                dlt = np.abs(lt_new - lam_t).max()
                dln = np.abs(lam_new - lam).max()
                lam, lam_t = lam_new, 0.5 * lam_t + 0.5 * lt_new if it > 20 else lt_new
                if max(dlt, dln) < 1e-6 * scale:
                    break
        w = q + self.G[:m, :m] @ lam + self.G[:m, m:] @ lam_t
        return lam, lam_t, w, d0

    def displacement(self, k, scale, mu, fdir, lam, lam_t):
        f = scale * (self.fn[k] + fdir * mu * self.ft[k])
        u = np.zeros(self.ndof)
        lam_all = np.r_[lam, lam_t]
        u[self.free] = self.lu.solve(f[self.free] + self.Cf.T @ lam_all)
        return u

    def stresses(self, u, mat):
        M = self.M
        sel = np.where(M.mats == mat)[0]
        dof = M._dof[sel]
        a, b = M._a[sel], M._b[sel]
        dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
        dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
        B = np.zeros((len(sel), 3, 8))
        B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = dNx, dNy, dNy, dNx
        sig = np.einsum("eij,ejk,ek->ei", M._Dm[sel], B, u[dof])
        X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
        sx, sy, txy = sig.T
        nu = P.MAT[mat][1]
        sz = nu * (sx + sy)
        p1 = 0.5 * (sx + sy) + np.sqrt((0.5 * (sx - sy)) ** 2 + txy ** 2)
        vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * txy ** 2)
        return X, p1, vm


def drawn_flat(name):
    """Bearing height / length (mm) the drawing gives each metal stop (R9b-type average bearing = R / (W x flat))."""
    if name == "shoulder":
        return 0.24                                   # worst TRIG-03 stack with b 0.02-0.05 (tolerance spread below)
    if name == "inboard_wall":                        # insert flat between its 0.3 chamfers vs the straight wall
        lo = max(H.Z_STEP + H.CH, H.Z_STEP - T_LAYER + R_END)
        hi = min(P.Z_DEEP - H.CH, P.Z_DEEP + T_LAYER - R_END)
        return max(hi - lo, 0.0)
    if name == "riser":
        return 0.40 - 0.12 - 0.02                     # step 0.40 minus the R0.12 root and a 0.02 edge break
    if name == "hook_face":
        return 1.00 - 0.30 - 0.12                     # step face minus the 0.3 chamfer and the R0.12 root
    return None


def line_report(pb, lam, w, scale_to_N):
    """Per line: resultant (N over the width), FE contact span, mean pressure on the FE contact, average bearing on
    the drawn flat, peak nodal pressure (corner nodes are singular: reported, not judged)."""
    out = {}
    i0 = 0
    for name, L in pb.lines.items():
        n = len(L["pairs"])
        lm = lam[i0:i0 + n]
        p = lm / L["trib"]
        closed = lm > 1e-9 * max(lm.max(), 1e-30)
        R = float(lm.sum())
        clen = float(L["trib"][closed].sum()) if R > 0 else 0.0
        fl = drawn_flat(name)
        out[name] = {"R_N": round(R * scale_to_N, 2),
                     "contact": [round(float(L["along"][closed].min()), 4), round(float(L["along"][closed].max()), 4)]
                     if R > 1e-9 else None,
                     "contact_len_mm": round(clen, 4),
                     "mean_on_contact_MPa": round(R / clen, 1) if clen > 0 else 0.0,
                     "avg_bearing_drawn_MPa": round(R / fl, 1) if fl else None,
                     "p_node_peak_MPa": round(float(p.max()), 1),
                     "min_gap_um": round(float(w[i0:i0 + n].min() * 1e3), 3)}
        i0 += n
    return out


INBOARD = {"wall": {"inboard_wall": 0.0, "riser": 0.04},     # riser kept clear: the inboard end is the stop
           "riser": {"inboard_wall": 0.04, "riser": 0.0},    # inboard end kept clear: the riser is the stop
           "both": {"inboard_wall": 0.0, "riser": 0.0}}      # both line-to-line
GAP_SETS = {
    # floors: on both floors / tip floor low 0.01 (DTI R-0.01) and 0.02 / deep floor low 0.01 (rocks on the tip);
    # hook line-to-line or +0.02 (TRIG-FIX slide fit); inboard stop as above; shoulder line-to-line
    f"tip{gt}_deep{gd}_hook{gh}_{inb}": {"tip_floor": gt, "deep_floor": gd, "hook_face": gh, "shoulder": 0.0,
                                         **INBOARD[inb]}
    for gt, gd in ((0.0, 0.0), (0.01, 0.0), (0.02, 0.0), (0.0, 0.01)) for gh in (0.0, 0.02) for inb in INBOARD
}
LINES = ("shoulder", "inboard_wall", "riser", "hook_face", "deep_floor", "tip_floor")


def insert_balance(pb, k, scale, mu, fdir, lam, lam_t):
    """|sum of forces on the insert| / N (applied load + contact forces): checks a friction solution."""
    if not hasattr(pb, "_ins"):
        pb._ins = np.array(sorted(pb.M.map[list(node_sets(pb.M)[0])]))
    ins = pb._ins
    f = scale * (pb.fn[k] + fdir * mu * pb.ft[k])
    fc = np.zeros(pb.ndof)
    fc[pb.free] = pb.Cf.T @ np.r_[lam, lam_t]
    tot = np.array([(f + fc)[2 * ins].sum(), (f + fc)[2 * ins + 1].sum()])
    return float(np.hypot(*tot) / scale)


def run(args):
    level, r_end = args
    global R_END
    R_END = r_end
    pb = Problem(level)
    M = pb.M
    res = {"level": level, "R_END": r_end, "n_nodes": int(len(M.Pu)),
           "pairs": {k: len(v["pairs"]) for k, v in pb.lines.items()},
           "drawn_flat_mm": {k: drawn_flat(k) for k in LINES}, "cases": []}
    for F, mu in sorted(N_NS):
        scale = N_NS[(F, mu)] / W
        for gname, g in GAP_SETS.items():
            for k, sc in enumerate(S_TRAVEL):
                for fdir in (+1, -1):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, mu, fdir, g, "free")
                    res["cases"].append({"F": F, "mu": mu, "gaps": gname, "s": sc, "fdir": fdir,
                                         "lines": line_report(pb, lam, w, W),
                                         "lcp_viol_um": round(float(max(0.0, -w.min()) * 1e3), 5),
                                         "balance_rel": round(insert_balance(pb, k, scale, mu, fdir, lam, lam_t), 6)})
    # insert and 7075 stresses: dry (frictionless, gaps 0, each inboard stop) against tied (bond-rigid limit)
    st = []
    for F, mu in ((517, 0.3), (600, 0.3)):
        scale = N_NS[(F, mu)] / W
        for k, sc in enumerate(S_TRAVEL):
            for fdir in (+1, -1):
                for label, g, mode in (("dry_wall", INBOARD["wall"], "free"), ("dry_riser", INBOARD["riser"], "free"),
                                       ("tied", {}, "tied")):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, mu, fdir, g, mode)
                    u = pb.displacement(k, scale, mu, fdir, lam, lam_t)
                    Xs, p1s, _ = pb.stresses(u, 1)
                    Xa, _, vma = pb.stresses(u, 3)
                    tip = Xs[:, 0] > P.S_SH - 0.05
                    hook = (Xa[:, 0] < H.S_HOOK + 0.05) & (Xa[:, 0] > P.S_IN - 0.6) & (Xa[:, 1] < H.Z_STEP)
                    st.append({"F": F, "mu": mu, "s": sc, "fdir": fdir, "case": label,
                               "insert_tip_p1_max_MPa": round(float(p1s[tip].max()), 1),
                               "insert_p1_max_MPa": round(float(p1s.max()), 1),
                               "al_hook_vm_p99_MPa": round(float(np.percentile(vma[hook], 99)), 1),
                               "al_hook_vm_max_MPa": round(float(vma[hook].max()), 1)})
    res["stresses"] = st
    # Coulomb friction sensitivity (steel on dry 7075, mu_f 0.3 / 0.6), 600 N mu 0.30, gaps 0, converged cases only
    fr = []
    scale = N_NS[(600, 0.3)] / W
    for k in (0, len(S_TRAVEL) // 2, len(S_TRAVEL) - 1):
        for fdir in (+1, -1):
            for inb in ("wall", "riser"):
                row = {"s": S_TRAVEL[k], "fdir": fdir, "inboard": inb}
                for mode in ("free", "0.3", "0.6"):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, INBOARD[inb], mode)
                    bal = insert_balance(pb, k, scale, 0.3, fdir, lam, lam_t)
                    rep = line_report(pb, lam, w, W)
                    row[mode] = {"balance_rel": round(bal, 5), "converged": bool(bal < 1e-3 and w.min() > -1e-4),
                                 **{ln: rep[ln]["R_N"] for ln in LINES}}
                fr.append(row)
    res["friction"] = fr
    return res


def tip_study(level):
    """Insert tip and root stress, dry (glue zero, R0.3 pocket end, inboard end as stop) against bonded (epoxy lines
    as TRIG-03's intact FE: E_a 2 / t 0.08 and E_a 3 / t 0.02) and tied, on the same mesh. TRIG-03's fine-mesh FE is
    the absolute reference; this gives the dry / bonded ratio at its two governing locations:
      tip_away: insert catch-face side, s > S_SH, more than 0.25 from the load patch and 0.24 from the root;
      root: within 0.15 of the rebate root corner (S_SH, Z_LAND)."""
    global R_END
    R_END = 0.30
    pb = Problem(level)
    out = []
    rc = np.array([P.S_SH, P.Z_LAND])
    for F, mu in ((517, 0.3), (600, 0.3)):
        scale = N_NS[(F, mu)] / W
        for k, sc in enumerate(S_TRAVEL):
            for fdir in (+1, -1):
                for label, g, mode in (("dry", INBOARD["wall"], "free"), ("epoxy_2_0.08", {}, "epoxy:2.0:0.08"),
                                       ("epoxy_3_0.02", {}, "epoxy:3.0:0.02"), ("tied", {}, "tied")):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, mu, fdir, g, mode)
                    u = pb.displacement(k, scale, mu, fdir, lam, lam_t)
                    X, p1, _ = pb.stresses(u, 1)
                    d = np.hypot(*(X - rc).T)
                    away = (X[:, 0] > P.S_SH) & (np.abs(X[:, 0] - sc) > 0.25) & (d > 0.24)
                    root = d < 0.15
                    ia = int(np.argmax(np.where(away, p1, -1e9)))
                    out.append({"F": F, "mu": mu, "s": sc, "fdir": fdir, "case": label,
                                "tip_away_MPa": round(float(p1[ia]), 1),
                                "tip_away_at": [round(float(X[ia, 0]), 3), round(float(X[ia, 1]), 3)],
                                "root_MPa": round(float(p1[root].max()), 1)})
    summ = {}
    for F in (517, 600):
        for label in ("dry", "epoxy_2_0.08", "epoxy_3_0.02", "tied"):
            sub = [r for r in out if r["F"] == F and r["case"] == label]
            ta = max(sub, key=lambda r: r["tip_away_MPa"])
            summ[f"{F}_{label}"] = {"tip_away_max": ta["tip_away_MPa"], "at": ta["tip_away_at"], "s_c": ta["s"],
                                    "root_max_all_s": max(r["root_MPa"] for r in sub),
                                    "root_max_s_le_0.6": max(r["root_MPa"] for r in sub if r["s"] <= 0.6 + 1e-9)}
    return {"level": level, "n_nodes": int(len(pb.M.Pu)), "summary": summ, "rows": out}


SECTION_BOXES = {   # frame B (x0, z0, x1, z1); the first is pass 2's box, the second the pocket-end-to-bore ligament
    "bore_ligament (notch to bore, x -189.3..-187.3, z 14.8..17.2)": (-189.3, 14.8, -187.3, 17.2),
    "pocket end to bore (x -188.6..-186.6, z 13.4..15.2)": (-188.6, 13.4, -186.6, 15.2),
    "hook over the heel (x -189.3..-188.0, z 13.4..14.6)": (-189.3, 13.4, -188.0, 14.6),
}


def sections(level=2):
    """7075 stresses in the loaded thin sections near the pocket end with the glue at zero (dry, frictionless, R0.4
    pocket end), riser or inboard end as the inboard stop, 600 N mu 0.30, every load position and drag direction.
    Same reading as chk2v2_sections_fe.py: all cells, and without the cells within 0.3 of the bore (pin arc) and
    within 0.1 of a contact pair node (rigid node-to-node contact corners); "excl_corners" also drops 0.2 around the
    square pocket-end / hook-end corners of the mesh (R0.4 / chamfered on the part)."""
    import chk2v2_sections_fe as SF
    global R_END
    R_END = 0.40
    pb = Problem(level)
    M = pb.M
    sel = np.where(M.mats == 3)[0]
    X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
    XB = P.C_NS + X[:, :1] * P.T_OUT - X[:, 1:] * P.D_NS
    cnodes = np.array([M.Pu[a] for L in pb.lines.values() for (_, a) in L["pairs"]])
    dmin = np.min(np.hypot(X[:, None, 0] - cnodes[None, :, 0], X[:, None, 1] - cnodes[None, :, 1]), axis=1)
    excl = (np.hypot(*(XB - FN.PIV_B).T) < FN.R_BORE + 0.3) | (dmin < 0.1)
    # the mesh has square pocket-end and hook-end corners (the part has R0.4 / a 0.10 chamfer): drop R/2 around them
    corners = np.array([[P.S_IN - T_LAYER, H.Z_STEP - T_LAYER], [P.S_IN - T_LAYER, P.Z_DEEP + T_LAYER],
                        [H.S_HOOK - H.G_RISER, H.Z_STEP - T_LAYER]])
    excl_c = excl | (np.min(np.hypot(X[:, None, 0] - corners[None, :, 0], X[:, None, 1] - corners[None, :, 1]), axis=1) < 0.2)
    scale = N_NS[(600, 0.3)] / W
    out = {}
    for stop in ("riser", "wall"):
        best = {}
        for k, sc in enumerate(S_TRAVEL):
            for fdir in (+1, -1):
                lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, INBOARD[stop], "free")
                u = pb.displacement(k, scale, 0.3, fdir, lam, lam_t)
                vm, smin, smax = SF.cell_stress(M, u, sel, 0.33)
                for name, (x0, z0, x1, z1) in SECTION_BOXES.items():
                    m = (XB[:, 0] >= x0) & (XB[:, 0] <= x1) & (XB[:, 1] >= z0) & (XB[:, 1] <= z1)
                    for tag, mm in (("all", m), ("excl", m & ~excl), ("excl_corners", m & ~excl_c)):
                        key = f"{name}|{tag}"
                        b = best.setdefault(key, {"vm_max": 0.0, "vm_p95": 0.0, "s_min": 0.0, "s_max": 0.0,
                                                  "cells": int(mm.sum())})
                        b["vm_max"] = max(b["vm_max"], round(float(vm[mm].max()), 1))
                        b["vm_p95"] = max(b["vm_p95"], round(float(np.percentile(vm[mm], 95)), 1))
                        b["s_min"] = min(b["s_min"], round(float(smin[mm].min()), 1))
                        b["s_max"] = max(b["s_max"], round(float(smax[mm].max()), 1))
        out[f"{stop}_stop"] = best
    return {"level": level, "doc": sections.__doc__, "N_ns": N_NS[(600, 0.3)], "boxes": out}


def summarise(res):
    summ = {}
    for F in (517, 600):
        for mu in (0.05, 0.15, 0.3):
            sub = [c for c in res["cases"] if c["F"] == F and c["mu"] == mu]
            row = {"N_ns": N_NS[(F, mu)]}
            for inb in INBOARD:
                sb = [c for c in sub if c["gaps"].endswith("_" + inb)]
                r = {}
                for ln in LINES:
                    best = max(sb, key=lambda c: c["lines"][ln]["R_N"])
                    bl = best["lines"][ln]
                    r[ln] = {"R_N_max": bl["R_N"], "at": [best["gaps"], best["s"], best["fdir"]],
                             "contact_at_Rmax": bl["contact"], "contact_len_at_Rmax": bl["contact_len_mm"],
                             "mean_on_contact_max_MPa": max(c["lines"][ln]["mean_on_contact_MPa"] for c in sb),
                             "avg_bearing_drawn_max_MPa": bl["avg_bearing_drawn_MPa"],
                             "p_node_peak_max_MPa": max(c["lines"][ln]["p_node_peak_MPa"] for c in sb)}
                row[inb] = r
            row["lcp_viol_um_max"] = max(c["lcp_viol_um"] for c in sub)
            row["balance_rel_max"] = max(c["balance_rel"] for c in sub)
            summ[f"{F}_{mu}"] = row
    return summ


def shoulder_spread():
    """R9b on the dry shoulder: R = mu N (frictionless walls, the FE resultant), over the TRIG-03 stack with
    TRIG-FIX's b 0.02-0.05, widths 6.55-6.60, N_ns run max and D12 corner max."""
    import itertools
    rows = []
    for reb, b, cd, e, r, w in itertools.product((0.44, 0.45, 0.46), (0.02, 0.035, 0.05), (0.11, 0.12, 0.13),
                                                 (0.0, 0.01, 0.02), (0.12, 0.13), (6.55, 6.60)):
        if cd + b < r - 1e-9:
            continue                                  # fouls: excluded by the TRIG-03 inspection (as in trig03_final)
        fl = min(reb - b - cd - e, reb - r - e)
        rows.append((fl, w, reb, b, cd, e, r))
    out = {}
    for key, Ntab in (("run_max", N_NS), ("corner_max", N_NS_CORNER)):
        for (F, mu), N in sorted(Ntab.items()):
            vals = [mu * N / (w * fl) for fl, w, *_ in rows]
            out[f"{key}_{F}_{mu}"] = {"N_ns": N, "min_MPa": round(min(vals), 1), "max_MPa": round(max(vals), 1)}
    fls = [x[0] for x in rows]
    out["flat_mm"] = [round(min(fls), 4), round(max(fls), 4)]
    out["n_stacks"] = len(rows)
    return out


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    if argv and argv[0] == "sections":
        r = sections(int(argv[1]) if len(argv) > 1 else 2)
        (HERE / "chk2v3_metal_nut_sections.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8",
                                                             newline="\n")
        print(json.dumps(r["boxes"], indent=1))
        return
    if argv and argv[0] == "tip":
        lv = [int(x) for x in argv[1:]] or [2, 3]
        with ProcessPoolExecutor(max_workers=1) as ex:
            res = list(ex.map(tip_study, lv))
        tout = HERE / "chk2v3_metal_nut_tip.json"
        tout.write_text(json.dumps({"doc": tip_study.__doc__, "runs": {f"L{r['level']}": {"n_nodes": r["n_nodes"],
                        "summary": r["summary"]} for r in res}}, indent=1) + "\n", encoding="utf-8", newline="\n")
        for r in res:
            print("level", r["level"], r["n_nodes"])
            for k, v in r["summary"].items():
                print(" ", k, v)
        return
    levels = [int(x) for x in argv] if argv else [1, 2]
    jobs = [(lv, r) for lv in levels for r in (0.40, 0.30)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        allres = list(ex.map(run, jobs))
    out = {"doc": __doc__.split("\n\n")[0], "W_mm": W, "S_travel": S_TRAVEL,
           "N_ns_run_max_N": {f"{k[0]}_{k[1]}": v for k, v in N_NS.items()},
           "N_ns_corner_max_N": {f"{k[0]}_{k[1]}": v for k, v in N_NS_CORNER.items()},
           "gap_sets": GAP_SETS, "shoulder_spread": shoulder_spread(), "runs": {}}
    for r in allres:
        key = f"L{r['level']}_Rend{r['R_END']:.2f}"
        out["runs"][key] = {k: r[k] for k in ("n_nodes", "pairs", "drawn_flat_mm")}
        out["runs"][key]["summary"] = summarise(r)
        out["runs"][key]["stresses_600_0.3_max"] = {
            lab: {f: max(c[f] for c in r["stresses"] if c["case"] == lab and c["F"] == 600)
                  for f in ("insert_tip_p1_max_MPa", "insert_p1_max_MPa", "al_hook_vm_p99_MPa", "al_hook_vm_max_MPa")}
            for lab in ("dry_wall", "dry_riser", "tied")}
        out["runs"][key]["stresses"] = r["stresses"]
        out["runs"][key]["friction"] = r["friction"]
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["shoulder_spread"]))
    for key, r in out["runs"].items():
        print(key, r["n_nodes"], r["pairs"], r["drawn_flat_mm"])
        for k in ("600_0.3", "517_0.3"):
            v = r["summary"][k]
            for inb in INBOARD:
                print(" ", k, inb, {ln: (v[inb][ln]["R_N_max"], v[inb][ln]["avg_bearing_drawn_max_MPa"],
                                         v[inb][ln]["mean_on_contact_max_MPa"], v[inb][ln]["contact_at_Rmax"])
                                    for ln in ("shoulder", "inboard_wall", "riser", "hook_face", "tip_floor")})
            print("  viol/balance", v["lcp_viol_um_max"], v["balance_rel_max"])
        print(" stresses", r["stresses_600_0.3_max"])


if __name__ == "__main__":
    main(sys.argv[1:])
