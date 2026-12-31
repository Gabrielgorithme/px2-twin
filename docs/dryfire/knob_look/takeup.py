"""KNOB-LOOK: cable take-up with posts of groove floor D16.6 to D19.0 (knob_size.py's own geometry; computed, cord radii assumed), and the cutter's room.

    python -m docs.dryfire.knob_look.takeup    -> takeup.json"""
import json
import math
from pathlib import Path

LEG = 2.957 / 2                                                  # half the served leg (docs/strings/cable_length.py LEG_KNOB)


def loop(x, r):
    """cable_length.py's `loop`, copied: that file stops on a renamed key of data/string_spec.json."""
    return 2 * math.sqrt(x * x - r * r) + r * (math.pi + 2 * math.asin(r / x))


def throat(length, r):
    lo, hi = r + 1e-6, 60.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if loop(m, r) < length else (lo, m)
    return lo


CUT = dict(head_D=6.0, corner_R=1.5, shaft_D=2.7)                # his T-cutter (lock, 12-23)
WALL = 17.84                                                     # post axis to the nearest metal at z 19.5, the cutter's lower face (section of the twin's Tensioner#1, 12-30)
FIRST = 16.6


def rows(first, closed):
    eye = loop(closed, first / 2 + LEG)
    out = []
    for f in [round(first + 0.4 * i, 1) for i in range(7)]:
        t = throat(eye, f / 2 + LEG)
        rim = f / 2 + 1.5
        axis = f / 2 + CUT["head_D"] / 2
        out.append(dict(floor_D=f, rim_D=f + 3, takes_up_mm=round(closed - t, 2), throat_mm=round(t, 1), leg_share=round(1 / (2 * math.cos(math.asin((f / 2 + LEG) / t))), 3), slack_over_rim_mm=round(eye - 2 * math.pi * (rim + LEG), 1),
                        shaft_to_rim_mm=round(axis - CUT["shaft_D"] / 2 - rim, 2), cutter_to_wall_mm=round(WALL - f / 2 - CUT["head_D"], 2)))
    return out


out = dict(label="computed, cord radii assumed", served_cord_radius_mm=LEG, today=rows(15.0, 22.0), posts={f"eye closed at {t}": rows(FIRST, t) for t in (23.5, 24.0)},
           cable_longer_than_today_mm_on_D15_pin=round(22.0 - throat(loop(22.0, 7.5 + LEG), FIRST / 2 + LEG), 2), thread_layer_halo17=dict(adds_to_D_mm=0.86, takes_up_mm=round(23.5 - throat(loop(23.5, 8.3 + LEG), 8.73 + LEG), 2), label="0.43 mm thread, one layer, assumed; not tried"))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=0).replace(",\n", ", "))
