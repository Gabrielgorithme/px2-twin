"""GUIDE-HOLD: u of every part at the 9-in-10 and the worst load, from loads.json, plate_fe.json and fit.json. -> verdict.json

    python -m docs.dryfire.guide_hold.verdict

Screw M2 x 6, plain steel 45H: core 1.51 mm; half a pair's load each; as a pin across the 0.1 mm gap, held in the thread on one side and in the guide on the
other (arm 0.5 + 0.1 + 0.5 = 1.1 mm, a quarter of 2 mm on each side). Yield 1100 MPa assumed (450 HV class).
Guide at a screw hole: FE stress per 100 N of a pair, plus the run's highest bending wherever it is (they rarely meet). Hand numbers unless said."""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
AL6, AL7, STEEL = 276.0, 460.0, 1100.0
CORE, ARM = 1.51, 1.1  # mm


def main() -> None:
    L = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))["summary"]
    F = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]
    fit = json.loads((HERE / "fit.json").read_text(encoding="utf-8"))["fe_over_beam"]
    slot = max(v["slot's rear end"] for v in fit.values())
    per = max(F["guide_screw_rear"]["spots"]["rear screw hole"]["MPa"], F["guide_screw_front"]["spots"]["front screw hole"]["MPa"]) / 100
    out = {}
    A, W = math.pi * CORE**2 / 4, math.pi * CORE**3 / 32
    for s in ("today", "held", "held_play"):
        if s not in L:
            continue
        r = L[s]
        o = {}

        def add(n, v, lim):
            o[n] = dict(MPa=[round(q) for q in v], limit_MPa=lim, u=[round(q / lim, 2) for q in v])
        g = [max(a, b) for a, b in zip(r["guide_MPa"], r["guide_MPa_in_the_run"])]
        add("guide, bending", g, AL6)
        add("MidPlateV2 strip, slot's rear end", [q * slot for q in r["strip_MPa"]], AL7)
        add("MidPlateV2 web, on its sharp edge", r["web_MPa"], AL7)
        add("MidPlateV2 web, 0.8 mm from that edge", [q * 0.6 for q in r["web_MPa"]], AL7)
        add("OutPlateV2 strip, slot's rear end", [q * F["out_middle"]["peak_MPa"] / 409.0 for q in r["outplate_strip_MPa_in_the_run"]], AL7)
        if s != "today":
            N = [max(r[f"screws_{i}_{k}_N"][j] for i in (0, 1) for k in ("pull", "push")) for j in range(3)]
            add("guide at a screw hole, with its bending", [q * per + b for q, b in zip(N, g)], AL6)
            add("screw, bending with shear", [math.hypot(q / 2 * ARM / W, 3**0.5 * q / 2 / A) for q in N], STEEL)
            o["load on one screw, N"] = [round(q / 2) for q in N]
        out[s] = o
    (HERE / "verdict.json").write_text(json.dumps(dict(label="simulated load on assumed inputs, elastic; typical, 9 in 10, worst of 30", shapes=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
