"""TWIN-MESH: closed-mesh volume of every node of a twin mesh set vs the CAD volume in a cad_sync record.

    python docs/twin_mesh/mesh_volume_check.py [--mesh px2_2026-12-14] [--record data/cad_sync/records/2026-12-14_safesource.json]

Why: the first gmsh sets (12-14) had inconsistent triangle winding (199 of 231 nodes off by more than 2 %, the limbs
-9041 mm3 for +41393); frame check, part map and viewer self-test did not see it. A consistently wound closed mesh has
the CAD volume to within its chordal sag. Prints one JSON summary; read-only.
"""
import argparse
import json
from pathlib import Path

import trimesh

REPO = Path(__file__).resolve().parents[2]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", default="px2_2026-12-14")
    ap.add_argument("--record", default="data/cad_sync/records/2026-12-14_safesource.json")
    a = ap.parse_args(argv)
    rec = json.loads((REPO / a.record).read_text(encoding="utf-8"))["parts"]
    cad = {k.replace("@", "_"): v.get("volume_mm3") for k, v in rec.items()}
    sc = trimesh.load(REPO / "data" / "meshes" / a.mesh / "px2.glb", force="scene", process=False)
    rows = []
    for n in sc.graph.nodes_geometry:
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        c = cad.get(n.split("#")[0])
        if not c:
            continue
        rows.append((n, round(float(m.volume), 2), c, round(100 * (float(m.volume) / c - 1), 3)))
    rows.sort(key=lambda r: -abs(r[3]))
    out = {"mesh": a.mesh, "record": a.record, "n_compared": len(rows),
           "n_over_2pct": sum(abs(r[3]) > 2 for r in rows), "n_negative": sum(r[1] < 0 for r in rows),
           "worst": [{"node": r[0], "mesh_mm3": r[1], "cad_mm3": r[2], "pct": r[3]} for r in rows[:12]]}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
