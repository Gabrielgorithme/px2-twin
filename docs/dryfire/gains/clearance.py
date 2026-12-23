"""DRYFIRE-GAINS-DRAFT: metal added by each new shape (surface points of the new STEP outside the old one), placed in frame B,
and its distance to every twin part (mesh set of the day, export pose). Mesh distances, `simulated`.

    python -m docs.dryfire.gains.clearance <Part>:<shape> ...    -> clearance.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def surf(path, h=0.5):
    import gmsh
    import trimesh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(path))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        F = np.concatenate([gmsh.model.mesh.getElementsByType(2, s)[1] for _, s in gmsh.model.getEntities(2)]).reshape(-1, 3)
    finally:
        gmsh.finalize()
    ix = np.zeros(int(t.max()) + 1, int)
    ix[t.astype(int)] = np.arange(len(t))
    m = trimesh.Trimesh(x.reshape(-1, 3), ix[F.astype(int)], process=True)
    m.fix_normals()
    return m


def to_B(part, p):
    if part == "RearLimbHolder":
        from docs.fe.riser.loads import CLAMP_PT, N0, T0
        s, n = -28 - p[:, 0], p[:, 1] + 4
        return np.c_[CLAMP_PT[0] + s * T0[0] + n * N0[0], CLAMP_PT[1] + s * T0[1] + n * N0[1], 23.4 - p[:, 2]]
    if part == "LimbClamp":
        from docs.fe.crosscheck import bow_geom as BG
        return BG.clamp_to_B(p)
    if part == "Tensioner":
        return np.c_[p[:, 0] - 247.4868, -p[:, 2] - 0.05, p[:, 1] + 23.0001]
    raise KeyError(part)


def main():
    import trimesh
    from scipy.spatial import cKDTree
    from docs.dryfire.gains.cases import step
    from tools import fe
    from tools.fe.twin import part_mesh
    names = fe.describe().split("\n", 1)[1].split(", ")
    M = {}
    for n in names:
        try:
            M[n] = part_mesh(n)
        except Exception:  # noqa: BLE001 - a node without a solid
            pass
    out = HERE / "clearance.json"
    db = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    model = {"RearLimbHolder": "holder", "LimbClamp": "clamp", "Tensioner": "slot"}
    for a in sys.argv[1:]:
        part, shape = a.split(":")
        old, new = surf(step(model[part], "old")), surf(step(model[part], shape))
        p = np.r_[new.vertices, new.triangles_center]
        # faces both shapes share mesh identically: only points with no twin on the old shape are measured, 300 at a time (memory)
        p = p[cKDTree(np.r_[old.vertices, old.triangles_center]).query(p)[0] > 1e-6]
        print(a, len(p), "points", flush=True)
        d = np.concatenate([-trimesh.proximity.signed_distance(old, p[i:i + 300]) for i in range(0, len(p), 300)])
        q = p[d > 0.03]
        b = to_B(part, q)
        own = min(M, key=lambda n: np.abs(np.array(M[n].bounds) - np.array([to_B(part, new.vertices).min(0), to_B(part, new.vertices).max(0)])).max())
        rows = []
        for n, m in M.items():
            if n == own or (m.bounds[0] > b.max(0) + 8).any() or (m.bounds[1] < b.min(0) - 8).any():
                continue
            dd = np.concatenate([trimesh.proximity.closest_point(m, b[i:i + 300])[1] for i in range(0, len(b), 300)])
            i = int(np.argmin(dd))
            inside = bool(m.is_watertight and m.contains(b[[i]])[0])
            rows.append([n, round(float(-dd[i] if inside else dd[i]), 2), b[i].round(2).tolist()])
        rows.sort(key=lambda r: r[1])
        db[a] = dict(points=len(q), furthest_out_mm=round(float(d.max()), 2), own_node=own, added_box_part=[q.min(0).round(2).tolist(), q.max(0).round(2).tolist()], nearest=rows[:8])
        out.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(db[a]), flush=True)


if __name__ == "__main__":
    main()
