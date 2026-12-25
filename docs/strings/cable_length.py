"""MOUNT-TAKEUP: the cable's length on the pins, from his CAD's cam and knob places (docs/cad/MOUNT-TAKEUP/cad_places.json, read in PX2) with
CAD-A3's string_paths.py (sized cords), and what the Tensioner's slot can take up. Prints the numbers BUILD_STRINGS.md sections 1, 2, 4 and 6 use.

    python -m docs.strings.cable_length       -> docs/strings/cable_length.json"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "docs/cad/CAD-A3"))
import string_paths as SP  # noqa: E402

LEG_KNOB, LEG_CAM = 2.957 / 2, 2.363 / 2                         # half the served legs, STR-SIZE
R_NEW, R_OLD = 7.5 + LEG_KNOB, 6.0 + LEG_KNOB                    # the knob's groove bottom is 7.5 from its axis now, 6 before
R_CAM12 = 6.0 + LEG_CAM                                          # the cam eye on a D12 pin; on D13 it is the boss itself


def loop(x, r):
    """Length of an eye closed at x from the pin's centre, its cord's centre at r."""
    return 2 * math.sqrt(x * x - r * r) + r * (math.pi + 2 * math.asin(r / x))


def throat(length, r):
    """Where the closed end of that eye stands on another pin."""
    lo, hi = r + 1e-6, 60.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if loop(m, r) < length else (lo, m)
    return lo


def main():
    cad = json.loads((REPO / "docs/cad/MOUNT-TAKEUP/cad_places.json").read_text(encoding="utf-8"))
    out = {"label": "path measured in CAD (cam and knob places), cord radii assumed (STR-SIZE)"}
    for cfg in ("Load", "Preload"):
        for side, s in (("+y", 1), ("-y", -1)):
            c, k = cad[cfg]["cam " + side], cad[cfg]["knob " + side]
            SP.POSES[cfg] = dict(SP.POSES[cfg], axle=(c["axle"][0], s * c["axle"][1]), phi=c["phi"])
            q = SP.cable(cfg, tuple(k), side)
            out[f"{cfg} {side}"] = dict(knob_to_cam_throat=round(q["knobcentre_to_cam_throat"], 3), pull_deg=round(math.degrees(math.atan2(s * (q["tangent"][1] - k[1]), q["tangent"][0] - k[0])), 2))
    centre = sum(out["Preload " + s]["knob_to_cam_throat"] for s in ("+y", "-y")) / 2       # both cables are made alike
    cam13, cam12 = SP.THROAT_H1, throat(loop(SP.THROAT_H1, SP.R_H1), R_CAM12)
    x = 22.0                                                     # the knob eye is closed here: on the largest knob (floor D17.4) its legs then open no more than before, 14 on the old D12 knob
    eye = loop(x, R_NEW)
    x12 = throat(eye, 6.0 + LEG_KNOB)
    out["knob centre to cam eye throat, mean"] = round(centre, 2)
    out["eye loops"] = dict(cam=round(loop(12.0, SP.R_H1), 1), knob=round(eye, 1), knob_before=round(loop(14.0, R_OLD), 1), knob_throat=x)
    out["pin to pin"] = {"knob or D15 pin, D13": round(centre + cam13, 2), "knob or D15 pin, D12": round(centre + cam12, 2), "D12, D12": round(centre - x + x12 + cam12, 2)}
    # one wound turn = 2 (throat to throat + what the twist takes) + both eyes, round two D12 posts
    t2t = centre - x
    twist = (math.pi * 3 * 1.1215) ** 2 / t2t
    turn = 2 * (t2t + twist) + eye + loop(12.0, SP.R_H1)
    out["winding"] = dict(throat_to_throat=round(t2t, 2), twist_3=round(twist, 2), per_turn=round(2 * twist / 3, 2), turn=round(turn, 1), posts=round((turn - 2 * math.pi * (6 + 1.585 / 2)) / 2, 1), cord_m=round(7 * turn / 1000, 2))
    slot = cad["slot"]
    a = {c: math.radians(out[f"{c} +y"]["pull_deg"] - slot["angle_deg"]) for c in ("Load", "Preload")}
    out["take-up per mm of slot"] = {c: round(math.cos(v), 3) for c, v in a.items()}
    f = min(out["take-up per mm of slot"].values())
    out["slot"] = dict(slot, back_mm=slot["length"] - slot["knob_place"], takes_up=round(f * (slot["length"] - slot["knob_place"]), 2), gives_back=round(f * slot["knob_place"], 2))
    (Path(__file__).with_suffix(".json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
