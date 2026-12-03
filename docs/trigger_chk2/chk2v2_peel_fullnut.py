"""TRIG-CHK2 (second pass): the nut insert peel model of chk2v2_peel_nut.py on the WHOLE nut, loaded as in the latch.

Boundary conditions instead of a clamped cut: the full TRIG-FIX nut outline with its Ø3.0 bore; the pin is rigid and
holds the bore nodes on the arc (+-60 deg) facing the pivot reaction; the string force acts horizontally (+x B) on the
front wall of the CAD string groove at B(-181.36, 25.0831) (sim.py CAD_STRING_GROOVE_Z_B; groove R2.75 about
(-184.1053, 25.0831)), sized for each unit sear load so that the moment about the pivot is zero (the latched nut is in
moment balance; the bore then carries force only). Everything else (insert, hook, bond lines, loads, outputs) as in
chk2v2_peel_nut.py.

    python docs/trigger_chk2/chk2v2_peel_fullnut.py      -> docs/trigger_chk2/chk2v2_peel_fullnut.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import chk2v2_peel_nut as H  # noqa: E402

P = H.P
OUT = HERE / "chk2v2_peel_fullnut.json"
PIV_B = np.array([-185.9867, 16.0])
STRING_B = np.array([-181.36, 25.0831])
R_BORE = 1.5


def loc(p):
    v = np.asarray(p) - P.C_NS
    return np.array([v @ P.T_OUT, -(v @ P.D_NS)])


PIV, STR = loc(PIV_B), loc(STRING_B)
# +x B in the local frame
EX = np.array([np.array([1.0, 0.0]) @ P.T_OUT, -(np.array([1.0, 0.0]) @ P.D_NS)])
H_MAX_FAR = {1: 0.25, 2: 0.15, 3: 0.08}


class FullNut(H.HookModel):
    def __init__(self, t, fit, E_a, walls, level, t_h, hook="bonded"):
        b = H.nut_local().bounds
        self._lo, self._hi = (b[0] - 0.1, b[1] - 0.1), (b[2] + 0.1, b[3] + 0.1)
        self.t_h, self.hook = t_h, hook
        self.t, self.t2, self.tw = t, t + fit, t
        self.E_a, self.walls, self.level, self.substrate = E_a, walls, level, "7075"
        h_min, nb, _ = P.LEVELS[level]
        h_max = H_MAX_FAR[level]
        tw = t
        S_IN = P.S_IN
        sb = [S_IN - tw, S_IN, S_IN + H.CH, S_IN - tw + H.R_POCKET, H.S_HOOK - H.G_RISER, H.S_HOOK, P.S_SH, P.S_SH + tw,
              P.S_NL, P.S_CH, P.S_OUT, PIV[0] - R_BORE, PIV[0] + R_BORE, STR[0]] + \
            [s + d for s in P.S_C for d in (-P.A_HZ, P.A_HZ)] + list(np.arange(-5.5, 1.5, 0.25))
        zb = [H.Z_STEP - t_h, H.Z_STEP, H.Z_STEP + H.CH, 0.0, P.Z_TIP, P.Z_TIP + self.t2, P.Z_LAND, P.Z_LAND + self.t2,
              P.Z_DEEP - H.CH, P.Z_DEEP, P.Z_DEEP + t, PIV[1] - R_BORE, PIV[1] + R_BORE, STR[1]] + \
            list(np.arange(-1.0, 3.0, 0.2))
        self.s = P.graded(sb, self._lo[0], self._hi[0], h_min, h_max)
        z = P.graded(zb, self._lo[1], self._hi[1], h_min, h_max)
        for z0, tt in ((P.Z_TIP, self.t2), (P.Z_DEEP, t), (P.Z_LAND, self.t2), (H.Z_STEP - t_h, t_h)):
            z = np.r_[z[(z <= z0 + 1e-9) | (z >= z0 + tt - 1e-9)], np.linspace(z0, z0 + tt, nb + 1)]
        self.z = np.unique(np.round(z, 9))
        from shapely.prepared import prep
        self.nut = prep(H.nut_local())
        self._cells()

    def mat(self, s, z):
        if (s - PIV[0]) ** 2 + (z - PIV[1]) ** 2 < R_BORE ** 2:
            return 0, None
        return super().mat(s, z)

    def solve(self, loads):
        """As P.Model.solve, with the bore arc facing `self.reaction_dir` fixed instead of the clamp cut."""
        cn = self.map[self.cells]
        X = self.Pu[cn]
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
        K = coo_matrix((Ke.ravel(), (np.repeat(dof, 8, axis=1).ravel(), np.tile(dof, (1, 8)).ravel())),
                       shape=(n, n)).tocsc()
        self._dof, self._Dm, self._a, self._b = dof, Dm, a, b
        out = []
        cache = {}
        for f in loads:
            # pivot reaction = -(sum of applied forces); fix the bore nodes within +-60 deg of the reaction direction
            # of the FIRST load (the latched normal load): one factorisation per model (memory); the reaction turns by
            # less than the friction angle between the cases
            f0 = loads[0]
            Fs = np.array([f0[0::2].sum(), f0[1::2].sum()])
            rdir = -Fs / np.linalg.norm(Fs)            # direction the pin pushes on the nut
            d = self.Pu - PIV
            r = np.hypot(d[:, 0], d[:, 1])
            on = np.abs(r - R_BORE) < 0.6 * (self.s[1] - self.s[0] + 0.2)
            on &= r < R_BORE + 0.25
            cosang = (d @ rdir) / np.maximum(r, 1e-12)      # the pin pushes the wall outward along rdir: contact there
            fixed = np.where(on & (cosang > 0.5))[0]
            key = tuple(fixed)
            if key not in cache:
                fd = np.r_[2 * fixed, 2 * fixed + 1]
                free = np.setdiff1d(np.arange(n), fd)
                cache[key] = (free, splu(K[free][:, free]))
            free, lu = cache[key]
            u = np.zeros(n)
            u[free] = lu.solve(f[free])
            out.append(u)
        return out

    def string_load(self):
        f = np.zeros(2 * len(self.Pu))
        d = np.hypot(*(self.Pu - STR).T)
        k = np.argsort(d)[:3]                         # spread over the three nearest boundary-region nodes
        for i in k:
            f[2 * i] += EX[0] / 3
            f[2 * i + 1] += EX[1] / 3
        return f

    def balanced(self, f):
        """f + the string force that zeroes the moment about the pivot."""
        fs = self.string_load()
        def mom(g):
            d = self.Pu - PIV
            return float((d[:, 0] * g[1::2] - d[:, 1] * g[0::2]).sum())
        return f - mom(f) / mom(fs) * fs, -mom(f) / mom(fs)


def run_combo(args):
    t, fit, E_a, walls, level, t_h, hook = args
    M = FullNut(t, fit, E_a, walls, level, t_h, hook)
    loads, fstr = [], []
    for sc in P.S_C:
        fn, an = M.balanced(M.face_load(sc, "n"))
        ft, at = M.balanced(M.face_load(sc, "t"))
        loads += [fn, ft]
        fstr += [an, at]
    us = M.solve(loads)
    res = {}
    for i, sc in enumerate(P.S_C):
        rn, rt = M.bond_stresses(us[2 * i]), M.bond_stresses(us[2 * i + 1])
        for mu in (0.05, 0.15, 0.30):
            for fdir in (+1, -1):
                lines = {}
                for tag in rn:
                    sn = rn[tag]["sn"] + fdir * mu * rt[tag]["sn"]
                    tau = rn[tag]["tau"] + fdir * mu * rt[tag]["tau"]
                    far = rn[tag]["dist_end"] > rn[tag]["t"]
                    mid = rn[tag]["mid"]
                    al = rn[tag]["along"][mid]
                    o = np.argsort(al)
                    smid, alm = sn[mid][o], al[o]
                    ds = np.gradient(alm) if len(alm) > 1 else np.array([0.0])
                    lines[tag] = {"peel_mid_peak": float(smid.max()), "peel_mid_at": float(alm[np.argmax(smid)]),
                                  "peel_peak_away": float(sn[far].max()) if far.any() else 0.0,
                                  "peel_peak_cell": float(sn.max()), "comp_peak_cell": float(-sn.min()),
                                  "comp_peak_away": float(-sn[far].min()) if far.any() else 0.0,
                                  "shear_peak_away": float(np.abs(tau[far]).max()) if far.any() else 0.0,
                                  "tension_len_mid": float(ds[smid > 0].sum()),
                                  "tension_force_mid": float((np.clip(smid, 0, None) * ds).sum())}
                if hook == "gap":
                    hf = lines["hook_face"]
                    Eg = M.E_a * 1e3 * 1e-6
                    lines["hook_gap_change_um"] = [-hf["comp_peak_cell"] / Eg * t_h * 1e3, hf["peel_peak_cell"] / Eg * t_h * 1e3]
                lines["string_per_N_ns"] = fstr[2 * i] + fdir * mu * fstr[2 * i + 1]
                res[f"s{sc}_mu{mu}_f{fdir:+d}"] = lines
    return {"t": t, "fit": fit, "E_a": E_a, "walls": walls, "level": level, "t_h": t_h, "hook": hook,
            "n_nodes": int(len(M.Pu)), "per_Nmm": res}


def scaled(r, F, mu, line, field):
    sc = H.N_NS[(F, mu)] / H.W
    best = (-1e18, None)
    for k, lines in r["per_Nmm"].items():
        if f"_mu{mu}_" in k and line in lines and lines[line][field] > best[0]:
            best = (lines[line][field], k)
    v = best[0] if field in ("tension_len_mid",) else best[0] * sc
    if field == "tension_force_mid":
        v = best[0] * sc * H.W                       # N over the insert width
    return round(v, 3), best[1]


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    if argv and argv[0] == "one":
        lv = int(argv[1]) if len(argv) > 1 else 1
        hook = argv[2] if len(argv) > 2 else "gap"
        r = run_combo((0.05, 0.0, 3.0, "free", lv, 0.02, hook))
        print("nodes", r["n_nodes"])
        for k, l in r["per_Nmm"].items():
            if "_mu0.3_" in k:
                sc = H.N_NS[(600, 0.3)] / H.W
                print(k, "string/N_ns", round(l["string_per_N_ns"], 3), "deep", round(l["deep_floor"]["peel_mid_peak"] * sc, 1),
                      "hook", round(l["hook_face"]["peel_mid_peak"] * sc, 1) if hook == "bonded" else
                      [round(x * sc, 2) for x in l["hook_gap_change_um"]])
        return
    combos = [(t, fit, E_a, walls, 2, t_h, hook) for t in (0.02, 0.05, 0.08) for fit in (0.0, 0.02) for E_a in (2.0, 3.0)
              for walls in ("bonded", "free") for t_h, hook in ((0.005, "bonded"), (0.02, "bonded"), (0.02, "gap"))]
    with ProcessPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(run_combo, combos))
    conv_jobs = [(0.05, 0.0, 3.0, "free", lv, 0.02, hook) for hook in ("gap", "bonded") for lv in (1, 2, 3)]
    with ProcessPoolExecutor(max_workers=1) as ex:
        conv = list(ex.map(run_combo, conv_jobs))
    lines = ("deep_floor", "tip_floor", "hook_face", "inboard_wall", "shoulder_wall")
    env = {}
    for F in (517, 600):
        for mu in (0.05, 0.15, 0.30):
            for hook in ("gap", "bonded"):
                for walls in ("free", "bonded"):
                    sub = [r for r in res if r["hook"] == hook and r["walls"] == walls]
                    for ln in lines:
                        if hook == "gap" and ln == "hook_face":
                            continue
                        for field in ("peel_mid_peak", "comp_peak_away", "shear_peak_away", "tension_len_mid",
                                      "tension_force_mid"):
                            vals = [scaled(r, F, mu, ln, field) for r in sub]
                            vals = [v for v in vals if v[1] is not None]
                            if vals:
                                lo, hi = min(v[0] for v in vals), max(vals, key=lambda v: v[0])
                                env[f"hook_{hook}|walls_{walls}|{F}|{mu}|{ln}|{field}"] = [lo, hi[0], hi[1]]
            gaps = [x for r in res if r["hook"] == "gap" for k, l in r["per_Nmm"].items() if f"_mu{mu}_" in k
                    for x in l["hook_gap_change_um"]]
            sc = H.N_NS[(F, mu)] / H.W
            env[f"hook_gap_change_um|{F}|{mu}"] = [round(min(gaps) * sc, 2), round(max(gaps) * sc, 2)]
    convrows = []
    for r in conv:
        row = {k: r[k] for k in ("t", "t_h", "hook", "walls", "level", "n_nodes")}
        for ln in lines:
            if r["hook"] == "gap" and ln == "hook_face":
                continue
            if any(ln in l for l in r["per_Nmm"].values()):
                row[ln + "_600_0.3_peel_mid_peak"] = scaled(r, 600, 0.3, ln, "peel_mid_peak")[0]
        if r["hook"] == "gap":
            sc = H.N_NS[(600, 0.3)] / H.W
            row["hook_gap_change_um_600_0.3"] = round(max(x for k, l in r["per_Nmm"].items() if "_mu0.3_" in k
                                                          for x in l["hook_gap_change_um"]) * sc, 2)
        convrows.append(row)
    sample = res[0]["per_Nmm"]["s-0.015_mu0.3_f+1"]["string_per_N_ns"]
    out = {"doc": __doc__.split("\n\n")[0], "W_mm": H.W, "N_ns_run_max_N": {f"{k[0]}_{k[1]}": v for k, v in H.N_NS.items()},
           "string_force_per_N_ns_latched_mu0.3": round(sample, 4), "envelope": env, "convergence": convrows}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in env.items():
        if "|600|0.3|" in k and "peel_mid_peak" in k or k.startswith("hook_gap"):
            print(k, v)
    for c in convrows:
        print(c)


if __name__ == "__main__":
    main(sys.argv[1:])
