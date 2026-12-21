"""Smallest gap from Gabriel's Fillet25 (its computed face, checked against SolidWorks by probe_sw.py) to every
neighbour in the current twin mesh set (px2_2026-12-21, export pose, CableKnob at (b)). Added material only: the rest
of the Tensioner is unchanged.   python docs/tens_resolve/fillet/clearance.py -> clearance.json"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(HERE), str(REPO)]


def main():
    import trimesh
    from probe_points import points
    from tools.fe.twin import part_mesh
    p = np.array(points())
    b = np.c_[p[:, 0] - 247.4868, -p[:, 2] - 0.05, p[:, 1] + 23.0001]
    new = np.minimum(abs(b[:, 1] - 10.5), abs(b[:, 1] + 10.6)) > 0.05   # off the old scoop edge (y 10.5 / -10.6)
    names = sorted(x["node"] if "node" in x else x["name"] for x in nodes(REPO / "data/meshes/px2_2026-12-21/parts.json"))
    rows = []
    for n in names:
        if n.startswith("Tensioner"):
            continue
        try:
            m = part_mesh(n)
        except Exception as e:  # noqa: BLE001
            rows.append([n, None, str(e)[:80]])
            continue
        lo, hi = m.bounds
        if np.any(lo > b.max(0) + 12) or np.any(hi < b.min(0) - 12):
            continue
        tri = np.asarray(m.triangles)
        near = [trimesh.triangles.closest_point(tri, np.repeat(q[None], len(tri), 0)) for q in b]
        dd = [np.linalg.norm(c - q, axis=1) for c, q in zip(near, b)]
        d = np.array([x.min() for x in dd])
        i = int(np.argmin(d))
        k = int(np.argmin(dd[i]))                  # side of the nearest triangle
        inside = float((b[i] - near[i][k]) @ m.face_normals[k]) < -1e-6
        j = int(np.flatnonzero(new)[np.argmin(d[new])])
        c = near[j][int(np.argmin(dd[j]))]
        rows.append([n, round(float(d[i]), 2), np.round(b[i], 2).tolist(), "inside" if inside else "outside",
                     {"gap_off_old_edge_mm": round(float(d[j]), 2), "at_B": np.round(b[j], 2).tolist(),
                      "neighbour_at_B": np.round(c, 2).tolist()}])
    rows.sort(key=lambda r: 1e9 if r[1] is None else r[1])
    for r in rows[:8]:
        print(r)
    (HERE / "clearance.json").write_text(json.dumps({"label": "simulated (mesh distance, twin mesh set px2_2026-12-21, "
        "export pose); parts within 12 mm; per row: gap of the whole face "
        "(its lower edge is the old scoop edge, already there before), then of the added material off that edge", "rows": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")


def nodes(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    d = d.get("parts", d) if isinstance(d, dict) else d
    return [x if isinstance(x, dict) and ("node" in x or "name" in x) else {"node": k} for k, x in
            (d.items() if isinstance(d, dict) else enumerate(d))]


if __name__ == "__main__":
    main()
