"""TWIN-TRUTH-FIX: does the latch still work when the nut starts less than fully open (after a shot, a let-down)?

    python -m docs.trigger_hw.nut_start          -> docs/trigger_hw/nut_start.json (3 processes, about 3 min)

The nut has no spring and stays where it stopped. latch_contact always starts it at its stop; this starts it at other angles
and runs the sim's own cocking stroke, relax and pull-away. The sim says "latched" for all of them: what goes wrong below the
limit is the string, which closes the nut ahead of itself on the way back and is squeezed. With the closer as drawn
(latch_margin.drawn_closer) and with the sim's own. Simulated, rigid outlines."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("nut_start.json")
STARTS_DEG = (33.0, 30.0, 28.0, 27.0, 26.0, 25.0, 24.0, 22.0, 20.0, 10.0, 6.0)     # 33: where a let-down leaves it


def cock_from(case: tuple[float, bool]) -> dict:
    start_deg, drawn = case
    sys.path.insert(0, str(REPO))
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import sim as LS
    from px2_twin.sims.latch_contact.latch_margin import drawn_closer, put_drawn_closer
    from px2_twin.toy import latch_trace as LT
    from px2_twin.twin.build import build_design, load_definition

    d, snap = build_design(load_definition("p2_sized")), load_snapshot()
    cfg = LS._build_latch_cfg(d, snap)
    cfg["nut"]["start"], cfg["nut"]["startAngle"] = "angle", start_deg
    if drawn:
        put_drawn_closer(cfg, drawn_closer(d))
        cfg["nut"]["thMin"] = -30.0     # the drawn closer turns the nut past the sim's own -15, which is no feature of the CAD
    s = LS._LatchSim(cfg)
    s.reset()
    LT.run_legs(d, snap, [(0.0, "approach"), (None, "relax60"), (s.tMax, "pull_away")], float(d.solver.latch_travel_step_mm), sim=s)
    r = {"start_deg": start_deg, "closer": "drawn" if drawn else "sim", "sim_latched": bool(s.latched), "squeeze_mm": round(float(s.metrics["maxInterf"]), 3),
         "squeezed": str(s.metrics["interfWhat"])}
    print(json.dumps(r), flush=True)
    return r


def main() -> None:
    with ProcessPoolExecutor(3) as ex:
        rows = list(ex.map(cock_from, [(a, True) for a in STARTS_DEG] + [(a, False) for a in (28.0, 27.0)]))
    ok = [r["start_deg"] for r in rows if r["closer"] == "drawn" and r["sim_latched"] and r["squeeze_mm"] < 0.01]
    OUT.write_text(json.dumps({"label": "simulated (latch_contact, rigid outlines)", "harmless_from_deg": min(ok), "rows": rows}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
