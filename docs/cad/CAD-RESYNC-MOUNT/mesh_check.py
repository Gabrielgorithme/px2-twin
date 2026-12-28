"""CAD-RESYNC-MOUNT: the new mesh set against SolidWorks' own read. Per part: STEP solid volume and mesh volume against the
SolidWorks volume; per instance: the mesh's centre of volume against the SolidWorks centre of mass placed by the record.

    python docs/cad/CAD-RESYNC-MOUNT/mesh_check.py   -> mesh_check.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

rec = cs.read_json(REPO / "data/cad_sync/pending/2026-12-27_resyncmount.json")
man = json.loads((REPO / "data/meshes/px2_2026-12-27/parts.json").read_text(encoding="utf-8"))
sc = trimesh.load(REPO / "data/meshes/px2_2026-12-27/px2.glb", force="scene")
print("parts.json fields:", list(man["parts"][0]))
by = {}
for p in man["parts"]:
    T, g = sc.graph[p["node"]]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    m.merge_vertices()
    by.setdefault(p.get("product") or p["node"].split("#")[0], []).append((p, m))
rows, worst = {}, []
for name, lst in by.items():
    cand = [v for k, v in rec["parts"].items() if k == name or k.split("@")[0] == name]
    if not cand:
        rows[name] = "no SolidWorks part of this name"
        continue
    sw = [(v["volume_mm3"], v["com_mm"], i) for v in cand for i in v["instances"]]
    left = list(range(len(sw)))
    for p, m in lst:
        scale = 1000.0 if m.extents.max() < 1.0 else 1.0
        c, vol = m.center_mass * scale, m.volume * scale ** 3
        def d(k):
            t = np.array(sw[k][2]["transform"])
            return float(np.linalg.norm(np.array(sw[k][1]) @ t[:9].reshape(3, 3) + t[9:] - c))
        if not left:
            rows[p["node"]] = "more nodes than instances"
            continue
        k = min(left, key=d)
        left.remove(k)
        r = dict(instance=sw[k][2]["name"], sw_mm3=sw[k][0], mesh_mm3=round(vol, 3), com_dist_mm=round(d(k) if k in left else float(
            np.linalg.norm(np.array(sw[k][1]) @ np.array(sw[k][2]["transform"])[:9].reshape(3, 3) + np.array(sw[k][2]["transform"])[9:] - c)), 4))
        for f in ("volume_mm3", "step_volume_mm3"):
            if p.get(f):
                r["step_mm3"] = p[f]
                r["step_vs_sw_pct"] = round((p[f] / sw[k][0] - 1) * 100, 5)
        rows[p["node"]] = r
(Path(__file__).with_name("mesh_check.json")).write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")
good = {k: v for k, v in rows.items() if isinstance(v, dict)}
print(len(good), "nodes matched;", {k: v for k, v in rows.items() if not isinstance(v, dict)})
print("largest centre distance", sorted(((v["com_dist_mm"], k) for k, v in good.items()), reverse=True)[:12])
print("largest STEP vs SW %", sorted(((abs(v["step_vs_sw_pct"]), k) for k, v in good.items() if "step_vs_sw_pct" in v), reverse=True)[:12])
