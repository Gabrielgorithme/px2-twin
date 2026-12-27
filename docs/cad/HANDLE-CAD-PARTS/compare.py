"""HANDLE-CAD-PARTS: each new CAD part against its solved solid, both ways. Runs outside SolidWorks: python compare.py [part ...]
CAD side: fine STL written by common.stl (scratch/cad), part frame. Solved side: scratch/ref/*.stl = the final meshes of HANDLE-GRIP (wt2/w5/scratch/handle_grip/final) and
the lever of hinge_up/1/result_thumb, real place (frame B). -> table and compare.json. Distances in mm; a point is a spot sampled on one surface, its distance the nearest spot of the other."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAD, REF = ROOT / "scratch/cad", ROOT / "scratch/ref"
LIFT = 21.0
A0, B0, A, B = (np.array([x, 0, z + LIFT]) for x, z in ((-334.2, -14.3), (-346.2, -6.5), (-344.8, -31.5), (-328.4, -33.7)))


def frame(origin, x, y=(0, 1, 0)):
    """4x4 from the part to frame B: part origin, direction of the part's x; part y is frame B's y (or its opposite), z completes it"""
    x, y = np.array(x, float) / np.linalg.norm(x), np.array(y, float)
    T = np.eye(4)
    T[:3, :3] = np.array([x, y, np.cross(x, y)]).T
    T[:3, 3] = origin
    return T


K = np.radians(-12.0)
KEY = np.array([math.cos(K), 0, math.sin(K)])
ZK = np.array([-KEY[2], 0, KEY[0]])
PV = B + 47.0 * KEY + 7.9 * ZK                                       # the lever's pin
PAD = np.array([math.cos(np.radians(-14)), 0, math.sin(np.radians(-14))])
FN, FS = np.array([-0.92051531, 0, 0.3907065]), np.array([0.3907065, 0, 0.92051531])      # out of the bow's rear face, up along it (docs/handles/fold/mechanisms.py)
M6 = np.array([-306.83900054, 0, LIFT]) - 5.790235 * FS               # on the bow's rear face, at the row of the three M6
Y = lambda v: np.array([0, v, 0.0])
# part: (cad stl, solved stl, place)
PARTS = {
    "HandleLinkShort": ("HandleLinkShort", "short link", frame(A0, A - A0)),
    "HandleLinkLong left": ("HandleLinkLong_Left", "long link left", frame(B + Y(11.9), KEY)),
    "HandleLinkLong right": ("HandleLinkLong_Right", "long link right", frame(B - Y(11.9), KEY)),
    "HandleKey": ("HandleKey", "key", frame(B, KEY)),
    "HandleLever": ("HandleLever", "lever_sharp", frame(PV + Y(9.5), PAD)),
    "HandleBowPiece": ("HandleBowPiece", "bow piece", frame(M6, FN, (0, -1, 0))),
}


def sample(m, n=60000):
    p, f = trimesh.sample.sample_surface_even(m, n, seed=1)
    return np.vstack([p, m.vertices]), None


def compare(name, show=9):
    c, r, T = PARTS[name]
    c, r = (trimesh.load(p) for p in (CAD / f"{c}.stl", REF / f"{r}.stl"))
    c.merge_vertices(), r.merge_vertices()
    c.apply_transform(T)
    out = {"volume_cad_mm3": round(c.volume, 1), "volume_solved_mm3": round(r.volume, 1)}
    Ti = np.linalg.inv(T)
    for tag, a, b in (("cad_to_solved", c, r), ("solved_to_cad", r, c)):
        p, _ = sample(a)
        _, d, _ = trimesh.proximity.closest_point(b, p)
        out[tag] = {"max": round(float(d.max()), 3), "p99": round(float(np.percentile(d, 99)), 3), "over_0.05_percent": round(100 * float((d > 0.05).mean()), 2)}
        far = np.argsort(-d)
        seen = []
        for i in far:                                             # the worst places, 3 mm apart, in the part's frame
            if d[i] < 0.05 or len(seen) >= show:
                break
            q = (Ti @ [*p[i], 1])[:3]
            if all(np.linalg.norm(q - s[0]) > 3 for s in seen):
                seen.append((q, d[i]))
        out[tag]["worst"] = [[*np.round(q, 1).tolist(), round(float(v), 3)] for q, v in seen]
    return out


if __name__ == "__main__":
    f = HERE / "compare.json"
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for n in sys.argv[1:] or PARTS:
        res[n] = compare(n)
        print(n, json.dumps(res[n], indent=None))
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
