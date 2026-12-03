"""TRIG-CHK1 rerun on TRIG-FIX's layout (docs/handoffs/TRIG-FIX.md, docs/trigger_fix/trigfix_spec.json).

Verification only. Same machinery as chk1.py (run_case, rules, R9a Hertz/tilt model), wired to TRIG-FIX's spec through
docs/trigger_fix/trigfix.py (its _spec_for, contact lengths 6.4 / 4.4 mm, finger groove, R8 model set). What this
file adds to TRIG-FIX's own runs:
  * R9a at the acceptance tilts 2.0 and 5.6 mrad beside TRIG-FIX's 1.3 mrad chain, on every run
  * nominal runs at the edge-break band ends 0.05 / 0.20 mm
  * Monte Carlo yield at the D12 and the wide bands, mu 0.05 / 0.15 / 0.30 (TRIG-FIX ran corners only)
  * R8 corners with the pivot holes at +-0.01 (fix option for the D12 R8 corners)

    python docs/trigger_chk1/chk1_fix.py nominal              12 nominal + 8 edge-break runs
    python docs/trigger_chk1/chk1_fix.py mc <band> <n> <seed> <F>
    python docs/trigger_chk1/chk1_fix.py mc_fix <n> <seed> <F>  TRIG-FIX drawn tolerances (faces 0.04 / 0.01, plate holes 0.01)
    python docs/trigger_chk1/chk1_fix.py corners_tight <F>    pivot band ends at part 0.01 + plate 0.01
    python docs/trigger_chk1/chk1_fix.py groove <half> <s>    R8 re-read of the stored runs on another finger groove
    python docs/trigger_chk1/chk1_fix.py groove_profile       the decided groove (+-3.0 at s +0.25) as CAD-D draws it
    python docs/trigger_chk1/chk1_fix.py tables               -> docs/trigger_chk1/chk1_fix_tables.json
Raw rows: audit_out/chk1_fix/*.jsonl (ignored by git). Every run is a true run at 517 or 600 N, never scaled.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
for q in (ROOT, ROOT / "docs" / "trigger_v3", HERE, ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))

import chk1  # noqa: E402
import trigfix as T  # noqa: E402  (patches chk1._spec_for, L_NS, L_ST)

OUT = ROOT / "audit_out" / "chk1_fix"
TABLES = HERE / "chk1_fix_tables.json"
TILTS = (0.0, 0.0013, 0.002, 0.0056)       # 1.3: TRIG-FIX chain; 2.0 .. 5.6: the acceptance's band
chk1.TILTS = TILTS
T.TILTS = TILTS
# (mu at nut-sear / string / closer, mu_st of the roller): the R8 extremes and the middle
FRICTION = ((0.05, 0.001), (0.15, 0.003), (0.30, 0.005))


def run_parallel(tasks, name):
    T.run_parallel(tasks, OUT / name)


def tables():
    arms = T.finger_arms()
    res = {"provenance": "simulated (2D latch twin, true runs at 517 / 600 N, never scaled); roller friction, Hertz "
                         "and tilt model, finger groove band assumed", "tilts_rad": TILTS, "friction": FRICTION,
           "finger_groove": arms}
    for p in sorted(OUT.glob("*.jsonl")):
        rows = [json.loads(l) for l in p.read_text().splitlines()]
        tab, agg = [], {}
        for r in sorted(rows, key=lambda r: (r["case"], r["F_case"], r["mu"])):
            if "error" in r:
                tab.append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "error": r["error"]})
                continue
            ru = T.rules(r, arms)
            feats = {k: sorted({v["feature"] for v in r["R9a"][k].values()}) for k in ("ns", "st")}
            tab.append({"case": r["case"], "F": r["F_case"], "mu": r["mu"], "mu_st": r.get("mu_st"),
                        "edge_break_mm": r.get("edge_break_mm"), "rules": {k: [v, ok] for k, (v, ok) in ru.items()},
                        "N_ns": r["N_ns"], "N_st": r["N_st"], "R9a_features": feats, "R14": r.get("R14")})
            for k, (v, ok) in ru.items():
                key = f"{k}|F{int(r['F_case'])}|mu{r['mu']:.2f}"
                a = agg.setdefault(key, {"n": 0, "pass": 0, "min": None, "max": None})
                a["n"] += 1
                a["pass"] += int(bool(ok))
                for x in ([v.get("lower_N"), v.get("upper_N"), v.get("lower_incl_legacy_N")] if isinstance(v, dict)
                          else [v]):
                    if isinstance(x, (int, float)) and not isinstance(x, bool):
                        a["min"] = x if a["min"] is None else min(a["min"], x)
                        a["max"] = x if a["max"] is None else max(a["max"], x)
        res[p.stem] = tab
        res[p.stem + "_yield"] = agg
    TABLES.write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    import multiprocessing as mp
    mp.freeze_support()
    mode = sys.argv[1]
    if mode == "nominal":
        tasks = [(f"nominal_st{ms:.3f}", {"_mu_st": ms}, mu, F, False, "eye40") for F in T.LOADS for mu in T.MUS
                 for ms in T.MU_ST]
        tasks += [(f"eb{eb:.2f}_st{ms:.3f}", {"edge_break_mm": eb, "_mu_st": ms}, mu, F, False, "eye40")
                  for F in T.LOADS for eb in (0.05, 0.20) for mu, ms in ((0.05, 0.001), (0.30, 0.005))]
        run_parallel(tasks, "nominal.jsonl")
    elif mode == "mc":
        band, n, seed, F = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        rng = np.random.default_rng(seed)
        devs = [chk1.sample(rng, chk1.BANDS[band]) for _ in range(n)]
        tasks = [(f"mc{band}{seed}_{i}", {**dev, "_mu_st": ms}, mu, F, False, "eye40") for i, dev in enumerate(devs)
                 for mu, ms in FRICTION]
        run_parallel(tasks, f"mc_{band}_{int(F)}.jsonl")
    elif mode == "mc_fix":
        # TRIG-FIX's drawn tolerances as a band (fix option for the D12 R6 / R8 misses): insert catch face +-0.04,
        # block face ground +-0.01 (TRIG-FIX 5.5), plate holes +-0.01 (TRIG-FIX 6), part bores +-0.02, pin play in
        # the H6/h5 plate bores up to 0.010 (TRIG-FIX 4). Sampled in this process: workers never sample.
        n, seed, F = int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
        rng = np.random.default_rng(seed)
        chk1.CLR = 0.010
        b = dict(chk1.BANDS["d12"], PIV_PART=0.02, PIV_PLATE=0.01)
        devs = []
        for _ in range(n):
            dev = chk1.sample(rng, b)
            dev["tol_ns_face_mm"] = float(rng.uniform(-0.04, 0.04))
            dev["tol_st_face_mm"] = float(rng.uniform(-0.01, 0.01))
            devs.append(dev)
        tasks = [(f"mcfix{seed}_{i}", {**dev, "_mu_st": ms}, mu, F, False, "eye40") for i, dev in enumerate(devs)
                 for mu, ms in FRICTION]
        run_parallel(tasks, f"mc_fix_{int(F)}.jsonl")
    elif mode == "corners_tight":
        F = float(sys.argv[2])
        b = dict(chk1.BANDS["d12"], PIV_PART=0.01, PIV_PLATE=0.01)
        cs = [(n, d) for n, d in chk1.corner_cases(b) if n.startswith(("pivot_", "tol_ns_face"))]
        tasks = [(f"tight_{n}", {**dev, "_mu_st": ms}, mu, F, False, "eye40") for n, dev in cs
                 for mu, ms in ((0.05, 0.001), (0.30, 0.005))]
        run_parallel(tasks, f"corners_tight_{int(F)}.jsonl")
    elif mode == "groove":
        # R8 fix option: re-read every stored true run on a finger groove of half-width <half> mm centred at s <s> mm
        # on the CAD R26 edge. Same runs, same torques; only the finger arm band changes (the load is never scaled).
        half, s = float(sys.argv[2]), float(sys.argv[3])
        T.GROOVE_S, T.GROOVE_HALF = s, half
        arms = T.finger_arms()
        out = {"arms": arms}
        for p in sorted(OUT.glob("*.jsonl")):
            rows = [json.loads(l) for l in p.read_text().splitlines()]
            r8 = [T.rules(r, arms)["R8"] for r in rows if "error" not in r]
            out[p.stem] = {"runs": len(r8), "fail": sum(not ok for _, ok in r8),
                           "lower_min_N": min(v["lower_N"] for v, _ in r8),
                           "upper_max_N": max(v["upper_N"] for v, _ in r8)}
        print(json.dumps(out, indent=1))
    elif mode == "groove_profile":
        # Decided groove (lock section 3, 12-03): finger held within s +0.25 +- 3.0 mm on the CAD R26 front edge.
        # Drawn as a cylindrical scallop R_G (axis along y, through the blade) whose R_F lip roundings are tangent to
        # the R26 edge exactly at the band ends, so no finger-bearing surface lies outside the band R8 was read on.
        import math
        import pull_model_r8 as R8
        P, c, R, _, _ = R8.edge()
        s0, band, rg, rf = 0.25, 3.0, 4.0, 0.5
        u = (-math.cos(s0 / R), math.sin(s0 / R))                     # c -> groove centre on the edge
        v = (math.sin(s0 / R), math.cos(s0 / R))                      # along +s (up the edge)

        def cut(half):                                                # cutter-centre distance from c, sharp lips at +-half
            th = half / R
            return R * math.cos(th) - math.sqrt(rg ** 2 - (R * math.sin(th)) ** 2)

        def fillet(D):                                                # R_F lip centre in (u, v) coords
            a, b = R + rf, rg + rf
            x = (a * a - b * b + D * D) / (2 * D)
            return x, math.sqrt(a * a - x * x)

        lo, hi = 1.0, band
        for _ in range(60):                                           # sharp half-span whose roundings end at +-band
            m = (lo + hi) / 2
            x, y = fillet(cut(m))
            lo, hi = (m, hi) if math.atan2(y, x) * R < band else (lo, m)
        D = cut(m)
        x, y = fillet(D)
        B = lambda d, e: [round(c[0] + d * u[0] + e * v[0], 4), round(c[1] + d * u[1] + e * v[1], 4)]
        lips = []
        for sg in (-1, 1):
            F = B(x, sg * y)
            k = R / (R + rf)
            lips.append({"s_mm": round(s0 + sg * band, 4), "fillet_centre_B": F,
                         "tangent_on_R26_B": [round(c[0] + (F[0] - c[0]) * k, 4), round(c[1] + (F[1] - c[1]) * k, 4)],
                         "tangent_on_scallop_B": [round(c[0] + D * u[0] + (F[0] - c[0] - D * u[0]) * rg / (rg + rf), 4),
                          round(c[1] + D * u[1] + (F[1] - c[1] - D * u[1]) * rg / (rg + rf), 4)],
                         "R8_point": R8.point(P, c, R, s0 + sg * band)})
        print(json.dumps({"edge": {"c_B": c, "R": R, "pivot_B": P}, "centre_on_R26_B": R8.point(P, c, R, s0)["point_B"],
                          "scallop_R": rg, "cutter_centre_B": B(D, 0), "bottom_B": B(D + rg, 0),
                          "depth_below_R26_mm": round(D + rg - R, 4), "sharp_intersection_half_mm": round(m, 4),
                          "lip_round_R": rf, "lips": lips}, indent=1))
    elif mode == "tables":
        r = tables()
        print(json.dumps({k: v for k, v in r.items() if k.endswith("_yield")}, indent=1, default=str)[:20000])
