"""position and slope of the two skins across the seam, read from the STEP solids: joint.py NAME -> joint_NAME.json   (PYTHONPATH=scratch/ocp). simulated, geometry"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import build123d as b
import numpy as np
from shapes import GAP, STEP, Shape, part

name = sys.argv[1]
sh = Shape("flow" if name == "now" else name)
get = (lambda n: part(n)) if name == "now" else (lambda n: b.import_step(f"scratch/rear/{name}/{n}.step"))
UP = [q for n in ("HandleLeft", "HandleCheekLeft") for q in get(n).faces()]
LOW = [q for n in ("HandleBoneLeft", "HandleWoodLeft") + (("HandleSealLeft",) if name in ("flow", "hybrid") else ()) for q in get(n).faces()]


def hit(fs, x, z):
    """outermost skin point at (x, z), and its outward normal"""
    best = None
    for f in fs:
        q = f.bounding_box()
        if not (q.min.X - .01 <= x <= q.max.X + .01 and q.min.Z - .01 <= z <= q.max.Z + .01 and q.max.Y > 9):
            continue
        for p, n in f.find_intersection_points(b.Axis((x, 60, z), (0, -1, 0))):
            if best is None or p.Y > best[0]:
                best = (p.Y, np.array([*n]) * (1 if n.Y > 0 else -1))
    return best


def ang(a, c):
    return float(np.degrees(np.arccos(np.clip(a @ c, -1, 1))))


if __name__ == "__main__":
    rows = []
    for x in [-270.0, -276.0, -282.0, -286.0, -289.0, -292.0, -295.0, -298.0, -301.0, -304.0, -307.0, -310.0, -311.5]:
        S = -3.0 if name == "now" else sh.S(x)
        u, u2, l, l2 = hit(UP, x, S + .15), hit(UP, x, S + .55), hit(LOW, x, S - GAP - .15), hit(LOW, x, S - GAP - .95)
        if None in (u, u2, l, l2):
            rows.append([x, "one side missing"]); continue
        m = -(u[1][2] / u[1][1] + l[1][2] / l[1][1]) / 2 if min(u[1][1], l[1][1]) > .05 else np.nan      # dy/dz of the skins
        step = u[0] - l[0] - m * (GAP + .3)
        rows.append([x, round(u[0], 2), round(l[0], 2), round(float(step), 2), round(ang(u[1], l[1]), 1), round(ang(u[1], l2[1]), 1)])
    for r in rows:
        print(r)
    json.dump({"label": "simulated, geometry from the STEP solids, left side", "columns": ["x", "half-width 0.15 above the seam", "0.15 below it", "step between the skins mm", "angle deg", "angle to the skin 0.95 below it deg"], "rows": rows},
              open(f"docs/handles/rear/joint_{name}.json", "w", encoding="utf-8", newline="\n"), indent=1)
    if "line" in sys.argv:
        for x in (-289.0, -289.8, -290.2, -291.0, -293.0, -296.0, -300.0, -304.0, -308.0):
            print(x, [(h, round(a[0], 2), np.round(a[1], 2).tolist()) for h in (1, 4, 6.5, 7.3, 8, 9, 10, 11.5) for a in [hit(UP, x, sh.S(x) + h)] if a])
