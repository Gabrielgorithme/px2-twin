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
    "HandleWoodMiddle": ("HandleWoodMiddle", "core", frame(np.array([-288.5754, 0, LIFT - 30]), (0.95106, 0, -0.30902))),
    "HandleBoneRight": ("HandleBoneRight", "bone right", frame(np.array([-288.5754, 0, LIFT - 30]), (0.95106, 0, -0.30902))),
    "HandleBoneLeft": ("HandleBoneLeft", "bone left", frame(np.array([-288.5754, 0, LIFT - 30]), (0.95106, 0, -0.30902))),
    "HandleWoodLeft": ("HandleWoodLeft", "wood left", frame(np.array([-288.5754, 0, LIFT - 30]), (0.95106, 0, -0.30902))),
    "HandleWoodRight": ("HandleWoodRight", "wood right", frame(np.array([-288.5754, 0, LIFT - 30]), (0.95106, 0, -0.30902))),
    "HandleCheekLeft": ("HandleCheekLeft", "clean cheek left", frame(np.array([-300.0, 0, -3]), (1, 0, 0))),
    "HandleCheekRight": ("HandleCheekRight", "clean cheek right", frame(np.array([-300.0, 0, -3]), (1, 0, 0))),
    "HandleBowPiece": ("HandleBowPiece", "bow piece", frame(M6, FN, (0, -1, 0))),
}


on_pin = lambda q, x, z, r: np.abs(np.hypot(q[:, 0] - x, q[:, 2] - z) - r) < 0.01
_f = np.radians(15.25)
_seat = lambda q: np.abs((q[:, 0] - 19.6) * -math.cos(_f) + (q[:, 2] + 18.06) * math.sin(_f) - 6.7) < 0.01
_uv = lambda q: ((q[:, 0] + 36.73) * math.cos(math.radians(6)) + (q[:, 2] + 15.83) * math.sin(math.radians(6)), (q[:, 2] + 15.83) * math.cos(math.radians(6)) - (q[:, 0] + 36.73) * math.sin(math.radians(6)))      # along and across the key, from pin B
_in = lambda q, a, b: (q[:, 1] < -a) & (q[:, 1] > -b)
_line = lambda q, deg, off: np.abs(-q[:, 0] * math.sin(math.radians(deg)) + q[:, 2] * math.cos(math.radians(deg)) - off) < .006
_far = lambda q, a: np.hypot(q[:, 1], q[:, 0] * -math.sin(a) + q[:, 2] * math.cos(a)) > 1.7                 # off the bore of a set screw through the part's origin
_long = lambda q: (np.abs(q[:, 1]) < 1.6) & ~on_pin(q, 0, 0, 4) & ~on_pin(q, -23.06, 22.9, 4) & _far(q, math.radians(45)) & _far(q, math.radians(135.2))
# where a part touches or carries: spots of the CAD surface picked in the part's own frame
CARRY = {
    "HandleLinkShort": {"pin bores": lambda q: (on_pin(q, 0, 0, 4) | on_pin(q, 20.2, 0, 4)) & (np.abs(q[:, 1]) > 1.7), "outline": lambda q: (np.abs(q[:, 1]) < 3.9) & (np.abs(q[:, 1]) > 1.7) & ~on_pin(q, 0, 0, 4) & ~on_pin(q, 20.2, 0, 4), "sides": lambda q: np.abs(np.abs(q[:, 1]) - 4) < .005},
    "HandleKey": {"wedges": lambda q: (np.abs(q[:, 1]) > 9.45) & (q[:, 0] < 13.8), "crown": lambda q: (q[:, 2] > 13.12) & (np.abs(q[:, 1]) > 4.2) & (np.abs(q[:, 0] - 24) < 3), "rod sides": lambda q: np.abs(np.abs(q[:, 1]) - 4.05) < .005,
                  "first bar": lambda q: (np.abs(q[:, 1]) > 4.9) & (np.abs(q[:, 1]) < 9.3) & (q[:, 0] < 15.3), "crank slot": lambda q: np.abs(np.abs(q[:, 0] - 44.3) - 2.05) < .005},
    "HandleLever": {"pin bores": lambda q: on_pin(q, 0, 0, 3)},
    "HandleWoodMiddle": {"front": lambda q: (np.abs(q[:, 1]) < 4.1) & (q[:, 0] > 30) & (np.hypot(q[:, 0] - 36, q[:, 2] + 113) > 9), "back": lambda q: (np.abs(q[:, 1]) < 4.1) & (q[:, 0] < 1) & (q[:, 2] < -15), "butt": lambda q: (np.abs(q[:, 1]) < 4.1) & (np.abs(q[:, 0] * .2546 + q[:, 2] * .967 + 109.3) < .02),
                         "key room": lambda q: (np.abs(q[:, 1]) < 4.1) & (q[:, 0] < 13) & (q[:, 2] > -15.5) & (q[:, 2] < -7), "spring room": lambda q: (np.abs(q[:, 1]) < 4.1) & (q[:, 0] > 17) & (q[:, 0] < 27.5) & (q[:, 2] > -12.5) & (q[:, 2] < -5), "holes": lambda q: on_pin(q, 19, -30, 5.15) | on_pin(q, 18, -56, 5.15) | on_pin(q, 18, -90, 5.15) | on_pin(q, 9.2, -3.05, 3.2)},
    "HandleBoneRight": {"pin bores": lambda q: (on_pin(q, -53.01, -18.8, 4) | on_pin(q, -36.73, -15.83, 4)) & _in(q, 4.3, 9.1), "lever pin": lambda q: on_pin(q, 9.2, -3.05, 3) & _in(q, 4.3, 9.1),
                        "slot, folded lock": lambda q: _in(q, 4.3, 9.1) & (np.abs(np.abs(_uv(q)[1]) - 3.525) < .031) & (_uv(q)[0] > 10.8) & (_uv(q)[0] < 19.2), "slot, down lock": lambda q: _in(q, 4.3, 9.1) & ((np.abs(_uv(q)[1] - 7.575) < .031) | (np.abs(_uv(q)[1] - 13.225) < .031)) & (_uv(q)[0] > 21.1) & (_uv(q)[0] < 35),
                        "inside face": lambda q: np.abs(q[:, 1] + 4.2) < .003, "plate face": lambda q: np.abs(q[:, 1] + 9.2) < .003, "deeper fields' floor": lambda q: np.abs(q[:, 1] + 6.2) < .003, "stop under the bow body": lambda q: _in(q, 4.3, 6.9) & _line(q, 18, 9) & (q[:, 0] > -34) & (q[:, 0] < -8),
                        "side plates' edge": lambda q: _in(q, 7.8, 9.1) & _line(q, 24.8, 2.2) & (q[:, 0] > -26), "outside, toe and butt": lambda q: (q[:, 1] < -9.4) & (np.abs(q[:, 0] - 18) > 7), "front and back edge": lambda q: _in(q, 4.3, 9.1) & (q[:, 2] < -31) & ((q[:, 0] < 0) | (q[:, 0] > 33)) & (q[:, 2] > -104)},
    "HandleBowPiece": {"bow face": lambda q: np.abs(q[:, 0]) < .005, "pin bores": lambda q: on_pin(q, 19.6, -18.06, 4) | on_pin(q, 33.69, -15.57, 4), "seat": lambda q: _seat(q) & (np.abs(q[:, 1]) < 2.6) & (q[:, 2] < -16),
                       "room's walls": lambda q: np.abs(np.abs(q[:, 1]) - 4.2) < .005, "ears' sides": lambda q: (np.abs(np.abs(q[:, 1]) - 9.2) < .005) & (q[:, 0] > 14), "head seats": lambda q: np.abs(q[:, 0] - 8) < .005},
}
for _n in ("left", "right"):
    CARRY[f"HandleLinkLong {_n}"] = {"pin bores": lambda q: (on_pin(q, 0, 0, 4) | on_pin(q, -23.06, 22.9, 4)) & (np.abs(q[:, 1]) > 1.7), "outline with both notches": _long, "sides": lambda q: np.abs(np.abs(q[:, 1]) - 2.5) < .005}


_m = lambda f: (lambda q: f(q * (1, -1, 1)))                          # the same spots on the other side
CARRY["HandleBoneLeft"] = {k: _m(f) for k, f in CARRY["HandleBoneRight"].items()} | {
    "crank window": lambda q: (q[:, 1] > 4.3) & (q[:, 1] < 9.1) & (np.abs(np.hypot(q[:, 0] - 9.2, q[:, 2] + 3.05) - 8.45) < 2.42) & (q[:, 2] < -7.9) & (q[:, 0] > 4) & (q[:, 0] < 16),
    "lever pocket's wall": lambda q: (q[:, 1] > 9.3) & (q[:, 2] > -16.9) & (((q[:, 0] > 11.6) & (q[:, 0] < 31) & (q[:, 2] < -14.8)) | on_pin(q, 9.2, -3.05, 27.05)),
    "screw seats and holes": lambda q: np.any([(np.abs(np.hypot(q[:, 0] - x, q[:, 2] - z) - r) < .01) for x, z in ((19, -30), (18, -56), (18, -90)) for r in (4.55, 2.5)], axis=0)}


CARRY["HandleWoodRight"] = {"floor": lambda q: np.abs(q[:, 1] + 6.2) < .003, "ledge on the plate": lambda q: np.abs(q[:, 1] + 9.2) < .003, "sides of the deeper middles": lambda q: (q[:, 1] < -6.4) & (q[:, 1] > -9.0),
                            "border along the metal": lambda q: (q[:, 1] < -9.4) & (np.abs(np.hypot(q[:, 0] + 141.2, q[:, 2] + 33.85) - 153.7) < .01) & (q[:, 2] < -2) & (q[:, 2] > -43), "smooth outside and knurl": lambda q: q[:, 1] < -11.5}
CARRY["HandleWoodLeft"] = {k: _m(f) for k, f in CARRY["HandleWoodRight"].items()}
CARRY["HandleCheekLeft"] = {"floor": lambda q: (np.abs(q[:, 1] - 17.2) < .003) | (np.abs(q[:, 1] - 20.1) < .003), "outline": lambda q: (q[:, 1] > 17.3) & (q[:, 1] < 23.4) & ((np.abs(np.hypot(q[:, 0] + 31.05, q[:, 2] + 6.05) - 51.2) < .01) | (np.abs(q[:, 2] - 17.55 - (q[:, 0] + 9.5) * math.tan(math.radians(66.8))) < .01) | _line(q, 5.5, 18.379)),
                            "outside flat": lambda q: np.abs(q[:, 1]) > 23.45, "flow into the grip": lambda q: (np.abs(q[:, 2]) > .05) & (q[:, 2] < 9) & (q[:, 1] > 17.3) & (np.hypot(q[:, 0] + 31.05, q[:, 2] + 6.05) < 51.1) & (q[:, 2] - 17.55 < (q[:, 0] + 9.4) * math.tan(math.radians(66.8))) & (q[:, 1] < 23.45)}
CARRY["HandleCheekRight"] = {k: _m(f) for k, f in CARRY["HandleCheekLeft"].items()}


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
        if tag == "cad_to_solved" and name in CARRY:
            q = trimesh.transform_points(p, Ti)
            out["carries"] = {k: [int(w.sum()), round(float(np.percentile(d[w], 99.5)), 3), round(float(d[w].max()), 3)] for k, w in ((k, f(q)) for k, f in CARRY[name].items()) if w.any()}      # spots, 99.5 %, largest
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
    for n in [a for a in sys.argv[1:] if a != "-c"] or PARTS:
        res[n] = compare(n)
        print(n, json.dumps(res[n].get("carries") if "-c" in sys.argv else res[n], indent=None))
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
