"""Smallest gap from the metal the R3 corner adds (outline between the old R2 and the new R3 arc, B z 17.9-23.0) to
every neighbour of the twin mesh set, and to the handles with their 1 mm x 45 deg nose break -> clearance.json"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))


def main():
    import trimesh
    from tools.fe.twin import part_mesh
    th = np.linspace(0, np.radians(75.39), 40)
    c = np.array([25.892, 13.55])                       # R3 centre (part X, Z), read back from SolidWorks
    arc = np.c_[c[0] + 3 * np.sin(th), c[1] - 3 * np.cos(th)]
    z = np.linspace(17.9, 23.0, 18)
    P = np.array([[x - 247.4868, s * w - 0.05, k] for x, w in arc for s in (1, -1) for k in z])
    rows = []
    for x in json.loads((REPO / "data/meshes/px2_2026-12-21/parts.json").read_text(encoding="utf-8"))["parts"]:
        n = x.get("node") or x.get("name")
        if n.startswith("Tensioner"):
            continue
        try:
            m = part_mesh(n)
        except Exception as e:  # noqa: BLE001
            print("skip", n, str(e)[:60])
            continue
        lo, hi = m.bounds
        if np.any(lo > P.max(0) + 25) or np.any(hi < P.min(0) - 25):
            continue
        t = np.asarray(m.triangles)
        d = [np.linalg.norm(trimesh.triangles.closest_point(t, np.repeat(q[None], len(t), 0)) - q, axis=1).min() for q in P]
        i = int(np.argmin(d))
        rows.append([n, round(float(d[i]), 2), P[i].round(2).tolist()])
    rows.sort(key=lambda r: r[1])
    for r in rows[:14]:
        print(r)
    # handle nose: tip x -220.89, inner face y 10.5 (B), break 1.0 x 45 deg: gap of the arc to the 45 deg face
    a = P[(P[:, 1] > 0) & (P[:, 0] < -220.89 + 1e-9)]
    depth = a[:, 1] - 10.5                              # how far the arc stands proud of the block side
    room = np.clip(a[:, 0] - (-220.89 - 1.0), 0, None)  # y room the break opens at that x
    k = {"max_proud_mm": round(float(depth.max()), 3), "min_room_minus_proud_mm": round(float((room - depth).min()), 3)}
    print(k)
    Path(__file__).with_name("clearance.json").write_text(json.dumps({"label": "mesh distance, twin mesh set px2_2026-12-21 (handles "
        "WITHOUT the nose break there: 0 = the overlap the break removes)", "rows": rows[:14], "handle_nose_with_break": k}, indent=1) + "\n",
        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
