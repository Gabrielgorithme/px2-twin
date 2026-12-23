"""CAM-DRYPROOF: how close the cords come to the metal a study cam adds.

New metal = points of the study cam's surface (0.25 mm apart) more than 0.15 mm off today's cam. Cords, part frame:
  free string / free cable: the twin's own lines at every second sample of the shot and dry-fire timelines (scratch/clr/tl_*.json,
  docs/fe/fe1212/clearance/timeline.py; they stop at brace, past it the string only turns further from the new metal);
  string eye + tail and cable eye + run to the hub: drawn here from STR-SIZE's loops (throats 12.0 / 12.2 mm from the posts' centres).
Gap = distance to the cord's centre line minus its radius (served string 1.4225, cable eye 1.261 mm, upper band).
  python -m docs.cam_dryproof.clear d9     -> clear.json
"""
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

from docs.cam_dryproof.shapes import H1, POST, REPO, step_of
from docs.cam_h1_oval.string_clear import seg_pts, to_part

RS, RC, ZS, ZC = 1.4225, 1.261, 2.0225, -2.1


def surf(step, h):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(REPO / step))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
        gmsh.model.mesh.generate(2)
        P = gmsh.model.mesh.getNodes()[1].reshape(-1, 3)
        T = np.concatenate([gmsh.model.mesh.getElementsByType(2)[1].reshape(-1, 3)])
        tag = gmsh.model.mesh.getNodes()[0].astype(int)
        ix = np.zeros(tag.max() + 1, int)
        ix[tag] = np.arange(len(tag))
        return P, P[ix[T.astype(int)]]
    finally:
        gmsh.finalize()


def eye(c, rc, D, pull, z, tail):
    c, a0, h = np.array(c), math.radians(pull), math.acos(rc / D)
    t = c + D * np.array([math.cos(a0), math.sin(a0)])
    a = np.linspace(a0 + h, a0 + 2 * math.pi - h, 200)
    P = [t, *(c + rc * np.c_[np.cos(a), np.sin(a)]), t]
    return [seg_pts(np.c_[np.array(P), np.full(len(P), z)], 0.05), seg_pts(np.c_[np.vstack([t, tail]), np.full(1 + len(tail), z)], 0.05)]


def main(tag):
    import trimesh
    _, T0 = surf(step_of("today"), 0.4)
    N, _ = surf(step_of(tag), 0.25)
    N = N[(N[:, 0] > -18) & (np.abs(N[:, 1]) < 32)]
    m0 = trimesh.Trimesh(T0.reshape(-1, 3), np.arange(3 * len(T0)).reshape(-1, 3))
    near = cKDTree(m0.sample(3000000)).query(N)[0]
    N = N[near > 0.15]
    tree, gaps = cKDTree(N), {}

    def put(k, X, r):
        d, i = tree.query(X)
        j = int(d.argmin())
        if k not in gaps or d[j] - r < gaps[k]["gap_mm"]:
            gaps[k] = dict(gap_mm=round(float(d[j] - r), 3), cord=X[j].round(2).tolist(), metal=N[i[j]].round(2).tolist())

    dead = np.array([(0.44 + 10 * math.cos(math.radians(-3.9)), -22.5 + 10 * math.sin(math.radians(-3.9)))])
    q = np.radians(np.linspace(173, 215, 40))
    hub = 10.76 * np.c_[np.cos(q), np.sin(q)]
    for k, c, r, D, pull, z, tail, rad in (("string", POST, 2.5 + RS, 12.0, 266.1, ZS, dead, RS), ("cable", H1, 6.5 + RC, 12.2, 262.9, ZC, hub, RC)):
        loop, run = eye(c, r, D, pull, z, tail)
        put(f"{k} eye", loop, rad)
        put(f"{k} from its eye to the {'dead end' if k == 'string' else 'hub'}", run, rad)
    for tl in ("shot", "dry"):
        for s in json.loads((REPO / f"scratch/clr/tl_{tl}.json").read_text(encoding="utf-8"))["samples"][::2]:
            pose = s["poses"].get("cam_left")
            for k, key, r in (("string", "string_primary_left", RS), ("cable", "cable_secondary_left", RC)):
                sh = s["shapes"].get(key)
                if pose is None or sh is None:
                    continue
                X = to_part(seg_pts(np.array(sh["points_B"]), 0.2), pose)
                X = X[np.hypot(X[:, 0], X[:, 1]) < 40]
                if len(X):
                    put(f"free {k}, {tl}", X, r)
    f = Path(__file__).with_name("clear.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    res[tag] = dict(label="geometry; cord poses simulated", new_metal_points=len(N), gaps=gaps)
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(tag, len(N), json.dumps(gaps, indent=0))


if __name__ == "__main__":
    for t in sys.argv[1:]:
        main(t)
