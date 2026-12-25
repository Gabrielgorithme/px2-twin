"""CAD-RESYNC-LAST: volume of every solid in the assembly STEP (OpenCASCADE through gmsh) against SolidWorks' volumes in
the read, matched on volume and centre; parts of several bodies as the sum of their solids.

    python docs/cad/CAD-RESYNC-LAST/step_volumes.py   -> step_volumes.json
"""
import itertools
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

rec = cs.read_json(REPO / "data/cad_sync/pending/2026-12-25_resynclast.json")
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
gmsh.option.setNumber("Geometry.OCCImportLabels", 0)
gmsh.model.occ.importShapes(str(REPO / rec["step"]["path"]))
sol = [t for d, t in gmsh.model.occ.getEntities(3)]
V = np.array([gmsh.model.occ.getMass(3, t) for t in sol])
C = np.array([gmsh.model.occ.getCenterOfMass(3, t) for t in sol])
want = []
for k, v in rec["parts"].items():
    for i in v["instances"]:
        T = np.array(i["transform"])
        want.append((i["name"], v["volume_mm3"], np.array(v["com_mm"]) @ T[:9].reshape(3, 3) + T[9:]))
out, used = {}, set()
later = []
for name, vol, c in want:  # one solid per instance
    d = np.linalg.norm(C - c, axis=1)
    e = np.where((d < 0.02) & (abs(V / vol - 1) < 1e-3))[0]
    e = [j for j in e if j not in used]
    if e:
        j = min(e, key=lambda q: d[q])
        used.add(j)
        out[name] = dict(sw_mm3=vol, step_mm3=round(float(V[j]), 4), centre_mm=round(float(d[j]), 5), solids=[int(sol[j])])
    else:
        later.append((name, vol, c))
free = [j for j in range(len(sol)) if j not in used]
for name, vol, c in later:  # several solids: the set whose summed volume and centre match
    best = None
    pool = [j for j in free if V[j] < vol * 1.002]
    for n in (1, 2, 3, 4):
        for s in itertools.combinations(pool, n):
            s = list(s)
            tv = V[s].sum()
            if abs(tv / vol - 1) > 5e-3:
                continue
            d = float(np.linalg.norm((V[s, None] * C[s]).sum(0) / tv - c))
            if best is None or d < best[0]:
                best = (d, s, tv)
    if best is None or best[0] > 0.2:
        out[name] = dict(sw_mm3=vol, step_mm3=None, best=None if best is None else [round(best[0], 3), len(best[1])])
        continue
    for j in best[1]:
        free.remove(j)
    out[name] = dict(sw_mm3=vol, step_mm3=round(float(best[2]), 4), centre_mm=round(best[0], 5), solids=[int(sol[j]) for j in best[1]])
for k, v in out.items():
    if v["step_mm3"] is None:
        continue
    v["diff_pct"] = round(float(v["step_mm3"] / v["sw_mm3"] - 1) * 100, 5)
gmsh.finalize()
print("solids left over:", [(int(sol[j]), round(float(V[j]), 2)) for j in free])
Path(__file__).with_name("step_volumes.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(sol), "solids;", len(out), "instances; none near:", {k: v for k, v in out.items() if v["step_mm3"] is None})
ok = {k: v for k, v in out.items() if v["step_mm3"] is not None}
print("within 0.01 %:", sum(abs(v["diff_pct"]) <= 0.01 for v in ok.values()), "of", len(ok))
for d, k in sorted(((abs(v["diff_pct"]), k) for k, v in ok.items()), reverse=True)[:16]:
    print(k, ok[k])
print("largest centre", max((v["centre_mm"], k) for k, v in ok.items()))
