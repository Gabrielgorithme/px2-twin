"""TRIG-03 rework 6 (audit TRIG-03.4, SUP 2026-12-02 02:14): replace the hand-filed 7075 chamfer (F1).

Audit F1: R9b's band pass rested on a step-top chamfer filed to 0.11-0.13 and judged by eye. Brief section 4 Gate 3 gives
hand-filed features +-0.05 and D12 gives milled outlines +-0.02. This script compares the ways to make the root
clearance against the same R9b check (flat = min(h - c - b - e, h + d - r - e), as trig03_A7.flat_table), and runs the
A7 candidate FE (tip 0.74, r 0.12) on the foundation each new feature leaves under the tip near the root.

Options (c + d is what sets the flat: the vertical distance from the dry-seated tip back down to the top of the 7075
bearing face):
  a   filed 45 deg chamfer, nominal 0.12, +-0.05 (brief Gate 3)                          (audited, rework 5)
  a1  filed chamfer stopped by the dry fit: lower end r - 0.013 (heel feeler), upper +0.05 (filed)
  b   45 deg chamfer milled in the profile setup: its leg on the FILED face moves 1:1 with the face (+-0.05) plus the
      milled +-0.02 normal (x sqrt2 along the face)
  c   land milled in the profile setup (Z-level, read by the DTI against the deep floor like the step top; R1.0 ramp
      up to the step top outboard of it); the filed face only moves where the land starts
  d   land + square riser milled in a second setup (tool axis normal to the land): land read by the DTI as in c, riser
      0.06-0.14 from the face, no ramp

For c and d, c + d is accepted by the DTI reading of the land against the deep floor: R - z_land in 0.11..0.13
(target 0.12, DTI 0.01, two readings; R = insert rebate by micrometer). Lower end 0.11 = r_max 0.13 - b_min 0.02, so
the root clears the land at the thinnest bond line; upper end 0.13.

Loads `simulated` (run max N_ns 983.8 / 847.7 N; envelope 985.3), every stress `assumed`, nothing validated.

    python docs/trigger_v3/trig03_rework6.py flat
    python docs/trigger_v3/trig03_rework6.py fe [procs<=4]     (A7 tip 0.74 r 0.12, options c and d, mesh 0.001)
Writes docs/trigger_v3/trig03_rework6_tables.json (merged per part).
"""
import json
import math
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

OUT = HERE / "trig03_rework6_tables.json"
MU = 0.30
DRAG = {"286.8": 0.30 * 956.0, "295.1": 0.30 * 983.8, "295.6": 0.30 * 985.3, "517_254.3": 0.30 * 847.7}  # simulated
W = 6.4
LIM_R9B = 250.0
REBATE = (0.44, 0.45, 0.46)
B_BAND = (0.02, 0.05, 0.08)
E_HEEL = (0.0, 0.01, 0.02)
R_SPEC = (0.12, 0.125, 0.13)
D_FIT = (0.0, 0.02)
CD_LAND = (0.11, 0.12, 0.13)              # options c, d: c + d accepted by the DTI on the land
L_RISER = (0.06, 0.14)                    # option d: riser from the face (0.10 +- 0.02 milled +- 0.02 face/registration)
RAMP_R = 1.0                              # option c: tool radius of the ramp


def flat(reb, b, cd, e, r):
    return min(reb - b - cd - e, reb - r - e)


def mpa(fl, P):
    return round(P / (W * fl), 1) if fl > 0 else float("inf")


def worst_over(cases):
    """cases: iterable of (reb, b, cd, e, r, label). Rejects the cases where the root fouls the 7075 (cd + b < r)."""
    rows = []
    for reb, b, cd, e, r, lab in cases:
        fouls = cd + b < r - 1e-9
        fl = flat(reb, b, cd, e, r)
        rows.append({"rebate": reb, "b": b, "c_plus_d": round(cd, 4), "e": e, "r": r, "case": lab, "fouls": fouls,
                     "flat": round(fl, 4), **{f"MPa_{k}": mpa(fl, P) for k, P in DRAG.items()}})
    adm = [x for x in rows if not x["fouls"]]
    w = min(adm, key=lambda x: x["flat"])
    return {"n_cases": len(rows), "n_foul": len(rows) - len(adm), "worst": w,
            "fouls_possible": any(x["fouls"] for x in rows),
            "pass_295.6": bool(w["MPa_295.6"] <= LIM_R9B)}


def flat_options():
    out = {}
    base = [(reb, b, e, r) for reb in REBATE for b in B_BAND for e in E_HEEL for r in R_SPEC]
    # a: filed chamfer 0.12 +- 0.05, d 0..0.02 independent
    out["a_filed_chamfer_0.12_pm0.05"] = worst_over(
        (reb, b, c + d, e, r, f"c {c} d {d}") for reb, b, e, r in base for c in (0.07, 0.12, 0.17) for d in D_FIT)
    # a1: filed, stopped by the dry fit (heel feeler 0.02 at lever 1.51 -> interference < 0.0133); last strokes +0.05
    out["a1_filed_to_dry_fit"] = worst_over(
        (reb, b, cd, e, r, "dry-fit stop") for reb, b, e, r in base for cd in (r - 0.0133, r - 0.0065 + 0.05))
    # b: milled 45 deg chamfer in the profile setup, its face leg follows the filed face (+-0.05) and the milled
    #    normal offset (+-0.02 x sqrt 2 along the face)
    sp = 0.05 + 0.02 * math.sqrt(2)
    out["b_milled_chamfer_on_filed_face"] = worst_over(
        (reb, b, c + d, e, r, f"c {c:.3f} d {d}") for reb, b, e, r in base for c in (0.13 - sp, 0.13, 0.13 + sp)
        for d in D_FIT)
    # c, d: land read by the DTI: c + d in 0.11..0.13 whatever d is
    out["c_d_milled_land_DTI"] = worst_over(
        (reb, b, cd, e, r, "land") for reb, b, e, r in base for cd in CD_LAND)
    return out


# ---------------------------------------------------------------- foundation under the tip, options c and d
def gap_patch(g, option, cd=0.13, L=0.14):
    """Drawn gap under the back (seated, d = 0) with the land replacing the drawn chamfer near the root."""
    s, gap = g["s"], g["gap"].copy()
    x = s - g["s_sh"]
    if option == "d":
        m = (x >= 0) & (x <= L)
        gap[m] = np.fmax(gap[m], cd)
    elif option == "c":
        m = (x >= 0) & (x <= L)
        gap[m] = np.fmax(gap[m], cd)
        xr = x - L
        mr = (xr > 0) & (xr < math.sqrt(1 - (1 - cd) ** 2))
        gap[mr] = np.fmax(gap[mr], cd - (RAMP_R - np.sqrt(RAMP_R ** 2 - xr[mr] ** 2)))
    return gap


def _patched_sections(option, L):
    import trig03_rework4 as RW
    orig = RW.sections

    def sections(params, n=1461):
        g = orig(params, n)
        g["gap"] = gap_patch(g, option, L=L)
        return g
    RW.sections = sections


def fe_job(job):
    option, L, h_root = job
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(HERE))
    _patched_sections(option, L)
    import trig03_A7 as A7
    name = "A7 tip 0.74, r 0.12"
    res = A7.fe_variant((name, A7.FE_VARIANTS[name], h_root, None))
    summ = A7.summarise(res)
    return {"option": option, "L": L, "h_root": h_root, "summary": summ}


def r9c_station(option, L):
    """Station-rule bonded length (7075 within 0.05 under the back), A7 drawn, with the land."""
    import trig03_A7 as A7
    import trig03_rework4 as RW
    g = RW.sections(A7.params())
    if option != "drawn":
        g["gap"] = gap_patch(g, option, L=L)
    h_ = g["s"][1] - g["s"][0]
    strict = np.isfinite(g["gap"]) & (g["gap"] <= 0.05 + 1e-6)
    Ls = float(strict.sum() * h_)
    return {"bonded_len_mm": round(Ls, 3),
            "R9c_station_MPa_w6.4": {k: round(0.30 * P / (Ls * 6.4), 2) for k, P in
                                     (("983.8", 983.8), ("985.3", 985.3), ("847.7", 847.7))}}


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "flat"
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    old["provenance"] = ("drag = 0.30 x N_ns simulated (TRIG-12 run max 983.8 / 847.7, envelope 985.3, legacy 956.0); "
                         "bands: rebate by micrometer, b D12, e as ground, r gauge band, filed +-0.05 brief Gate 3, "
                         "milled +-0.02 D12; stresses assumed; nothing validated")
    if part == "flat":
        old["flat_options"] = flat_options()
        old["r9c_station"] = {"drawn_chamfer": r9c_station("drawn", 0),
                              "d_L0.14": r9c_station("d", 0.14), "d_L0.06": r9c_station("d", 0.06),
                              "c_L0.12": r9c_station("c", 0.12)}
        for k, v in old["flat_options"].items():
            print(k, v["worst"], "fouls possible:", v["fouls_possible"])
        print(json.dumps(old["r9c_station"], indent=1))
    elif part == "fe":
        procs = min(int(sys.argv[2]) if len(sys.argv) > 2 else 2, 4)
        jobs = [("d", 0.14, 0.001), ("c", 0.12, 0.001)]
        with mp.get_context("spawn").Pool(min(procs, len(jobs))) as pool:
            res = pool.map(fe_job, jobs)
        old["fe"] = {f"{r['option']}_L{r['L']}": r["summary"] for r in res}
        for k, v in old["fe"].items():
            print(k, v["MPa"]["517_runmax"], v["MPa"]["600_runmax"], v["verdict"])
    OUT.write_text(json.dumps(old, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
