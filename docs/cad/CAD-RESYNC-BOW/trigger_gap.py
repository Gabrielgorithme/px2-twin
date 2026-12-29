"""CAD-RESYNC-BOW: the trigger halves of 12-29 (WebCorner_R 3.0) against new STEPs: room to the mid arms, the changed place, and the least distance to every neighbour.

    python docs/cad/CAD-RESYNC-BOW/trigger_gap.py <folder with the new STEPs> [key]      -> trigger_gap.json
Simulated on CAD geometry (STEP meshed to 0.002 mm; the arms and neighbours from mesh set px2_2026-12-29). Frame B, mm."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools import pad_room as R  # noqa: E402
from tools import trigger_room as T  # noqa: E402

REC = json.loads((ROOT / "data/cad_sync/records/2026-12-29_resyncbow.json").read_text(encoding="utf-8"))["parts"]
OLD = "837642d2"                       # this branch's commit with the STEPs of the read before the edit
SCR = ROOT / "scratch/trigger_gap"


def mesh(part, step):
    import cascadio
    g = SCR / (part + ".glb")
    cascadio.step_to_glb(str(step), str(g), 0.002, 0.05)
    m = trimesh.load(g, force="mesh")
    t = np.array(REC[part]["instances"][0]["transform"], float)
    return trimesh.Trimesh((m.vertices * 1000) @ t[:9].reshape(3, 3) + t[9:12], m.faces)


SCR.mkdir(parents=True, exist_ok=True)
base = R.mesh_parts("px2_2026-12-29")
arms = {n: t for n, t in base.items() if "PlateMidarm" in n or n.startswith("TriggerReleaseBlock")}
M, out = {}, {"label": "simulated on CAD geometry", "need": T.NEED}
for tag in ("before", "after"):
    M[tag] = {}
    for p in ("TriggerLeft", "TriggerRight"):
        f = Path(sys.argv[1]) / f"{p}.step"
        if tag == "before":
            f = SCR / f"{p}_old.step"
            f.write_bytes(subprocess.run(["git", "show", f"{OLD}:docs/cad/CAD-RESYNC-BOW/steps/{p}.step"], cwd=ROOT, capture_output=True, check=True).stdout)
        M[tag][p] = mesh(p, f)
    r = T.room({**arms, **{f"{p}#1": m.vertices[m.faces] for p, m in M[tag].items()}})
    out[tag] = {"room_mm": {z: {str(b): round(g, 3) for b, g in q.items()} for z, q in r.items()}, "faults": T.faults(r)}
for p in M["before"]:
    a, b = M["before"][p], M["after"][p]
    d = np.concatenate([np.abs(trimesh.proximity.closest_point(y, x.vertices)[1]) for x, y in ((a, b), (b, a))])
    P = np.vstack([a.vertices, b.vertices])[d > 0.005]
    out.setdefault("changed_place", {})[p] = {"largest_mm": round(float(d.max()), 3), "box_B": [P.min(0).round(2).tolist(), P.max(0).round(2).tolist()]}
box = np.array([m.bounds for m in M["before"].values()])
lo, hi = box[:, 0].min(0) - 6, box[:, 1].max(0) + 6
near = {}
for n, t in base.items():
    if n.startswith(("TriggerLeft", "TriggerRight")) or (t.reshape(-1, 3).max(0) < lo).any() or (t.reshape(-1, 3).min(0) > hi).any():
        continue
    v = trimesh.Trimesh(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    pts = v.vertices[((v.vertices > lo) & (v.vertices < hi)).all(1)]
    if len(pts):
        q = [min(float(trimesh.proximity.closest_point(m, pts)[1].min()) for m in M[k].values()) for k in ("before", "after")]
        if abs(q[0] - q[1]) > 0.002 or n.startswith(("Safety", "TriggerPlunger", "StopBlock", "Sear", "TriggerSpring")):
            near[n] = [round(x, 3) for x in q]
out["neighbour_distance_drawn_before_after"] = near
f = HERE / "trigger_gap.json"
j = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
j[sys.argv[2] if len(sys.argv) > 2 else "copy"] = out
f.write_text(json.dumps(j, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({k: (v if k not in ("before", "after") else [{z: q["0.0"] for z, q in v["room_mm"].items()}, v["faults"]]) for k, v in out.items()}, indent=1))
