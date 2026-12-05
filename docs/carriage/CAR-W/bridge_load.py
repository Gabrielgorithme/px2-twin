"""CAR-W: the MidPlateV2 front bridge's load over the stroke (the strip's front-support reaction), E 40.

    python docs/carriage/CAR-W/bridge_load.py      # -> bridge_load_metrics.json

The front pin's normal force N1 (carriage_statics._carriage_point, build p2_pick, string force = hook force of
draw_legs_kink.json x 40/35) pushes on the top strip above the straight slot. The strip is taken simply supported
between x_B -186 (rear) and -5 (the bridge): front reaction V = |N1| (x_F + 186) / 181 (assumed support model).
Per side: V / 2. Share of one side's load on MidPlateV2: the front pin spans MidPlateV2 (|y| 3.5-7.5, centre 5.5) and
OutPlateV2 (|y| 10.5-12.5, centre 11.5) with the carriage plate between (lane centre |y| 9.05): lever rule
(9.05 - 5.5 ... ) -> MidPlateV2 takes (11.5 - 9.05) / (11.5 - 5.5) = 0.41 (assumed: rigid pin, simple supports).
midplate_bridge_fe.py applied 41 N, i.e. all of one side on MidPlateV2 with today's seat (kink 10.0).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from px2_twin.sims.carriage_statics.sim import _carriage_point  # noqa: E402
from px2_twin.twin.build import build_design, load_definition  # noqa: E402

SHARE_MID = (11.5 - 9.05) / (11.5 - 5.5)


def main():
    d = build_design(load_definition("p2_pick"))
    runs = json.loads((HERE / "draw_legs_kink.json").read_text(encoding="utf-8"))["runs"]
    out = {"task": "CAR-W", "model": __doc__.split("\n\n")[1], "share_MidPlateV2": round(SHARE_MID, 3), "runs": {}}
    for key, name in (("10.0", "today (kink 10.0)"), ("5.05", "CAR-W (kink 5.05 equivalent)")):
        best = None
        for r in runs[key]["rows"]:
            F = r["hook_N"] * 40.0 / 35.0
            p = _carriage_point(d, r["string_x_B"], F, runs[key]["brace_x_B"])
            xF = p.xR_B + d.carriage.dx
            V = abs(p.N1_N) * (xF + 186.0) / 181.0
            if best is None or V > best["V_total_N"]:
                best = dict(V_total_N=round(V, 1), string_x_B=r["string_x_B"], front_pin_x_B=round(xF, 2),
                            N1_N=round(p.N1_N, 1), F_N=round(F, 1))
        best["V_per_side_N"] = round(best["V_total_N"] / 2, 1)
        best["V_MidPlateV2_N"] = round(best["V_total_N"] / 2 * SHARE_MID, 1)
        out["runs"][name] = best
    out["labels"] = {"N1": "simulated (carriage_statics, E 40 scaling assumed)", "support and share": "assumed"}
    (HERE / "bridge_load_metrics.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
