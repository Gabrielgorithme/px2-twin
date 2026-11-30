"""Reviewer: effects the Gate 3 sweep did not vary, on the nominal design.
  - string force 600 N (the sim takes the draw_force hook force, 517 N; scaled here at the auto_test call)
  - trigger spring 150 N.mm +-20 %, sear spring 15 N.mm +-20 %
Same patching style as tools/latch_audit (wraps a sim function); nothing in the repo changes.

    python docs/trigger_v2/viz/review/not_modelled.py <out.json>
"""
import json
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
import gate3_tolerance as G3  # noqa: E402
from px2_twin.sims.latch_contact import sim as L  # noqa: E402

SCALE = {"f": 1.0}
_orig = L._LatchSim.auto_test


def _auto(self, *a, **k):
    if "f_string" in k:
        k["f_string"] = k["f_string"] * SCALE["f"]
    return _orig(self, *a, **k)


L._LatchSim.auto_test = _auto


def run(label, mu, f=1.0, trig=150.0, sear=15.0):
    SCALE["f"] = f
    b = G3.BASE
    old = (b.latch.trigger_spring_torque_Nmm, b.latch.sear_spring_torque_Nmm)
    b.latch.trigger_spring_torque_Nmm, b.latch.sear_spring_torque_Nmm = trig, sear
    try:
        r = G3.run_case({}, mu, f"nm_{label}")
    finally:
        b.latch.trigger_spring_torque_Nmm, b.latch.sear_spring_torque_Nmm = old
        SCALE["f"] = 1.0
    st = r["checks"].get("latch_corner_contact", {}).get("value")
    return {"label": label, "mu": mu, "string_scale": f, "trigger_spring": trig, "sear_spring": sear,
            "captured": r["captured"], "released": r["released"], "break": r["break_deg"], "pull": r["pull_N"],
            "N_ns": r["N_ns"], "N_st": r["N_st"], "R4": st, "hold": r["neutral_deg"], "push": round(r["min_push_deg"], 2),
            "interf": r["max_interf_mm"]}


def main(out):
    rows = []
    for mu in (0.05, 0.15, 0.30):
        rows.append(run("nominal_517N", mu))
        rows.append(run("string_600N", mu, f=600 / 517))
        for t in (120.0, 180.0):
            rows.append(run(f"trigger_spring_{t:.0f}", mu, trig=t))
        for s in (12.0, 18.0):
            rows.append(run(f"sear_spring_{s:.0f}", mu, sear=s))
        for row in rows[-6:]:
            print(row, flush=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
