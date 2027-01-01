"""keep against today: which parts differ, and where metal came or went -> same_keep.json. simulated, geometry (meshes, so under 0.05 mm is noise)"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import manifold3d as mf
import numpy as np
import trimesh
from sheet import scene_of


def man(pd):
    t = trimesh.Trimesh(pd.points, pd.regular_faces)
    t.merge_vertices(digits_vertex=4)
    return mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))


a, b = scene_of("now"), scene_of(sys.argv[1])
out = {"label": "simulated, geometry", "parts only in one": sorted(set(a) ^ set(b))}
for k in sorted(set(a) & set(b)):
    if a[k].n_points == b[k].n_points and np.abs(a[k].points - b[k].points).max() < 1e-4:
        continue
    p, q = man(a[k]), man(b[k])
    e = {"volume mm3": [round(p.volume()), round(q.volume())]}
    for t, d in (("added", q - p), ("taken", p - q)):
        g = sorted((x for x in d.decompose() if x.volume() > 1.5), key=lambda x: -x.volume())
        e[t] = [[round(x.volume(), 1), *[[round(x.bounding_box()[i], 1), round(x.bounding_box()[i + 3], 1)] for i in range(3)]] for x in g[:8]]
    ba, bb = np.array(p.bounding_box()), np.array(q.bounding_box())
    e["outer box moved mm (low x y z, high x y z)"] = (bb - ba).round(2).tolist()
    out[k] = e
json.dump(out, open(f"docs/handles/rear/same_{sys.argv[1]}.json", "w", encoding="utf-8", newline="\n"), indent=1)
for k, v in out.items():
    print(k, json.dumps(v))
