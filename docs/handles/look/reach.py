"""HANDLE-LOOK: surface of the bow piece that none of the three set-ups sees in a straight line (rear +x, sides +y and -y; part axes; cutter size left out) -> reach.json. simulated.
Same test as docs/handles/fold/easy_mill/check.py. Run: python docs/handles/look/reach.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs/handles/fold/easy_mill"))
import check  # noqa: E402

out = {"label": "simulated, geometry"}
for t in ("old", "new"):
    a, m, h = check.hidden(ROOT / f"scratch/look/bow_{t}.stl", [(1, 0, 0), (0, 1, 0), (0, -1, 0)])
    n, s = m.face_normals[h], m.area_faces[h]
    flat = (n[:, 0] < -0.99) & (m.triangles_center[h][:, 0] < 0.05)
    out[t] = {"unseen mm2": a, "of it the bow face, sawn or milled square as stock": round(float(s[flat].sum()), 1), "rest mm2": round(float(s[~flat].sum()), 1),
              "where the rest is (x y z, mm2)": [[*np.round(c, 1).tolist(), round(float(q), 2)] for c, q in sorted(zip(m.triangles_center[h][~flat], s[~flat]), key=lambda t: -t[1])[:8]]}
    print(t, json.dumps(out[t]), flush=True)
(HERE / "reach.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
