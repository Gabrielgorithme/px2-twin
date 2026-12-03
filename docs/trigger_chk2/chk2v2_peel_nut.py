"""TRIG-CHK2 (second pass): peel of the nut catch insert on TRIG-FIX's layout, 7075 hook over the heel step.

Same 2D plane-strain continuum as docs/trigger_v3/trigchk2_peel.py (Q4 graded grid, epoxy continuum layers, 7075 on the
real nut outline clamped toward the pivot, steel insert), with TRIG-FIX's changes (docs/handoffs/TRIG-FIX.md 5.1, 5.2):
  * nut outline = docs/trigger_fix/trigfix_spec.json (land relief gone, hook, closing relief zones A/B, horn trim);
  * insert heel step 0.40 deep x 1.00 long (s -3.90..-2.90); hook face (7075) over it with an epoxy line t_h; hook end
    face at s -2.90 - G_RISER (slide clearance, unbonded);
  * both inboard insert corners chamfered 0.3 x 45 and both pocket corners R0.5 (7075 fillet), the corner gap unbonded;
  * floors bonded (t, fit as before), hook face bonded (t_h), inboard wall bonded with t or unbonded (both run);
  * width W 6.55 (least insert width), N_ns = TRIG-FIX run maxima per (F, mu) (trigfix_tables.json, R9a ns frames).
Sign: + normal stress on a bond line = tension (peel). The hook face line: + = the insert pulling away from the hook.
Every case: dowel at s -0.015 .. 1.345 (latched, creep, release slide, pull-away) x friction +-mu.

    python docs/trigger_chk2/chk2v2_peel_nut.py         -> docs/trigger_chk2/chk2v2_peel_nut.json
Loads simulated (2D twin); stresses and adhesive constants assumed; nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import trigchk2_peel as P  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.prepared import prep  # noqa: E402

SPEC = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"
OUT = HERE / "chk2v2_peel_nut.json"
S_HOOK, Z_STEP = -2.90, 0.40
CH, R_POCKET = 0.30, 0.50
G_RISER = 0.02
W = 6.55
TAB = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_tables.json").read_text())
N_NS = {}
for r in TAB["nominal"]:
    k = (int(r["F"]), r["mu"])
    N_NS[k] = max(N_NS.get(k, 0.0), max(v["N"] for v in r["R9a"]["ns"].values()))


def nut_local():
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    xy = np.asarray(spec["profiles_rel_B"]["nut"], float) + np.asarray(spec["pivots_B"]["nut"], float)
    v = xy - P.C_NS
    return Polygon(np.c_[v @ P.T_OUT, -(v @ P.D_NS)]).buffer(0)


class HookModel(P.Model):
    def __init__(self, t, fit, E_a, walls, level, t_h, s_clamp=-5.5, substrate="7075", hook="bonded"):
        self.t_h = t_h
        self.hook = hook          # "bonded": epoxy line; "gap": the same layer at E_a x 1e-6 (an open gap: its strain
        #                           sign tells whether the insert closes onto the hook (-) or moves away from it (+))
        self._sc = s_clamp
        # grid: reuse the parent's builder with extra break lines
        self.t, self.t2, self.tw = t, t + fit, t
        self.E_a, self.walls, self.level, self.substrate = E_a, walls, level, substrate
        h_min, nb, h_max = P.LEVELS[level]
        tw = self.tw
        S_IN = P.S_IN
        sb = [s_clamp, S_IN - tw, S_IN, S_IN + CH, S_IN - tw + R_POCKET, S_HOOK - G_RISER, S_HOOK, P.S_SH, P.S_SH + tw,
              P.S_NL, P.S_CH, P.S_OUT] + [s + d for s in P.S_C for d in (-P.A_HZ, P.A_HZ)]
        zb = [-4.0, Z_STEP - t_h, Z_STEP, Z_STEP + CH, 0.0, P.Z_TIP, P.Z_TIP + self.t2, P.Z_LAND, P.Z_LAND + self.t2,
              P.Z_DEEP - CH, P.Z_DEEP, P.Z_DEEP + t]
        self.s = P.graded(sb, s_clamp, P.S_OUT, h_min, h_max)
        z = P.graded(zb, -4.0, 6.0, h_min, h_max)
        for z0, tt in ((P.Z_TIP, self.t2), (P.Z_DEEP, t), (P.Z_LAND, self.t2), (Z_STEP - t_h, t_h)):
            z = np.r_[z[(z <= z0 + 1e-9) | (z >= z0 + tt - 1e-9)], np.linspace(z0, z0 + tt, nb + 1)]
        self.z = np.unique(np.round(z, 9))
        self.nut = prep(nut_local())
        self._cells()

    def mat(self, s, z):
        t, t2, tw, th = self.t, self.t2, self.tw, self.t_h
        S_IN, S_SH, S_NL, S_CH, S_OUT = P.S_IN, P.S_SH, P.S_NL, P.S_CH, P.S_OUT
        Z_DEEP, Z_TIP, Z_LAND = P.Z_DEEP, P.Z_TIP, P.Z_LAND
        # ---- insert (steel)
        heel = S_IN < s < S_HOOK and Z_STEP < z < Z_DEEP
        if heel and (s - S_IN) + (z - Z_STEP) < CH:
            heel = False                                           # top inboard chamfer
        if heel and (s - S_IN) + (Z_DEEP - z) < CH:
            heel = False                                           # bottom inboard chamfer
        if heel or (S_HOOK <= s < S_SH and 0 < z < Z_DEEP):
            return 1, None
        if S_SH < s < S_NL and 0 < z < Z_LAND:
            return 1, None
        if S_SH < s < S_OUT and 0 < z < Z_TIP:
            if s > S_CH and z > Z_TIP - (s - S_CH):
                return 0, None
            return 1, None
        # ---- pocket corner fillets R0.5 (7075) at the inboard wall s = S_IN - tw
        cs = S_IN - tw + R_POCKET
        for cz, inside in ((Z_STEP - th + R_POCKET, lambda: z < Z_STEP - th + R_POCKET),
                           (Z_DEEP + t - R_POCKET, lambda: z > Z_DEEP + t - R_POCKET)):
            if S_IN - tw < s < cs and inside() and (s - cs) ** 2 + (z - cz) ** 2 > R_POCKET ** 2 \
                    and Z_STEP - th < z < Z_DEEP + t:
                return 3, None
        # ---- bond lines
        if S_IN + CH < s < S_SH and Z_DEEP < z < Z_DEEP + t:
            return 2, "deep_floor"
        if S_NL < s < S_CH and Z_TIP < z < Z_TIP + t2:
            return 2, "tip_floor"
        if S_IN + CH < s < S_HOOK - G_RISER and Z_STEP - th < z < Z_STEP:
            return (2 if self.hook == "bonded" else 4), "hook_face"
        if S_IN - tw < s < S_IN and Z_STEP + CH < z < Z_DEEP - CH:
            return (2, "inboard_wall") if self.walls == "bonded" else (0, None)
        if S_SH < s < S_SH + tw and Z_LAND < z < Z_DEEP + t:
            return (2, "shoulder_wall") if self.walls == "bonded" else (0, None)
        # ---- voids around the insert
        if S_IN - tw <= s <= S_IN + CH + 1e-9 and Z_STEP - th <= z <= Z_DEEP + t:
            return 0, None                                         # corner gaps (chamfer vs fillet), unbonded
        if S_HOOK - G_RISER <= s < S_HOOK and z < Z_STEP:
            return 0, None                                         # riser slide clearance
        if S_HOOK <= s <= S_OUT and z < 0:
            return (3, None) if False else (0, None)
        if S_SH < s < S_NL and Z_LAND <= z < Z_LAND + t2:
            return 0, None
        if S_CH <= s < S_OUT and z < Z_TIP + t2:
            return 0, None
        if S_HOOK <= s <= S_OUT and z < Z_TIP:
            return 0, None
        if self.nut.contains(P._pt(s, z)):
            return 3, None
        return 0, None

    def D(self, m):
        if m == 4:
            return super().D(2) * 1e-6
        return super().D(m)

    def bond_stresses(self, u):
        rows = super().bond_stresses(u)
        # parent only knows its four tags: add the hook face (a floor-type line, normal = z)
        sel = np.where(self.tags == "hook_face")[0]
        if len(sel) == 0:
            return rows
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
        along = X[:, 0]
        lo, hi = along.min(), along.max()
        # insert below the line (z larger): insert moving +z away from the hook = sigma_zz > 0 = tension
        rows["hook_face"] = {"sn": sig[:, 1], "tau": sig[:, 2], "along": along,
                             "dist_end": np.minimum(along - lo, hi - along), "t": self.t_h,
                             "mid": P._mid_rows(X[:, 1])}
        return rows


LINES = ("deep_floor", "tip_floor", "hook_face", "inboard_wall", "shoulder_wall")


def hook_reaction(M, u):
    """Net normal force on the hook-face bond line (N per mm width, + = hook pressing the insert down = compression)."""
    r = M.bond_stresses(u)
    if "hook_face" not in r:
        return 0.0
    d = r["hook_face"]
    sel = np.where(M.tags == "hook_face")[0]
    X = M.Pu[M.map[M.cells[sel]]]
    width = X[:, 1, 0] - X[:, 0, 0]
    rows_ = np.unique(np.round(X[:, 0, 1], 9))
    nrow = len(rows_)
    return float(-(d["sn"] * width).sum() / nrow)


def run_combo(args):
    t, fit, E_a, walls, level, t_h, s_clamp = args[:7]
    hook = args[7] if len(args) > 7 else "bonded"
    M = HookModel(t, fit, E_a, walls, level, t_h, s_clamp, hook=hook)
    loads = [M.face_load(sc, k) for sc in P.S_C for k in ("n", "t")]
    us = M.solve(loads)
    res = {}
    for i, sc in enumerate(P.S_C):
        rn, rt = M.bond_stresses(us[2 * i]), M.bond_stresses(us[2 * i + 1])
        hn, ht = hook_reaction(M, us[2 * i]), hook_reaction(M, us[2 * i + 1])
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
                                  "peel_peak_cell": float(sn.max()),
                                  "comp_peak_away": float(-sn[far].min()) if far.any() else 0.0,
                                  "comp_peak_cell": float(-sn.min()),
                                  "shear_peak_away": float(np.abs(tau[far]).max()) if far.any() else 0.0,
                                  "tension_len_mid": float(ds[smid > 0].sum())}
                lines["hook_reaction_per_Nmm"] = hn + fdir * mu * ht
                res[f"s{sc}_mu{mu}_f{fdir:+d}"] = lines
    if hook == "gap":                                  # report the opening (mm) of the hook gap, not a stress
        for k, lines in res.items():
            hf = lines["hook_face"]
            Eg = M.E_a * 1e3 * 1e-6
            lines["hook_gap_change_um"] = [round(-hf["comp_peak_cell"] / Eg * t_h * 1e3, 3),
                                           round(hf["peel_peak_cell"] / Eg * t_h * 1e3, 3)]
    return {"t": t, "fit": fit, "E_a": E_a, "walls": walls, "level": level, "t_h": t_h, "s_clamp": s_clamp,
            "hook": hook, "n_nodes": int(len(M.Pu)), "per_Nmm": res}


def worst(per, mu, line, field="peel_mid_peak"):
    best = (-1e18, None)
    for k, lines in per.items():
        if f"_mu{mu}_" in k and line in lines and lines[line][field] > best[0]:
            best = (lines[line][field], k)
    return best


def summarise(r):
    rec = {k: r[k] for k in ("t", "fit", "E_a", "walls", "level", "t_h", "s_clamp", "n_nodes")}
    for F in (517, 600):
        for mu in (0.05, 0.15, 0.30):
            sc = N_NS[(F, mu)] / W
            for ln in LINES:
                for field in ("peel_mid_peak", "peel_peak_away", "comp_peak_away", "shear_peak_away", "tension_len_mid"):
                    v, k = worst(r["per_Nmm"], mu, ln, field)
                    if k is None:
                        continue
                    rec[f"{F}_{mu}_{ln}_{field}"] = round(v if field == "tension_len_mid" else v * sc, 2)
                    if field == "peel_mid_peak":
                        rec[f"{F}_{mu}_{ln}_{field}_at"] = k
            hr = [lines["hook_reaction_per_Nmm"] for k, lines in r["per_Nmm"].items() if f"_mu{mu}_" in k]
            rec[f"{F}_{mu}_hook_reaction_N"] = [round(min(hr) * sc * W, 1), round(max(hr) * sc * W, 1)]
    return rec


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    if argv and argv[0] == "one":
        r = run_combo((0.05, 0.0, 3.0, "free", int(argv[1]) if len(argv) > 1 else 1, 0.01, -5.5))
        rec = summarise(r)
        print(json.dumps({k: v for k, v in rec.items() if k.startswith("600_0.3") or k in ("n_nodes",)}, indent=0))
        return
    combos = [(t, fit, E_a, walls, 2, t_h, -5.5) for t in (0.02, 0.05, 0.08) for fit in (0.0, 0.02)
              for E_a in (2.0, 3.0) for walls in ("bonded", "free") for t_h in (0.005, 0.02)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run_combo, combos))
    recs = [summarise(r) for r in res]

    def peak_tension(rec, F=600, mu=0.3):
        return max(rec.get(f"{F}_{mu}_{ln}_peel_mid_peak", -1e9) for ln in LINES)

    w_all = max(recs, key=peak_tension)
    nominal = next(x for x in recs if (x["t"], x["fit"], x["E_a"], x["walls"], x["t_h"]) == (0.05, 0.0, 3.0, "free", 0.02))
    conv_jobs = []
    for x in (w_all, nominal):
        for lv in (1, 2, 3):
            conv_jobs.append((x["t"], x["fit"], x["E_a"], x["walls"], lv, x["t_h"], -5.5))
        for scl in (-6.0, -6.5):
            conv_jobs.append((x["t"], x["fit"], x["E_a"], x["walls"], 2, x["t_h"], scl))
    with ProcessPoolExecutor(max_workers=4) as ex:
        conv = [summarise(r) for r in ex.map(run_combo, conv_jobs)]
    env = {}
    for F in (517, 600):
        for mu in (0.05, 0.15, 0.30):
            for ln in LINES:
                for field in ("peel_mid_peak", "peel_peak_away", "comp_peak_away", "shear_peak_away", "tension_len_mid"):
                    for walls in ("free", "bonded"):
                        vals = [x[f"{F}_{mu}_{ln}_{field}"] for x in recs if x["walls"] == walls
                                and f"{F}_{mu}_{ln}_{field}" in x]
                        if vals:
                            env[f"{walls}|{F}|{mu}|{ln}|{field}"] = [min(vals), max(vals)]
            env[f"hook_reaction|{F}|{mu}"] = [min(x[f"{F}_{mu}_hook_reaction_N"][0] for x in recs),
                                             max(x[f"{F}_{mu}_hook_reaction_N"][1] for x in recs)]
    out = {"doc": __doc__.split("\n\n")[0], "W_mm": W, "N_ns_run_max_N": {f"{k[0]}_{k[1]}": v for k, v in N_NS.items()},
           "worst_combo": {k: w_all[k] for k in ("t", "fit", "E_a", "walls", "t_h")},
           "envelope": env, "convergence_and_clamp": conv, "combos": recs}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in env.items():
        if "|600|0.3|" in k and ("peel_mid_peak" in k or "comp_peak" in k) or k.startswith("hook_reaction"):
            print(k, v)
    for c in conv:
        print({k: c[k] for k in ("t", "t_h", "walls", "level", "s_clamp", "n_nodes")},
              {ln: c.get(f"600_0.3_{ln}_peel_mid_peak") for ln in LINES})


if __name__ == "__main__":
    main(sys.argv[1:])
