"""HANDLE-EASY-MILL: (1) the whole fold again with the new key and bow piece (grip_a/swing.py's own test: 47 positions, exact meshes), old and new; least gaps of the two parts;
(2) which surface a cutter can't see from the set-ups' directions, old and new -> check.json
Run after easy.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/check.py"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

import easy as E                                                   # first: paths
import swing as W
from grip_a import D, L

HERE = Path(__file__).resolve().parent
OLD = E.HERE.parents[3] / "scratch/handle_grip/final"
MOVES = {"bow piece": ("short link", "long link left", "long link right", "bone left", "bone right", "key", "core", "pin A", "pin B", "body left", "body middle", "body right", "wood left", "wood right"),
         "key": ("bow piece", "body left", "body middle", "body right", "short link", "long link left", "long link right", "bone left", "bone right", "core", "spacer 1", "pin A", "pin B", "lever")}


SCREWS = ("M6 left", "M6 middle", "M6 right")
MOVES |= {n: ("short link", "long link left", "long link right", "bone left", "bone right", "core", "wood left", "wood right") for n in SCREWS}


def parts(new):
    N = W.load()
    if new:
        for n, f in (("key", "key"), ("bow piece", "bow")):
            N[n] = W.A.man(trimesh.load(E.OUT / f"{f}.stl"))
        out = (E.BOW["t"] - 8.0) * E.FN                            # the three M6 sit on the thicker plate's flat rear face: that much farther out
        for n in SCREWS:
            N[n] = N[n].translate((float(out[0]), 0.0, float(out[1])))
    return N


def fold(N):
    T, worst, gap = D["travel"], {}, {}
    poses = [(0, 0), (1, 0), (0, 0.6), (1, T / 2), (0, T), (1, T)] + [(float(s), min(T, max(L.lift(float(s)), T if s < 0.13 else 0) + 0.05)) for s in np.r_[0.004, np.linspace(0, 1, 41)[1:-1], 0.996]]
    for s, d in poses:
        for k, v in W.clashes(N, s, d).items():
            if v > worst.get(k, [0])[0]:
                worst[k] = [v, round(s, 3), round(d, 2)]
        at = {n: m.transform(np.asarray(W.S.where(W.KIND[n], s, d))[:3, :4]) for n, m in N.items()}
        for a, bs in MOVES.items():
            for b in bs:
                if W.KIND[a] != W.KIND[b] and W.near(at[a], at[b], 3.0) and (g := at[a].min_gap(at[b], 3.0)) < gap.get(f"{a} / {b}", [3.0])[0]:
                    gap[f"{a} / {b}"] = [round(g, 3), round(s, 3), round(d, 2)]
    return {"positions": len(poses), "overlaps_worst_mm3_at_way_at_pull": worst, "least_gap_mm_at_way_at_pull": dict(sorted(gap.items(), key=lambda t: t[1][0])),
            "same_group_overlaps_mm3": {k: v for k, v in W.clashes(N, 0, 0, True, 0.02).items() if "bow piece" in k or "key" in k}}


def hidden(f, axes):
    """mm2 of surface that no straight line along one of the cutter directions reaches (cutter size left out)"""
    m = trimesh.load(f)
    m.merge_vertices()
    m = m.subdivide_to_size(0.8, max_iter=12) if hasattr(m, "subdivide_to_size") else m
    c, n, a = m.triangles_center, m.face_normals, m.area_faces
    open_ = np.zeros(len(a), bool)
    for d in axes:
        d = np.asarray(d, float) / np.linalg.norm(d)
        i = np.nonzero(~open_ & (n @ d > -0.1))[0]
        o = c[i] + n[i] * 0.08 + d * 1e-4
        open_[i] = ~m.ray.intersects_any(o, np.tile(d, (len(i), 1)))
    return round(float(a[~open_].sum()), 1), m, ~open_


def views():
    Y, V = np.array([0, 1.0, 0]), np.array([L.V[0], 0, L.V[1]])
    X = np.array([E.FN[0], 0, E.FN[1]])
    T = lambda deg: np.array([(q := E.FN * np.cos(np.radians(deg)) - E.FS * np.sin(np.radians(deg)))[0], 0, q[1]])
    o = {}
    for tag, k, b in (("old", OLD / "key.stl", OLD / "bow piece.stl"), ("new", E.OUT / "key.stl", E.OUT / "bow.stl")):
        o[tag] = {"key, both sides": hidden(k, (Y, -Y))[0], "key, both sides and from above": hidden(k, (Y, -Y, V))[0],
                  "bow piece, both sides, front and rear": hidden(b, (Y, -Y, X, -X))[0], "the same and the rear tilted 15.25 deg": hidden(b, (Y, -Y, X, -X, T(15.25)))[0],
                  "both sides, rear, front and a second tilt 23 deg": hidden(b, (Y, -Y, X, -X, T(15.25), T(23.0)))[0]}
    return o


if __name__ == "__main__":                                         # check.py [views] [old] [new]
    f = HERE / "check.json"
    o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for tag in sys.argv[1:] or ("views", "old", "new"):
        if tag == "views":
            o["hidden_from_the_cutter_mm2"] = views()
        else:
            N = parts(tag == "new")
            o[tag] = fold(N)
            E_, _h = W.his_bow()
            poses = [(0, 0.0), (0.0025, D["travel"]), (0, D["travel"]), (0.05, D["travel"]), (0.1, D["travel"]), (0.5, 1.0), (1, 0.0)]
            bad, gap = W.against_bow({n: N[n] for n in ("key", "bow piece")}, E_, poses)
            o[tag] |= {"his_bow_overlaps_mm3": bad, "his_bow_gaps_mm": gap, "mass_g": {n: round(N[n].volume() * 2.81e-3, 1) for n in ("key", "bow piece")}}
        print(tag, json.dumps(o.get(tag, o.get("hidden_from_the_cutter_mm2")), indent=1), flush=True)
        f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
