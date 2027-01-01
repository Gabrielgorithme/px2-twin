"""what stands behind the bow piece's face (what it can press on): section of every other part 0.1 in front of the face, in the face's axes -> behind.json. simulated, geometry"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
from sheet import scene_of

A = np.radians(23.227)
N, U, C = np.array([-np.cos(A), 0, np.sin(A)]), np.array([np.sin(A), 0, np.cos(A)]), np.array([-309.0411, -.05, 15.6463])
o = scene_of("now")


def sec(m, d):
    s = m.slice(normal=N, origin=C + N * d)
    if not s.n_points:
        return None
    L = s.lines.reshape(-1, 3)[:, 1:]
    P = np.round(np.c_[s.points[:, 1] - C[1], (s.points - C) @ U], 4)
    g = unary_union(list(polygonize(unary_union([LineString(P[k]) for k in L if (P[k[0]] != P[k[1]]).any()]))))
    return None if g.is_empty else g


b = {n: sec(scene_of(n)["HandleBowPiece#1"], .1) for n in ("now", "keep")}
out, back = {"label": "simulated, geometry; sideways and up the face from the middle screw, mm"}, []
for k, m in o.items():
    if k.startswith(("HandleBow", "HandleBone", "HandleWoodL", "HandleWoodR", "HandleWoodM", "HandleLink", "HandleKey", "HandlePin", "HandleLever", "M6", "HandleSpring")):
        continue
    g = sec(m, -.1)
    if g is None or not g.intersects(b["now"]):
        continue
    g = g.intersection(b["now"].union(b["keep"]).buffer(.5))
    if g.area > .5:
        out[k] = {"bounds y0 up0 y1 up1": [round(v, 2) for v in g.bounds], "mm2": round(g.area, 1)}
        back.append(g)
back = unary_union(back)
for n, g in b.items():
    q = g.intersection(back)
    out[f"{n}: face mm2 / backed mm2 / backed below -11.6, |y| under 9.2 / beyond 9.2"] = [round(v, 1) for v in (g.area, q.area, q.intersection(LineString([(-9.2, -14.15), (9.2, -14.15)]).buffer(2.55, cap_style=2)).area,
                                                                                                                   sum(q.intersection(LineString([(s * 9.2, -14.15), (s * 24, -14.15)]).buffer(2.55, cap_style=2)).area for s in (1, -1)))]
    out[f"{n}: lowest backed point"] = {f"y {y}": [round(c.bounds[1], 2) for c in [q.intersection(LineString([(y, -30), (y, 0)]))] if not c.is_empty] for y in (0, 3, 5, 7, 8.5, 9.1, 10, 12, 16, 19, 22)}
json.dump(out, open("docs/handles/rear/behind.json", "w", encoding="utf-8", newline="\n"), indent=1)
print(json.dumps(out, indent=0))
