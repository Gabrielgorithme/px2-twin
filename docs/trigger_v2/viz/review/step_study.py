"""Reviewer, R14: refine the solver steps well beyond the 2-level check and watch break / pull / R4 / hold.

    python docs/trigger_v2/viz/review/step_study.py <out.json> [case_name ...]   (case names from audit_out/review_runs/*.jsonl or 'nominal')
"""
import json
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
import gate3_tolerance as G3  # noqa: E402

TRIG = (0.25, 0.125, 0.0625, 0.03125, 0.015625)
TRAV = (0.05, 0.025)


def main(out, *cases):
    devs = {"nominal": {}}
    for f in ("mc.jsonl", "corners.jsonl"):
        p = ROOT / "audit_out/review_runs" / f
        if p.exists():
            for l in open(p):
                r = json.loads(l)
                devs.setdefault(r["case"], r["dev"])
    rows = []
    base = G3.BASE
    old = (base.solver.latch_travel_step_mm, base.solver.latch_trigger_step_deg)
    try:
        for case in (cases or ("nominal",)):
            for mu in (0.05, 0.15, 0.30):
                for tr in TRAV:
                    for ts in TRIG:
                        base.solver.latch_travel_step_mm, base.solver.latch_trigger_step_deg = tr, ts
                        r = G3.run_case(devs[case], mu, f"step_{case}")
                        st = r["checks"].get("latch_corner_contact", {}).get("value")
                        row = {"case": case, "mu": mu, "travel": tr, "trig": ts, "captured": r["captured"],
                               "released": r["released"], "break": r["break_deg"], "pull": r["pull_N"],
                               "R4": st, "hold": r["neutral_deg"], "push": round(r["min_push_deg"], 2),
                               "interf": r["max_interf_mm"]}
                        rows.append(row)
                        print(row, flush=True)
    finally:
        base.solver.latch_travel_step_mm, base.solver.latch_trigger_step_deg = old
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
