"""Reviewer, IF-1: what if the midarm eye (R 3.97 about the rear pin, the only thing in the nut's y band at the rear
pin in the CAD export) closes the nut instead of the twin's closer-rod bushing?

Variant "eye": closer rod pin and closer bushing removed; rear bushing replaced by a circle R_EYE about the rear pin.
Variant "eye+closer": eye added, closer kept (both present).
Same patching approach as tools/latch_audit (wraps latch_contact._build_latch_cfg); nothing in the repo is changed.

    python docs/trigger_v2/viz/review/if1_eye.py <out.json> [corners | sweep]
    sweep: eye radius 3.0..3.8 with the closer kept, nominal, mu 0.05 / 0.30
"""
import copy
import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
import gate3_tolerance as G3  # noqa: E402
from px2_twin.sims.latch_contact import sim as L  # noqa: E402

R_EYE = 3.97
MODE = {"v": "twin"}
_orig = L._build_latch_cfg


def _circle_n(r, n=96):
    return [[r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)] for i in range(n)]


def patched(design, cad):
    cfg = _orig(design, cad)
    if MODE["v"] == "twin":
        return cfg
    cfg = copy.deepcopy(cfg)
    bush = [b for b in cfg["bushings"] if b["name"] != "rear bushing"]
    if MODE["v"] == "eye":
        bush = [b for b in bush if b["name"] != "closer bushing"]
        cfg["slider"]["pins"] = [p for p in cfg["slider"]["pins"] if p["name"] != "closer rod"]
    bush.append({"name": "midarm eye", "pin": 0, "follow": "track", "hitsNut": True, "poly": _circle_n(R_EYE)})
    cfg["bushings"] = bush
    return cfg


L._build_latch_cfg = patched
KEEP = ("case", "mu", "captured", "released", "break_deg", "neutral_deg", "pull_N", "N_ns", "N_st", "max_interf_mm",
        "interf_what", "min_push_deg", "th_rear", "at_latch", "checks")


def sweep(out):
    global R_EYE
    MODE["v"] = "eye+closer"
    rows = []
    for R in (3.0, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.97):
        R_EYE = R
        for mu in (0.05, 0.30):
            r = G3.run_case({}, mu, f"if1_sweep_{R}")
            rows.append({"R_eye": R, **{k: r[k] for k in KEEP}})
            print(R, mu, r["captured"], round(r["th_rear"], 2), round(r["min_push_deg"], 1), round(r["max_interf_mm"], 3), r["interf_what"], flush=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))


def main(out, which="nominal"):
    if which == "sweep":
        return sweep(out)
    cases = [("nominal", {})]
    if which == "corners":
        a = G3.PIV_PART + G3.PIV_PLATE + G3.CLR
        for ax in (0, 1):
            for s in (-a, a):
                v = {"nut": [0, 0], "sear": [0, 0], "trigger": [0, 0]}
                v["nut"][ax] = s
                cases.append((f"pivot_nut[{'xz'[ax]}]{s:+.3f}", {"_piv": v}))
        for s in (-G3.FACE, G3.FACE):
            cases.append((f"tol_ns_face_mm{s:+.2f}", {"tol_ns_face_mm": s}))
        for s in (-G3.OFFSET, G3.OFFSET):
            cases.append((f"offset_nut{s:+.2f}", {"tol_offset_mm": {"nut": s, "sear": 0, "trigger": 0}}))
    rows = []
    for v in ("twin", "eye", "eye+closer"):
        MODE["v"] = v
        for name, dev in cases:
            for mu in (0.05, 0.15, 0.30):
                r = G3.run_case(dev, mu, f"if1_{v}_{name}")
                rows.append({"variant": v, **{k: r[k] for k in KEEP}})
                print(v, name, mu, r["captured"], r["released"], round(r["th_rear"], 2), round(r["min_push_deg"], 1),
                      r["max_interf_mm"], r["interf_what"], r["break_deg"], r["pull_N"], flush=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
