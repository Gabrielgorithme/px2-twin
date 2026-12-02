"""TRIG-23: trace of the solver-step dependence of the v3b16 break at mu 0.30 (SUP-1796188280).

run:  python docs/trigger_v3/break_step_trace.py [runs_dir]   (runs_dir holds mc.jsonl, gate3 seed-777 instances;
      default <OneDrive PX2>/DigitalTwin/audit_out/review_runs). 6 latch runs, 4 workers, ~2 min. simulated.

Prints, per (case, step /1, /2, /4), the break and the string height sy / string x / nut angle at the start of the pull.

Result on run2/TRIG-23 (MSI, 2026-12-02), v3b16, 517 N, mu 0.30:
  mc777_102  break 4.32861 / 4.32861 / 4.33179 deg   sy 7.963535 / 7.963800 / 7.965057 mm   nut 0.567457 deg at all
  mc777_193  break 4.36548 / 4.36548 / 4.36157 deg   sy 7.899963 / 7.901857 / 7.904303 mm   nut 0.591811 deg at all
Trace: the pull statics give bit-identical nut and sear angles at every step; the latching phase (move_to / relax,
travel-step dependent, TOL 0.004 mm) leaves the string at a step-dependent height sy. The string contact on the faceted
NutV2 groove changes facet at a trigger angle that moves with sy (contact arm 9.34 -> 9.12-9.13 mm), and
_hold_string_mode (TRIG-12 rework 2) switches the hold torque flat <-> contact, pose by pose, where that arm enters or
leaves cad_seat arm +- SEAT_MATCH_TOL_MM (9.0831 +- 0.05). mc777_102 at /4: contact from 4.1875 deg, back to flat at
4.328 deg (arm 9.1333 > 9.1331). The break follows the mode, not the step: bound 0.0039 deg (16 x 2^-12). Check:
with hold_string_mode = "flat" forced, /1 and /4 give the same break, 4.33179 (mc777_102) and 4.36548 deg (mc777_193). See
_LatchSim._hold_string_mode in px2_twin/sims/latch_contact/sim.py for the effect on R4 / R6 / R7 / R8.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEFAULT_RUNS = Path.home() / "OneDrive" / "PX2" / "DigitalTwin" / "audit_out" / "review_runs"


def _one(job):
    case, dev, step_div = job
    sys.path[:0] = [str(ROOT), str(HERE)]
    import nut_pivot_cases as C
    from px2_twin.sims.latch_contact import sim as S
    seen = {}
    orig = S._LatchSim._static_pull

    def sp(self, *a, **k):
        seen.update(sy=self.sy, sx=self.sx, nut=self.nut.deg)
        return orig(self, *a, **k)

    S._LatchSim._static_pull = sp
    row = C.run_job(("v3b16", case, dev, 0.30, 517.0, step_div, None))
    return {"case": case, "step_div": step_div, "break_deg": row["break_deg"], "R4_mm": row["R4_mm"],
            "pull_N": row["pull_N"], **{k: round(v, 9) for k, v in seen.items()}}


def main(runs_dir: Path) -> None:
    devs = {}
    for line in open(runs_dir / "mc.jsonl"):
        r = json.loads(line)
        devs.setdefault(r["case"], r["dev"])
    jobs = [(c, devs[c], s) for c in ("mc777_102", "mc777_193") for s in (1.0, 2.0, 4.0)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        for r in ex.map(_one, jobs):
            print(json.dumps(r))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RUNS)
