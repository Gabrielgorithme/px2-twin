"""CAD-RESYNC-NEXT: the latch sim of build p2_sized with the old and the new latch spec, nothing else changed: pull, travel to
the break, release. Old = the committed spec before this task (scratch copy or git show main:...).

    python docs/cad/CAD-RESYNC-NEXT/latch_old_new.py <old_spec.json>   -> latch_old_new.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/trigger_v3")]
import nut_pivot_cases as C  # noqa: E402  (its run_design: the latch sim at a given nut load)
from px2_twin.twin.build import build_design, load_definition  # noqa: E402

old = Path(sys.argv[1]).resolve()
res = {"label": "simulated (2D latch_contact, build p2_sized)", "cases": []}
for name, spec in (("old", old), ("new", None)):
    for F in (331.0, 408.0):
        d = build_design(load_definition("p2_sized"))
        if spec is not None:
            d.latch.profile_spec_file = str(spec)
        r, _ = C.run_design(d, F)
        o = r.sims["latch_contact"]
        o = o if isinstance(o, dict) else o.model_dump()
        row = dict(spec=name, nut_load_N=F, mu=d.latch.mu if hasattr(d.latch, "mu") else None, mu_st=d.latch.mu_st)
        row.update({k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items()
                    if isinstance(v, (int, float, bool)) and any(t in k for t in ("pull", "break", "travel", "captur", "releas", "deg", "rest"))})
        res["cases"].append(row)
        print(json.dumps(row), flush=True)
(HERE / "latch_old_new.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
