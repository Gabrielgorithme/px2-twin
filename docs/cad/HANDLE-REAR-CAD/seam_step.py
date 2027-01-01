"""step between the side wood's skin and today's upper wood's skin across the seam, every mm along it, frame B. Cuts both at a fixed x, takes each skin's outer half-width right at its edge. simulated, geometry -> seam_step.json"""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
from sheet import scene_of

o = scene_of(sys.argv[1] if len(sys.argv) > 1 else "drawn")
out = {"label": "simulated, geometry (meshes of the saved parts and of his upper woods), mm", "rows": []}
for S, s in (("Left", 1), ("Right", -1)):
    w = next(v for k, v in o.items() if k.startswith("HandleWood" + S))
    c = next(v for k, v in o.items() if k.startswith("HandleCheek" + S))
    g = next((v for k, v in o.items() if k.startswith("HandleSeal")), None)
    for x in np.arange(-294.5, -268, 2.0):
        r = {"side": S, "x": float(x)}
        for n, m, top in (("side wood", w, True), ("upper wood", c, False), ("strip", g, None)):
            if m is None:
                continue
            q = m.slice(normal="x", origin=(x, 0, 0)).points
            q = q[(q[:, 1] * s > 7) & (q[:, 2] > -12) & (q[:, 2] < 6)] if len(q) else q
            if not len(q):
                continue
            if top is None:
                r[n] = [round(float((q[:, 1] * s).max()), 2), None]
                continue
            e = q[:, 2].max() if top else q[:, 2].min()
            near = q[np.abs(q[:, 2] - e) < .15]
            i = near[(near[:, 1] * s).argmax()]
            r[n] = [round(float(i[1] * s), 2), round(float(i[2]), 2)]
        if "side wood" in r and "upper wood" in r:
            r["step"] = round(r["side wood"][0] - r["upper wood"][0], 2)
            out["rows"].append(r)
json.dump(out, open("docs/cad/HANDLE-REAR-CAD/seam_step.json", "w", newline="\n"), indent=1)
for r in out["rows"]:
    print(r)
