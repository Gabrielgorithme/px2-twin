"""HANDLE-REAR-LOOK: each changed part against every part that moves past it or stands beside it, 47 positions -> fold_<name>.json. simulated, exact meshes (STL tolerance 0.03).
Run: python docs/handles/rear/fold.py now|flow|wedge|slim"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import manifold3d as mf
import numpy as np
import trimesh
from kin import kind, poses, where
from sheet import scene_of

NEW = ("HandleBowPiece", "HandleBone", "HandleLeft", "HandleRight", "HandleCheek", "HandleWood", "HandleSeal", "SliderBody_MidPlate2")
name = sys.argv[1]


def man(pd):
    t = trimesh.Trimesh(pd.points, pd.regular_faces)
    t.merge_vertices(digits_vertex=4)
    return mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))


o, bad = {}, []
for n, m in scene_of(name).items():
    if n.startswith("SliderBody_MidPlate2_a"):
        continue                                              # thin add-on, same skin as the handle side beside it
    q = man(m)
    if q.is_empty():
        bad.append(n)
    else:
        o[n] = (q, kind(n))
box = {n: np.array(q.bounding_box()) for n, (q, _) in o.items()}
new = [n for n in o if n.startswith(NEW)]
res = {}
for i, (s, d) in enumerate(poses):
    M = {k: where(k, s, d) for k in {k for _, k in o.values()}}
    at = {n: q.transform(M[k][:3, :4]) for n, (q, k) in o.items()}
    bb = {n: np.array(q.bounding_box()) for n, q in at.items()}
    for a in new:
        for c in o:
            if c == a or (c in new and c < a) or o[a][1] == o[c][1]:
                continue
            if (bb[a][:3] > bb[c][3:] + 2).any() or (bb[c][:3] > bb[a][3:] + 2).any():
                continue
            v, g = (at[a] ^ at[c]).volume(), at[a].min_gap(at[c], 2.0)
            e = res.setdefault(f"{a} | {c}", {"overlap mm3": [0, 0, 0], "gap mm": [9, 0, 0]})
            if v > e["overlap mm3"][0]:
                e["overlap mm3"] = [round(v, 3), round(s, 3), round(d, 2)]
            if g < e["gap mm"][0]:
                e["gap mm"] = [round(g, 3), round(s, 3), round(d, 2)]
still = {}                                                     # parts that stand still beside the bow piece, and halves/wood among themselves
for a in new:
    for c in o:
        if c == a or (c in new and c < a) or o[a][1] != o[c][1] or (box[a][:3] > box[c][3:]).any() or (box[c][:3] > box[a][3:]).any():
            continue
        v = (o[a][0] ^ o[c][0]).volume()
        if v > 0.05:
            still[f"{a} | {c}"] = round(v, 2)
out = {"label": "simulated, exact meshes", "positions": len(poses), "not closed, left out": bad,
       "moving: overlap mm3, way, pull / least gap": dict(sorted(res.items(), key=lambda t: t[1]["gap mm"][0])), "same body: overlap mm3": still}
json.dump(out, open(f"docs/handles/rear/fold_{name}.json", "w", encoding="utf-8", newline="\n"), indent=1)
print(name, "left out", bad)
for k, e in res.items():
    if e["overlap mm3"][0] > 0.02 or e["gap mm"][0] < 0.25:
        print("  ", k, e)
print("   same body", still)
