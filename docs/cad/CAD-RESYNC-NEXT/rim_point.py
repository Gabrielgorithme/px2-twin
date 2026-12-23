"""CAD-RESYNC-NEXT: what touches near the roller-rim point at +12.86 deg (test_cad_contact's failing vertex)?

1. the Sear's section by y near that point: at which y does the arm stand proud of the roller's rim there;
2. every state the parts can reach (sear -2.5..45 deg open, trigger 0..21.6 deg, roller not inside the block): least distance, layer
   by layer in y, from the block (and the trigger halves) to (a) that rim point within the roller's width, (b) the part of the
   arm that hides it in side view; and where on the rim the roller is touched, along pull, release and reset.
Rim angles are in the sear's own frame (0 = +x B at the CAD latched pose). Trigger pull + turns the block down and away.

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

cut, turn = O.M.cut, O.M.turn
sc = O.CC._scene("px2_2026-12-22")
rol, arm = O.CC._mesh(sc, "SearRoller#1"), O.CC._mesh(sc, "Sear#1")
c0 = 0.5 * (rol.bounds[0] + rol.bounds[1])[[0, 2]]
ROLL = Point(c0).buffer(3.5, 256)
V = Point(c0[0] + 3.5 * math.cos(math.radians(12.86)), c0[1] + 3.5 * math.sin(math.radians(12.86)))
ZONE = V.buffer(1.5)
out = {"label": "measured on px2_2026-12-22; states simulated (rigid)", "body_y_mm": {n: np.round(O.CC._mesh(sc, n).bounds[:, 1], 3).tolist()
       for n in ("SearRoller#1", "Sear#1", *O.CC.TRIGGER_NODES)}}
print(out["body_y_mm"])
rows = []
for y in np.round(np.arange(2.5, 5.45, 0.1), 2):
    g = [cut(arm, s * y + 1e-4) for s in (1, -1)]
    rows.append([float(y)] + [round(x.distance(V), 3) if not x.contains(V) else -round(x.exterior.distance(V) if hasattr(x, "exterior") else x.boundary.distance(V), 3) for x in g])
out["arm_to_point_by_y_mm (negative: point inside the arm)"] = rows
print(rows)
block = O.CC._mesh(sc, O.CC.BLOCK_NODE)
halves = [O.CC._mesh(sc, n) for n in ("TriggerLeft#1", "TriggerRight#1")]
ys = (-5.0, -4.2, -3.45, -3.2, -2.9, -1.5, 0.001, 1.5, 2.9, 3.2, 3.45, 4.2, 5.0)
B = {y: cut(block, y) for y in ys if abs(y) < 3.5}
H = {y: unary_union([k for m in halves if m.bounds[0][1] < y < m.bounds[1][1] and (k := cut(m, y)) is not None]) for y in ys}
A = {y: cut(arm, y).intersection(ZONE).difference(ROLL.buffer(0.005)) for y in ys}  # the arm near the point, outside the roller
in_roller = [y for y in ys if abs(y) < 3.0]
free, rim = [], []
for op in np.concatenate([np.arange(-2.5, 8.0, 0.5), np.arange(8.0, 45.1, 1.0)]):
    r, v, c = (affinity.rotate(g, op, origin=O.S) for g in (ROLL, V, Point(c0)))
    arms = {y: affinity.rotate(a, op, origin=O.S) for y, a in A.items() if not a.is_empty}
    for t in np.arange(0.0, 21.61, 0.5):
        bs, hs = {y: turn(g, t) for y, g in B.items()}, {y: turn(g, t) for y, g in H.items()}
        gap, k = min((unary_union([bs[y], hs[y]]).distance(c) - 3.5, y) for y in in_roller)
        if gap < -0.03:                                             # not reachable (0.03: the facets)
            continue
        pb = min(bs[y].distance(v) for y in in_roller)
        ph = min((hs[y].distance(v) for y in in_roller if not hs[y].is_empty), default=99)
        ab = min((bs[y].distance(a) for y, a in arms.items() if y in bs), default=99)
        ah = min((hs[y].distance(a) for y, a in arms.items() if not hs[y].is_empty), default=99)
        free.append((float(op), float(t), pb, ph, ab, ah))
        if gap < 0.15:
            q = nearest_points(c, unary_union([bs[k], hs[k]]))[1]
            rim.append((float(op), float(t), round((math.degrees(math.atan2(q.y - c.y, q.x - c.x)) - op + 180) % 360 - 180, 1)))
F = np.array(free)
out["reachable_states"] = len(F)
for j, n in enumerate(("rim point to block", "rim point to trigger halves", "arm beside it to block", "arm beside it to trigger halves"), 2):
    i = int(F[:, j].argmin())
    out[f"least {n} (mm, sear open deg, trigger deg)"] = [round(float(F[i, j]), 3), float(F[i, 0]), float(F[i, 1])]
    print(n, out[f"least {n} (mm, sear open deg, trigger deg)"])
out["touched_rim_deg_range"] = [min(x[2] for x in rim if abs(x[2]) < 140), max(x[2] for x in rim if abs(x[2]) < 140)]
out["touched_rim (sear, trigger, rim deg)"] = rim
print("rim touched, range:", out["touched_rim_deg_range"], [x for x in rim if x[0] in (0.0, 0.5, 1.0, 2.0, 5.0)])
(HERE / "rim_point.json").write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")
