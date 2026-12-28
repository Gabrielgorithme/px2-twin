"""HANDLE-MILL-PLAN: do stock set screws reach the notch in each hinge pin, at worst tolerance? -> screws.json. simulated (geometry only), lengths in mm.
Link outlines are HANDLE-MILL-REST's (rest/access.py, from the CAD); hole directions: long links 40 degrees, short link 150 (30 off the line). Thread right down to the bore in every hole.
Screws: DIN 915 / ISO 4028 M3x4 and M3x5, dog point 0.75 to 1.00 long, 1.75 to 2.0 across; DIN 913 / ISO 4026 M3x3, flat end, edge broken 45 degrees from 3.0 to 2.0 (0.5 long). Length tolerance js15. Notch depth 0.5 +- 0.1 (garage work).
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
HOLES = {                                                           # outline, pin, direction, screw at the pin (length, dog), lock screw on top, notch along the pin
    "long links, bow end": (X.long_, B0, X.tl + 40, (4, True), 0, 2.6),
    "long links, handle end": (X.long_, B, X.tl + 40, (5, True), 3, 2.6),
    "short link, bow end": (X.short, A0, X.ts + 150, (4, False), 3, 3.6),
    "short link, handle end": (X.short, A, X.ts + 150, (3, False), 0, 3.6),
}


def mouth(link, c, a, off):
    """distance from the pin's axis to the link's outside, along the hole, off beside its axis"""
    d, n = X.d2(a), X.d2(a + 90)
    o = np.asarray(c, float) + n * off
    s = LineString([o + d * 4.05, o + d * 60]).intersection(link)
    s = min(getattr(s, "geoms", [s]), key=lambda g: g.distance(LineString([o, o + d * 4.1])))
    return max((np.asarray(p) - o) @ d for p in s.coords)


out = {}
for name, (link, c, a, (length, dog), top, wide) in HOLES.items():
    m = [mouth(link, c, a, off) for off in (-1.5, 0.0, 1.5)]
    floor = [R - NOTCH - s * TOL for s in (-1, 1)]                  # from the pin's axis: shallow, deep notch
    point = 0.75 if dog else 0.5                                    # what may go in before the full 3.0 thread stands at the pin's round surface
    in_notch = [round(min(R - f, point), 2) if dog else round(R - f, 2) for f in floor]      # a flat end goes in with its whole thread: the notch is 3.6 long
    t = JS15[length]
    stand = [round(floor[k] + length + s * t + (top and top + s * JS15[3]) - m[1], 2) for k, s in ((1, -1), (0, 1))]
    first = R if not dog else floor[0] + 1.0                         # thread starts here (longest point)
    last = min(floor[1] + length - t, min(m), SPOT.get(name, 99))      # shortest screw, deepest notch
    out[name] = {"hole_from_bore_axis_mm": round(m[1] - R, 2), "hole_from_bore_shortest_side_mm": round(min(m) - R, 2), "plain_length_mm": 0.0,
                 "screw": f"M3x{length} " + ("dog point DIN 915" if dog else "flat DIN 913"), "point_min_max_mm": [0.75, 1.0] if dog else [0.5, 0.5], "on_top": f"M3x{top} flat" if top else None,
                 "notch_mm": f"{wide} long, 0.5 +- 0.1 deep", "in_the_notch_min_max_mm": in_notch, "stands_out_on_the_axis_min_max_mm": stand,
                 "full_thread_min_mm": round(last - first, 1)}
    print(name, json.dumps(out[name]))
(HERE / "screws.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
