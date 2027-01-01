"""KNURL-REAL: old against new, from SolidWorks' exports of the two side woods (scratch/cad/{old_,new_}{Left,Right}.step): volume, faces, and the triangles the twin's mesher makes (cascadio, 0.05 mm, 0.5 rad) -> check.json"""
import json
import tempfile
from pathlib import Path

import cascadio
import trimesh

O = {"label": "simulated geometry, SolidWorks exports; triangles as tools/mesh_pipeline.py makes them (0.05 mm, 0.5 rad)"}
for s in ("Left", "Right"):
    for t in ("old_", "new_"):
        with tempfile.TemporaryDirectory() as tmp:
            g = Path(tmp) / "a.glb"
            cascadio.step_to_glb(f"scratch/cad/{t}{s}.step", str(g), 0.05, 0.5)
            m = trimesh.load(g, process=False)
            O[t + s] = {"triangles": int(sum(len(x.faces) for x in m.geometry.values())), "glb_kB": round(g.stat().st_size / 1024)}
    print(s, O["old_" + s], O["new_" + s])
g = trimesh.load("px2_twin/web/3d/meshes/px2_2027-01-01_trim/px2.glb", process=False)
O["whole_twin_triangles_today"] = int(sum(len(g.geometry[g.graph[n][1]].faces) for n in g.graph.nodes_geometry))
print(O["whole_twin_triangles_today"])
(Path(__file__).parent / "check.json").write_text(json.dumps(O, indent=1) + "\n", encoding="utf-8", newline="\n")
