"""HANDLE-DESIGN-2: overlaps of the finished 3D bodies over the whole motion, clearances and hand sizes -> numbers.json, "checks".

Poses: locked down and folded; the bolt opening in tenths, both positions; swinging with the bolt open every 5 degrees.
The bow: side view of what moves against the bow's solid outline within |y| 17 (metal) and 24 (wood), mm2.
Run after solids.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/check.py
"""
import json

import numpy as np
import trimesh
from shapely.ops import unary_union

from shape import D_, DV, HERE, I, M, P, base_side, below, bone_side, folded_at, girth, grip_at, grip_side, hub_side, side_checks  # noqa: F401
from solids import PARTS

TOL = 0.5
sc = trimesh.load(HERE / "option2.glb")
B = {}
for n in PARTS:
    if not n.startswith("mark"):
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=5)      # the GLB keeps 7 digits
        m.update_faces(m.nondegenerate_faces())
        assert m.is_volume, n
        B[n] = m


def clashes(deg, s, same=False):
    H, sh = M.turn(deg, P), M.shift((DV[0] * D_["travel"] * s, 0, DV[1] * D_["travel"] * s))
    pos = {n: m.copy().apply_transform(np.eye(4) if PARTS[n][1] == "fixed" else H if PARTS[n][1] == "moving" else H @ sh) for n, m in B.items()}
    bad, names = {}, list(pos)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (PARTS[a][1] == PARTS[b][1]) != same:
                continue
            p, q = pos[a], pos[b]
            if (p.bounds[0] > q.bounds[1] - 0.01).any() or (q.bounds[0] > p.bounds[1] - 0.01).any():
                continue
            x = trimesh.boolean.intersection([p, q])
            v = abs(float(x.volume)) if len(x.faces) else 0.0
            if v > TOL:
                bad[f"{a} / {b}"] = round(v, 2)
    return bad


def worst(poses):
    out = {}
    for d, s in poses:
        for k, v in clashes(d, s).items():
            if v > out.get(k, [0])[0]:
                out[k] = [v, float(d), round(float(s), 1)]
    return out


R = {"overlaps_over_mm3": TOL, "locked_down": clashes(0, 0), "locked_folded": clashes(I.FOLD, 0), "parts_that_stay_together": clashes(0, 0, True),
     "bolt_opening_tenths_both_positions": worst([(d, s) for d in (0, I.FOLD) for s in np.linspace(0, 1, 11)]),
     "swinging_every_5_deg": worst([(a, 1.0) for a in np.arange(0, I.FOLD + 0.1, 5)])}
wood = grip_side(0).intersection(below(D_["wood_top_z"]))
path = {a: (round(folded_at(bone_side(), a).intersection(I.body(17)).area, 2), round(folded_at(wood, a).intersection(I.body(24)).area, 2)) for a in np.arange(0, I.FOLD + 0.1, 2.5)}
R["against_the_bow_worst_mm2"] = {"bones": max(v[0] for v in path.values()), "wood": max(v[1] for v in path.values())}
sw = I.sweep()
R["to_the_arm_sweep_mm"] = {"base_and_hub": round(unary_union([hub_side(), base_side()]).distance(sw), 1), "folded_handle": round(folded_at(unary_union([bone_side(), wood]), I.FOLD).distance(sw), 1)}
hz = I.fold(I.hand_zone())
R["large_hand_folded_mm"] = {"to_bow": round(hz.distance(I.body(46)), 1), "to_arm_sweep": round(hz.distance(sw), 1), "to_limb_holders_sideways": round(55.6 - (D_["grip"][5][3] + I.FINGER), 1)}
R["side"] = side_checks()
f = HERE / "numbers.json"
d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
d["checks"] = R
f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(R, indent=1))
