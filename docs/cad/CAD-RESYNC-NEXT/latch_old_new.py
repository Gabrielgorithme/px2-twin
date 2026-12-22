"""CAD-RESYNC-NEXT: the 2D latch sim of build p2_sized with the old and the new latch spec, nothing else changed: pull, travel
to the break, release. _LatchSim.auto_test at the build's own steps, friction and springs; the nut load is given.
The old spec has no stops_deg, so its run uses the stops the sim assumed before (sear close 2.0, nut open 46 deg).

    python docs/cad/CAD-RESYNC-NEXT/latch_old_new.py <old_spec.json>   -> latch_old_new.json
    (old_spec: git show main:data/twin/builds/p2_pick_latch_spec.json)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.sims.latch_contact import sim as LS  # noqa: E402
from px2_twin.twin.build import build_design, load_definition  # noqa: E402

old = Path(sys.argv[1]).resolve()
res = {"label": "simulated (2D latch_contact, build p2_sized, its own friction and springs)", "cases": []}
for F in (331.0, 408.0):
    for name, spec in (("old", old), ("new", None)):
        d = build_design(load_definition("p2_sized"))
        if spec is not None:
            d.latch.profile_spec_file = str(spec)
        s = LS._LatchSim(LS._build_latch_cfg(d, load_snapshot()))
        r, frames, curve = s.auto_test(travel_step=float(d.solver.latch_travel_step_mm), f_string=F, lt_spec=d.latch,
                                       trigger_step_deg=float(d.solver.latch_trigger_step_deg))
        held = [x for x in curve if x.sear_held]
        row = dict(spec=name, nut_load_N=F, mu=d.latch.mu, mu_st=d.latch.mu_st, captured=bool(r["captured"]), released=r["released"],
                   creep_deg=r["sear_break_deg"], peak_pull_N=round(max(x.F_trigger_N for x in held), 3),
                   pull_at_rest_N=round(held[0].F_trigger_N, 3), exact_poses=r["st_exact_poses"], polygon_poses=r["st_fallback_poses"])
        res["cases"].append(row)
        print(json.dumps(row), flush=True)
(HERE / "latch_old_new.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
