"""SCREW-HEADS-CAD: does the hex key reach each of the nine new screws, straight from outside?   run:  python docs/cad/SCREW-HEADS-CAD/keys.py
Mesh set of 1 January (whole bow, drawn, handle folded, within 0.05 mm of the CAD): nothing but the three places changed since, and the screws stay on their axes.
A straight key 60 long, its corners' radius, and the free cylinder round the axis up to 12 mm: rays from 1 mm over the new face outwards, in both ends' surroundings."""
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from docs.screws import heads as H                                          # noqa: E402

P = H.load()
app, owner, keys = H.vtk.vtkAppendPolyData(), [], list(P)
for i, n in enumerate(keys):
    app.AddInputData(H.poly(P[n]))
    owner += [i] * len(P[n].faces)
app.Update()
loc = H.vtk.vtkStaticCellLocator()
loc.SetDataSet(app.GetOutput())
loc.BuildLocator()


def first(a, b, skip):
    ids, pts = H.vtk.vtkIdList(), H.vtk.vtkPoints()
    loc.IntersectWithLine(a, b, 1e-6, pts, ids)
    d = [(np.linalg.norm(np.array(pts.GetPoint(j)) - a), keys[owner[ids.GetId(j)]]) for j in range(ids.GetNumberOfIds())]
    d = [x for x in d if x[1] not in skip]
    return min(d) if d else None


out = {}
for n in keys:
    m = re.match(r"(M4x10|M4x8|M3x25)#", n)
    if not m:
        continue
    a, c, R, t = H.axis(P[n])
    top = c + a * t.max()
    if m[1] == "M3x25" and abs(abs(a[1]) - 1) > 0.01 or m[1] == "M3x25" and np.hypot(top[0] - 10.3, top[2] - 18.0) > 1:
        continue
    u, v = np.linalg.svd(a[None])[2][1:]
    free = None
    for r in (0, 0.75, 1.5, 2, 3, 4, 5, 6, 8, 10, 12):
        h = [first(top + 0.3 * a + r * (np.cos(q) * u + np.sin(q) * v), top + 60 * a + r * (np.cos(q) * u + np.sin(q) * v), {n}) for q in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
        h = [x for x in h if x]
        if h:
            out[n] = {"free radius mm": free, "then": min(h)[1], "at mm": round(float(min(h)[0]), 1)}
            break
        free = r
    else:
        out[n] = {"free radius mm": 12, "then": None}
print(json.dumps(out, indent=1))
