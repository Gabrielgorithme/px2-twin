"""GUIDE-HOLD: u of every part at the 9-in-10 and the worst load, from loads.json, plate_fe.json and fit.json. -> verdict.json

    python -m docs.dryfire.guide_hold.verdict

Screw M2 x 6, plain steel 45H: core 1.51 mm; half a pair's load each; as a pin across the 0.1 mm gap, held in the thread on one side and in the guide on the
other (arm 0.5 + 0.1 + 0.5 = 1.1 mm, a quarter of 2 mm on each side). Yield 1100 MPa assumed (450 HV class).
Guide at a screw hole: bending there, times what the holes add, plus FE's local stress per N, moment by moment (hold.py).
Guide leaves: the metal under a hole as a strip 2.0 mm wide, held at both ends, 2.1 mm long, pressed in its middle, yielded through at three places (8 Mp / L);
no credit for hardening. Hand numbers unless said."""
from __future__ import annotations

import json
import math
from pathlib import Path

from docs.dryfire.guide_hold import shapes as S

HERE = Path(__file__).resolve().parent
AL6, AL7, STEEL = 276.0, 460.0, 1100.0
CORE, ARM = 1.51, 1.1  # mm


def main() -> None:
    L = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))["summary"]
    F = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]
    fit = json.loads((HERE / "fit.json").read_text(encoding="utf-8"))["fe_over_beam"]
    slot = max(v["slot's rear end"] for v in fit.values())
    out = {}
    A, W = math.pi * CORE**2 / 4, math.pi * CORE**3 / 32
    for s in ("today", "held", "held_play", "held_play_1", "held_play_2", "held_play_first"):
        if s not in L:
            continue
        r = L[s]
        o = {}

        def add(n, v, lim):
            o[n] = dict(MPa=[round(q) for q in v], limit_MPa=lim, u=[round(q / lim, 2) for q in v])
        g = [max(a, b) for a, b in zip(r["guide_MPa"], r["guide_MPa_in_the_run"])]
        add("guide, bending", g, AL6)
        add("MidPlateV2 strip, slot's rear end", [q * slot for q in r["strip_MPa"]], AL7)
        add("MidPlateV2 strip, front lug pocket, 0.2 mm corner", r["strip_front_pocket_MPa"], AL7)
        add("MidPlateV2 strip, rear lug pocket, 0.2 mm corner", r["strip_rear_pocket_MPa"], AL7)
        add("MidPlateV2 web, on its sharp edge", r["web_MPa"], AL7)
        add("MidPlateV2 web, 0.8 mm from that edge", [q * 0.6 for q in r["web_MPa"]], AL7)
        add("OutPlateV2 strip, slot's rear end", [q * F["out_middle"]["peak_MPa"] / 409.0 for q in r["outplate_strip_MPa_in_the_run"]], AL7)
        if s != "today":
            add("MidPlateV2 strip, at its screw holes", [max(q) for q in zip(r["strip_at_screws_0_MPa"], r["strip_at_screws_1_MPa"])], AL7)
            N = [max(r[f"screws_{i}_{k}_N"][j] for i in (0, 1) for k in ("pull", "push")) for j in range(3)]
            for i, e in enumerate(("rear", "front")):
                add(f"guide at the {e} screw holes, with its bending", r[f"guide_at_screws_{i}_MPa"], AL6)
            add("screw, bending with shear", [math.hypot(q / 2 * ARM / W, 3**0.5 * q / 2 / A) for q in N], STEEL)
            o["load on one screw, N"] = [round(q / 2) for q in N]
            for i, (e, z) in enumerate(zip(("rear", "front"), S.SCREW.values())):
                t = z - S.D_HOLE / 2 - S.UNDER
                gives = 8 * (2.0 * t**2 / 4 * AL6) / S.D_HOLE
                o[f"guide leaves at the {e} screws: up pull on one hole, N, over what the metal under it holds"] = dict(N=[round(q / 2) for q in r[f"screws_{i}_pull_N"]], holds_N=round(gives), u=[round(q / 2 / gives, 2) for q in r[f"screws_{i}_pull_N"]])
        out[s] = o
    (HERE / "verdict.json").write_text(json.dumps(dict(label="simulated load on assumed inputs, elastic; typical, 9 in 10, worst (30 runs today, 60 held, 30 in each set alone)", shapes=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
