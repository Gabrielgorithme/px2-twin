"""today's two curves, from today's meshes -> outline.json: the underside over the gap at y 8.4 (middle plate), and the handle side's outline just in front of the bow's face (bow piece's axes: sideways, up the face). simulated, geometry"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
from sheet import scene_of
from shapes import C0, N, U, Y0

o = scene_of("now")


def sec(m, n, at, e1, e2):
    s = m.slice(normal=n, origin=at)
    L = s.lines.reshape(-1, 3)[:, 1:]
    P = np.round(np.c_[(s.points - at) @ e1, (s.points - at) @ e2], 4)
    return unary_union(list(polygonize(unary_union([LineString(P[k]) for k in L if (P[k[0]] != P[k[1]]).any()]))))


g = sec(o["SliderBody_MidPlate2#1"], (0, 1, 0), np.array([0, 8.4, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]))
und = []
for x in np.arange(-315.5, -285.9, .5):
    c = g.intersection(LineString([(x, -12), (x, 12)]))
    if not c.is_empty:
        und.append([float(x), round(c.bounds[1], 3)])
n3, u3 = np.array([N[0], 0, N[1]]), np.array([U[0], 0, U[1]])
out = {"label": "simulated, geometry: mesh set of today's CAD", "under": und}
for d in (.3, 1.0, 2.0, 4.0):
    at = np.array([C0[0], Y0, C0[1]]) - n3 * d
    q = unary_union([sec(o[k], n3, at, np.array([0, 1.0, 0]), u3).buffer(.06) for k in ("HandleLeft#1", "HandleCheekLeft#1", "SliderBody_MidPlate2#1")]).buffer(-.06)
    r = []
    for y in np.arange(7.6, 23.6, .4):
        c = q.intersection(LineString([(y, -25), (y, 5)]))
        if not c.is_empty:
            r.append([round(float(y), 2), round(c.bounds[1], 3)])
    w = [[round(float(z), 1), round(q.intersection(LineString([(5, z), (40, z)])).bounds[2], 3)] for z in np.arange(-14, 12, 1.0) if not q.intersection(LineString([(5, z), (40, z)])).is_empty]
    out[f"outline {d} in front of the face"] = {"low edge y z": r, "half-width z y": w}
b = sec(o["HandleBowPiece#1"], n3, np.array([C0[0], Y0, C0[1]]) + n3 * 3, np.array([0, 1.0, 0]), u3)
out["today's bow piece, 3 off the face"] = {"bounds": [round(v, 2) for v in b.bounds], "outline": [[round(v, 2) for v in p] for p in b.simplify(.03).exterior.coords if p[0] > 8]}
json.dump(out, open("docs/handles/rear/outline.json", "w", encoding="utf-8", newline="\n"), indent=0)
for k, v in out.items():
    print(k, json.dumps(v).replace(" ", "")[:1500])
