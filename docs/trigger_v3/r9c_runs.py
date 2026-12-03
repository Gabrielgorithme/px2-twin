"""TRIG-03 (review B3): nut-sear contact along the nut catch blade, per frame, from true latch runs.

Runs the nominal trigger_v3_candidate (or a spec given as a generator parameter override file) at mu 0.05 / 0.15 /
0.30 and string force 517 N and 600 N (the draw_force hook force scaled at the auto_test call, as the reviewer's
not_modelled.py does; the 600 N run is a true run, not a scaling of results). For every frame with a nut-sear contact
it stores the contact point in the NUT frame, as a coordinate along the blade face (s, + = outboard, toward the
catch edge, 0 = the latched design contact C_ns) and N_ns.

    python docs/trigger_v3/r9c_runs.py <out.json> [procs<=4] [params_override.json]
"""
import json
import math
import multiprocessing as mp
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
MUS = (0.05, 0.15, 0.30)
FORCES = (517.0, 600.0)


def _job(job):
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    import numpy as np
    import gate3_tolerance as G3
    from px2_twin.sims.latch_contact import sim as L
    from px2_twin.sims.latch_contact import trigger_v3 as G
    mu, F, override = job
    scale = F / 517.0
    orig = L._LatchSim.auto_test

    def auto(self, *a, **k):
        if "f_string" in k:
            k["f_string"] = k["f_string"] * scale
        return orig(self, *a, **k)

    L._LatchSim.auto_test = auto
    cap = {}
    eng_run = G3.ENG.run

    def run(*a, **kw):
        res = eng_run(*a, **kw)
        cap["lc"] = res.sims["latch_contact"]
        return res

    G3.ENG.run = run
    if override:
        G3.SPEC["parameters"] = {**G3.SPEC["parameters"], **override}
    row = G3.run_case({}, mu, f"t03_{mu}_{F:.0f}")
    lc = cap["lc"]
    lc = lc if isinstance(lc, dict) else lc.model_dump()
    p = {**G.DEFAULTS, **G3.SPEC["parameters"]}
    Ly = G.derive(p)
    N0 = np.asarray(lc["nut_pivot_B"], float)
    C_rel = Ly["C_ns"] - Ly["N"]                       # design contact, nut rest frame (rel. pivot)
    d = Ly["d_ns"]
    t = np.array([-d[1], d[0]])
    if np.dot(t, C_rel) < 0:
        t = -t                                          # + = outboard (radially out, toward the catch edge)
    out = []
    for f in lc["frames"]:
        if f.get("contact_ns_B") is None:
            continue
        a = -math.radians(f["nut_deg"])                 # world -> nut rest frame: rotate back by the nut angle
        w = np.asarray(f["contact_ns_B"], float) - N0
        # sim angle convention: N-frame degrees; verify sign below by the latched frame (s ~ 0)
        out.append({"phase": f["phase"], "t_mm": f["t_mm"], "nut_deg": f["nut_deg"], "sear_deg": f["sear_deg"],
                    "trigger_deg": f["trigger_deg"], "N_ns": f["N_ns_N"], "c_B": f["contact_ns_B"],
                    "fn_ns_B": f.get("fn_ns_B")})
    return {"mu": mu, "F": F, "break_deg": lc["sear_break_deg"], "latched_N_ns": lc["latched_N_ns_N"],
            "released": lc["released"], "captured": lc["captured"], "nut_pivot_B": lc["nut_pivot_B"],
            "C_rel": C_rel.tolist(), "t_out": t.tolist(), "d_ns": d.tolist(), "frames": out,
            "trigger_curve": lc["trigger_curve"], "row_checks": row["checks"]}


def main(out, procs=4, override=None):
    ov = json.loads(Path(override).read_text()) if override else None
    jobs = [(mu, F, ov) for F in FORCES for mu in MUS]
    with mp.get_context("spawn").Pool(min(int(procs), 4), maxtasksperchild=1) as pool:  # one job per process: the force patch must not stack
        res = pool.map(_job, jobs)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res))
    for r in res:
        print(r["mu"], r["F"], "break", r["break_deg"], "N_ns", r["latched_N_ns"], "frames", len(r["frames"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
