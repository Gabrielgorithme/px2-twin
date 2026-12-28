"""HANDLE-EASY-MILL: does the 5 mm key still reach the M6 (the third mirrors the second) of the new bow piece with the handle on -> hexkey.json. Simulated, geometry: 80 x 28 L-key (ISO 2936), rays round its outline,
against every part of the handle (his bow not included). Swing = how far its free arm turns without touching.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/hexkey.py"""
import json

import numpy as np
import trimesh

import easy as E                                                   # first: paths
import swing as W
from grip_a import D

N = W.load()
N["bow piece"] = W.A.man(trimesh.load(E.OUT / "bow.stl"))
X, Y, Z = np.array([E.FN[0], 0, E.FN[1]]), np.array([0, 1.0, 0]), np.array([E.FS[0], 0, E.FS[1]])
O = np.array([E.C0[0], 0, E.C0[1]])
TOP, DEEP, R = E.BOW["t"] + 6.0, 3.0, 5 * 0.577                    # head's top, socket's depth, key across its corners
out = {}
for s in (0.0, 0.5, 1.0):
    ms = []
    for n, m in N.items():
        if n.startswith("M6"):
            continue
        q = m.transform(np.asarray(W.S.where(W.KIND[n], s, 0 if s in (0, 1) else D["travel"]))[:3, :4]).to_mesh()
        ms.append(trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False))
    m = trimesh.util.concatenate([k for k in ms if k.bounds[1][2] > -100])
    for y in (0.0, E.BOW["m6_y"]):
        c = O + X * TOP + Y * y
        a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        ring = np.array([c + R * (np.cos(k) * Y + np.sin(k) * Z) for k in a] + [c])
        for arm, inside, swing in (("short arm in", 28, 80), ("long arm in", 80, 28)):
            h = inside - DEEP
            hit, ray, _ = m.ray.intersects_location(ring, np.tile(X, (len(ring), 1)))
            near = np.linalg.norm(hit - ring[ray], axis=1).min() if len(hit) else 999.0
            if near < h + 2.8:
                out.setdefault(f"y {y:+.0f}", {})[f"way {s}, {arm}"] = f"axis blocked at {near:.1f}"
                continue
            ks = np.linspace(0, 2 * np.pi, 36, endpoint=False)
            ds = [np.cos(k) * Y + np.sin(k) * Z for k in ks]
            o = np.array([c + X * (h + i) + np.cross(X, d) * j for d in ds for i, j in ((0, 0), (-2.5, 0), (0, 2.5), (0, -2.5))])
            p, r, _ = m.ray.intersects_location(o, np.repeat(ds, 4, axis=0))
            near = np.linalg.norm(p - o[r], axis=1) < swing if len(p) else np.zeros(0, bool)
            hits = set((r[near] // 4).tolist())
            free = [k not in hits for k in range(36)]
            run = best = 0
            for f in free * 2:
                run = run + 1 if f else 0
                best = max(best, run)
            out.setdefault(f"y {y:+.0f}", {})[f"way {s}, {arm}"] = min(best, 36) * 10
print(json.dumps(out, indent=1))
(E.HERE / "hexkey.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
