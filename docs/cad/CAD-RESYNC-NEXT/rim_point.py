"""CAD-RESYNC-NEXT: does the release block come near the roller-rim point at +12.86 deg (test_cad_contact's failing vertex)?

For each sear opening from the CAD latched pose, the trigger stands at the smallest angle that clears the roller (roll floor,
overtravel.py) and the contact point's place on the roller rim is found, in the roller's own (sear-fixed) angle, the
frame in which the vertex is at +12.86 deg. Section cuts within the roller's width.

    python docs/cad/CAD-RESYNC-NEXT/rim_point.py   -> rim_point.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import nearest_points, unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import overtravel as O  # noqa: E402

sc = O.CC._scene("px2_2026-12-22")
curve = {float(k): v for k, v in json.loads((HERE / "overtravel.json").read_text(encoding="utf-8"))["sets"][1]["curve"].items()}
rol = O.CC._mesh(sc, "SearRoller#1")
c0 = 0.5 * (rol.bounds[0] + rol.bounds[1])[[0, 2]]
group = {n: O.CC._mesh(sc, n) for n in O.CC.TRIGGER_NODES}
print({n: np.round(m.bounds[:, 1], 3).tolist() for n, m in group.items()})
ys = (-2.9, -1.5, 0.0, 1.5, 2.9)
secs = [unary_union([k for m in group.values() if m.bounds[0][1] < y < m.bounds[1][1] and (k := O.M.cut(m, y)) is not None]) for y in ys]
V = Point(c0[0] + 3.5 * math.cos(math.radians(12.86)), c0[1] + 3.5 * math.sin(math.radians(12.86)))
rows = []
for op, t in curve.items():
    t = 0.0 if t is None else t
    c = affinity.rotate(Point(c0), op, origin=O.S)
    v = affinity.rotate(V, op, origin=O.S)
    best = None
    for y, g in zip(ys, secs):
        h = O.M.turn(g, t)
        q = nearest_points(c, h)[1]
        a = (math.degrees(math.atan2(q.y - c.y, q.x - c.x)) - op + 180) % 360 - 180
        r = (c.distance(h) - 3.5, y, a, h.distance(v))
        best = r if best is None or r[0] < best[0] else best
        gap = r[3] if y == ys[0] else min(gap, r[3])
    rows.append(dict(sear_open_deg=op, trigger_deg=round(t, 3), gap_mm=round(best[0], 4), contact_rim_deg=round(best[2], 2), point_to_block_mm=round(gap, 3)))
# every state the parts can reach near the latch, not only the release path: roller clear of the block (0.03 mm facet allowance)
free = []
for op in np.arange(-2.5, 8.01, 0.5):
    c, v = affinity.rotate(Point(c0), op, origin=O.S), affinity.rotate(V, op, origin=O.S)
    for t in np.arange(0.0, 21.61, 0.5):
        hs = [O.M.turn(g, t) for g in secs]
        if min(h.distance(c) for h in hs) - 3.5 > -0.03:
            free.append((round(min(h.distance(v) for h in hs), 3), round(float(op), 2), round(float(t), 2)))
least = min(free)
print("reachable states:", len(free), "least distance (mm, sear open deg, trigger deg):", least)
(HERE / "rim_point.json").write_text(json.dumps(dict(label="simulated (rigid), geometry of px2_2026-12-22", point_rim_deg=12.86, reachable_least_mm_sear_trigger=least, rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
for r in rows[::3]:
    print(r)
print("least distance point to trigger group:", min((r["point_to_block_mm"], r["sear_open_deg"]) for r in rows))
