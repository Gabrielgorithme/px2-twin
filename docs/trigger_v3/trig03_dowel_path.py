"""TRIG-03 rework 2 (audit TRIG-03.2 F1): the nose dowel's path over the whole latch cycle (approach and capture,
rear stop, pull-away, trigger pull, fire) on the released candidate and on a TRIG-03 variant, frame by frame.

F1 was a 7075 tab of the step standing beyond the R_p periphery, in the dowel's path during cocking and after
release; the sear was pushed 1.43-1.54 deg further out. With the step clipped to the body the nut outline outside the
insert is the released one, so every frame must match: nut and sear angles, contact point and force, capture,
release, minimum push angle, interference.

    python docs/trigger_v3/trig03_dowel_path.py [params.json]      (default trig03_optA4_params.json; 6 runs, ~2 min)
Writes docs/trigger_v3/trig03_dowel_path_tables.json. Loads and angles `simulated` (2D latch twin, TRIG-01 solver).
"""
import json
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
HERE = Path(__file__).resolve().parent


def run(G3, params, mu, tag):
    cap = {}
    eng_run = G3.ENG.run

    def _run(*a, **k):
        res = eng_run(*a, **k)
        cap["lc"] = res.sims["latch_contact"]
        return res
    G3.ENG.run = _run
    base = dict(G3.SPEC["parameters"])
    try:
        G3.SPEC["parameters"] = {**base, **params}
        G3.run_case({}, mu, tag)
    finally:
        G3.SPEC["parameters"] = base
        G3.ENG.run = eng_run
    lc = cap["lc"]
    return lc if isinstance(lc, dict) else lc.model_dump()


def compare(a, b):
    fa, fb = a["frames"], b["frames"]
    out = {"n_frames": [len(fa), len(fb)]}
    for k in ("captured", "released", "sear_break_deg", "min_push_deg", "max_interf_mm", "peak_trigger_pull_N"):
        out[k] = [a.get(k), b.get(k)]
    per = {}
    for x, y in zip(fa, fb):
        ph = x["phase"]
        r = per.setdefault(ph, {"n": 0, "nut_deg": 0.0, "sear_deg": 0.0, "contact_ns_mm": 0.0, "N_ns": 0.0,
                                "phase_mismatch": 0})
        r["n"] += 1
        if y["phase"] != ph:
            r["phase_mismatch"] += 1
            continue
        for k in ("nut_deg", "sear_deg"):
            if x.get(k) is not None and y.get(k) is not None:
                r[k] = max(r[k], abs(x[k] - y[k]))
        ca, cb = x.get("contact_ns_B"), y.get("contact_ns_B")
        if ca and cb:
            r["contact_ns_mm"] = max(r["contact_ns_mm"], max(abs(ca[0] - cb[0]), abs(ca[1] - cb[1])))
        na, nb = x.get("N_ns"), y.get("N_ns")
        if na is not None and nb is not None:
            r["N_ns"] = max(r["N_ns"], abs(na - nb))
    out["max_abs_diff_by_phase"] = per
    return out


def main(f="docs/trigger_v3/trig03_optA4_params.json"):
    import gate3_tolerance as G3
    params = json.loads((ROOT / f).read_text(encoding="utf-8"))
    res = {"variant": f, "params": params, "provenance": "simulated (2D latch twin, TRIG-01 solver)", "mu": {}}
    for mu in (0.05, 0.15, 0.30):
        a = run(G3, {}, mu, f"trig03_dp_rel_{mu}")
        b = run(G3, params, mu, f"trig03_dp_var_{mu}")
        c = compare(a, b)
        res["mu"][f"{mu:.2f}"] = c
        print(mu, {k: v for k, v in c.items() if k != "max_abs_diff_by_phase"})
        for ph, r in c["max_abs_diff_by_phase"].items():
            print("   ", ph, r)
    (HERE / "trig03_dowel_path_tables.json").write_text(json.dumps(res, indent=1, default=str) + "\n",
                                                        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
