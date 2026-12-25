"""MOUNT-TAKEUP, proposal: a plain hole and a knob sized to the cable. Which groove floor suits which cable, and what a wrong size costs.

The eye's cord length does not change when it goes on a larger knob, so its throat comes nearer to the knob's axis: that is the take-up.
The way from the knob's axis to the cam is the same for every knob, so cam timing and limb strain only see the misfit left by the size's step.
    python -m docs.strings.knob_size       -> docs/strings/knob_size.json"""
import json
import math
from pathlib import Path

from docs.strings import cable_length as C

PIN = 178.61                                                     # his CAD's path on the Ø15 floor and a Ø12 cam pin (cable_length.json)
STRAIN_PER_MM, NUT_N_PER_MM, J_PER_MM = 0.023, 16.0, 1.0          # %, N, J per mm of both cables (BUILD_STRINGS sections 4 and 6)
ROWS = [15.0, 15.4, 15.8, 16.2, 16.6, 17.0, 17.4]
THROAT = 22.0                                                    # on the smallest knob; cable_length.py uses the same


def take_up(floor, leg=C.LEG_KNOB, throat=THROAT):
    return throat - C.throat(C.loop(throat, 7.5 + leg), floor / 2 + leg)


def leg_share(floor, throat=THROAT, first=7.5):
    """Pull in each leg of the eye between knob and throat, as a share of the cable's pull (0.5 = legs side by side)."""
    r = floor / 2 + C.LEG_KNOB
    return 1 / (2 * math.cos(math.asin(r / C.throat(C.loop(throat, first + C.LEG_KNOB), r))))


def main():
    out = {"label": "computed, cord radii assumed (STR-SIZE); costs simulated", "sizes": []}
    for f in ROWS:
        t = take_up(f)
        out["sizes"].append(dict(groove_floor_D=f, outside_D=f + 3, foot_D=f + 1, takes_up_mm=round(t, 2), throat_mm=round(THROAT - t, 1), leg_share=round(leg_share(f), 3), bend_floor_over_served_leg=round(f / (2 * C.LEG_KNOB), 2),
                                 slack_to_slip_over_the_rim_mm=round(C.loop(THROAT, 7.5 + C.LEG_KNOB) - 2 * math.pi * (f / 2 + 1.5 + C.LEG_KNOB), 1), cable_on_D15_pin=round(PIN + t, 2),
                                 range_if_leg_10pct_off=[round(take_up(f, C.LEG_KNOB * k), 2) for k in (0.9, 1.1)], range_if_throat_1_off=[round(take_up(f, throat=x), 2) for x in (21.0, 23.0)]))
    out["leg share before"] = {"D12 floor, throat 14 (what the 4777 N was made for)": round(leg_share(12.0, 14.0, 6.0), 3), "D17.4 floor, throat left at 17": round(leg_share(17.4, 17.0), 3)}
    out["per 0.1 mm of diameter, mm of cable"] = [round(take_up(d + 0.1) - take_up(d), 3) for d in (15.0, 16.0, 17.3)]
    for step in (0.5, 1.0):
        out[f"cable up to {step} long"] = dict(nut_N=-NUT_N_PER_MM * step, energy_J=-J_PER_MM * step, strain_pct=-round(STRAIN_PER_MM * step, 3))
    out["cable 0.1 short"] = dict(strain_pct=round(0.1 * STRAIN_PER_MM, 4))
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
