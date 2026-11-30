"""Summarises the Gate 3 runs (scratch/gate3_mc_*.jsonl, scratch/gate3_corners.jsonl) rule by rule.
Run from DigitalTwin/:  python docs/trigger_v2/gate3_summary.py [mc_glob] [corners_file]"""
import glob, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]


def rules(r):
    c = r["checks"]; a = r.get("at_latch", {})
    r3 = a.get("st", {}).get("trigger"); r1 = min(a.get("ns", {"x": 0}).values()) if a.get("ns") else 0
    brk = r["break_deg"]
    out = {
        "capture": r["captured"], "release": bool(r["released"]),
        "R1 >= 1.0": r1 >= 1.0, "R3 0.8..1.0": r3 is not None and 0.8 <= r3 <= 1.0,
        "R4 >= 0.3 (D10)": c["latch_corner_contact"]["status"] == "PASS",
        "R6 (D11)": c["latch_hold_angle"]["status"] == "PASS",
        "R7 2..4 (>=1.5 always)": brk is not None and 1.5 <= brk,
        "R7 <= 4": brk is not None and brk <= 4.0 + 1e-9,
        "R8 pull <= 45": r["pull_N"] <= 45.0,
        "R12 interf 0": r["max_interf_mm"] == 0.0,
        "R12 push >= 12 and > atan(mu)": c["latch_push_angle"]["status"] == "PASS" and r["min_push_deg"] >= 12.0,
    }
    vals = {"R1": r1, "R3": r3, "R4": c["latch_corner_contact"]["value"], "R6": r["neutral_deg"], "R7": brk,
            "R8": r["pull_N"], "push": r["min_push_deg"], "interf": r["max_interf_mm"], "th_rear": r.get("th_rear")}
    return out, vals


def summarise(rows, label):
    print(f"== {label}: {len(rows)} runs")
    keys = list(rules(rows[0])[0].keys())
    for k in keys:
        fails = [r for r in rows if not rules(r)[0][k]]
        print(f"  {k:32s} pass {len(rows) - len(fails):4d}/{len(rows)}" + (f"   fails: " + ", ".join(f"{r['case']}@mu{r['mu']}" for r in fails[:6]) if fails else ""))
    for mu in sorted({r["mu"] for r in rows}):
        sub = [rules(r)[1] for r in rows if r["mu"] == mu and r["captured"]]
        def rng(k):
            v = [s[k] for s in sub if isinstance(s[k], (int, float))]
            return f"{min(v):.3f}..{max(v):.3f}" if v else "-"
        print(f"  mu {mu}: " + " | ".join(f"{k} {rng(k)}" for k in ("R1", "R3", "R4", "R6", "R7", "R8", "push", "interf", "th_rear")))


if __name__ == "__main__":
    mc_glob = sys.argv[1] if len(sys.argv) > 1 else "scratch/gate3_mc_*.jsonl"
    co_file = sys.argv[2] if len(sys.argv) > 2 else "scratch/gate3_corners.jsonl"
    mc = [json.loads(l) for f in sorted(glob.glob(str(ROOT / mc_glob))) for l in open(f)]
    co = [json.loads(l) for l in open(ROOT / co_file)]
    summarise(co, "one-at-a-time band ends")
    summarise(mc, "Monte Carlo (300 as-built instances x 2 friction ends)")
