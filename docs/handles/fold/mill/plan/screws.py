"""HANDLE-MILL-PLAN: do stock set screws reach the notch in each hinge pin, at worst tolerance? -> screws.json. simulated (geometry only), lengths in mm.
Link outlines are HANDLE-MILL-REST's (rest/access.py, from the CAD); hole directions: long links 36 degrees, short link 150 (30 off the line). Thread right down to the bore in every hole.
Screws, all flat ends, DIN 913 / ISO 4026 (stock; the whole thread goes into the notch, edge broken 45 degrees over 0.5): long links M2.5x3 and M2.5x5, short link M3x3 and M3x4. Length tolerance js15. Notch depth 0.5 +- 0.1 (garage work).
Dog points were dropped: at these lengths they are only 0.75 to 1.0 long (M3), and the thread has to run to the bore anyway.
Long pins: 8 x 30 (ISO 8735, length +- 0.5, so the end 0.25 nearer), end chamfer 1.6 long at 15 degrees (assumed, HANDLE-MILL-REST: measure the bought pin). The notch's outer wall is what stops a long link walking off.
Hold: the push along the pin is what friction can carry, 0.12 greased (option6/hand.py), of the link's largest pull 1950 / 3670 N in the knock; the screw's edge bears on the wall, as wide as the flat end, at 1000 MPa: black 45H steel (at least 450 HV, about 1450 MPa tensile; 1000 assumed), NOT stainless (about 450). Glue and the pin's tight hole come on top and are not counted.
Run: python screws.py"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "rest")]
import access as X  # noqa: E402
from links import A0, B0, A, B  # noqa: E402

R, NOTCH, TOL = 4.0, 0.5, 0.1
SPOT = {"long links, bow end": 6.8}                               # the thread ends here, from the pin's axis: the 3.2 wide start spot
JS15 = {3: 0.20, 4: 0.24, 5: 0.24}                                  # ISO 4759-1, set screws' length
HOLES = {                                                           # outline, pin, direction, screw at the pin (length, thread), lock screw on top, notch along the pin
    "long links, bow end": (X.long_, B0, X.tl + 36, (3, 2.5), 0, 3.1),
    "long links, handle end": (X.long_, B, X.tl + 36, (5, 2.5), 3, 3.1),
    "short link, bow end": (X.short, A0, X.ts + 150, (4, 3), 3, 3.6),
    "short link, handle end": (X.short, A, X.ts + 150, (3, 3), 0, 3.6),
}


def mouth(link, c, a, off):
    """distance from the pin's axis to the link's outside, along the hole, off beside its axis"""
    d, n = X.d2(a), X.d2(a + 90)
    o = np.asarray(c, float) + n * off
    s = LineString([o + d * 4.05, o + d * 60]).intersection(link)
    s = min(getattr(s, "geoms", [s]), key=lambda g: g.distance(LineString([o, o + d * 4.1])))
    return max((np.asarray(p) - o) @ d for p in s.coords)


def wall(y):
    """least height of a notch wall at y from the pin's middle: shallowest notch, shortest pin, 0.1 off sideways"""
    return round(NOTCH - TOL - max(0.0, y + 0.1 - (15.0 - 0.25 - 1.6)) * np.tan(np.radians(15)), 2)


out = {}
for name, (link, c, a, (length, size), top, wide) in HOLES.items():
    m = [mouth(link, c, a, off) for off in (-1.5, 0.0, 1.5)]
    floor = [R - NOTCH - s * TOL for s in (-1, 1)]                  # from the pin's axis: shallow, deep notch
    in_notch = [round(R - f, 2) for f in floor]                      # the notch is 0.6 longer than the thread, so the screw goes to its floor
    assert wide >= size + 0.6 - 1e-9 and np.sqrt(R ** 2 - floor[0] ** 2) > size / 2      # and the flat is wide enough across the pin
    long = name.startswith("long")
    high = wall(11.9 + wide / 2) if long else round(NOTCH - TOL, 2)
    tip = 1.25 if size == 2.5 else 1.75                              # the flat end, least
    push = round(0.12 * (1950 if long else 3670))
    t = JS15[length]
    stand = [round(floor[k] + length + s * t + (top and top + s * JS15[3]) - m[1], 2) for k, s in ((1, -1), (0, 1))]
    first = R
    last = min(floor[1] + length - t, min(m), SPOT.get(name, 99))      # shortest screw, deepest notch
    out[name] = {"hole_from_bore_axis_mm": round(m[1] - R, 2), "hole_from_bore_shortest_side_mm": round(min(m) - R, 2), "plain_length_mm": 0.0,
                 "screw": f"M{size}x{length} flat DIN 913", "flat_end_across_mm": [tip, tip + 0.25], "on_top": f"M{size}x{top} flat" if top else None,
                 "notch_mm": f"{wide} long, 0.5 +- 0.1 deep", "in_the_notch_min_max_mm": in_notch, "stands_out_on_the_axis_min_max_mm": stand,
                 "metal_beside_the_thread_at_the_bore_mm": round((2.5 if long else 4.0) - size / 2 - 0.02, 2), "notch_wall_min_mm": high,
                 "push_in_the_knock_greased_N": push, "holds_at_least_N": round(high * tip * 1000), "u_hold": round(push / (high * tip * 1000), 2), "full_thread_min_mm": round(last - first, 1)}
    print(name, json.dumps(out[name]))
(HERE / "screws.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
