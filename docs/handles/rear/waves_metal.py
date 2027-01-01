"""the right grip half's big curved face, level cuts through the exact STEP face: bend every 2 mm, turns -> waves_metal.json. Simulated geometry."""
import json
import build123d as b
import numpy as np
p = b.import_step("scratch/rear/keep_soft/HandleBoneRight.step").solids()[0]
f = max((q for q in p.faces() if q.geom_type == b.GeomType.BSPLINE), key=lambda q: q.area); bb = f.bounding_box()
out = {"label": "simulated geometry, exact face, points every 0.2 mm", "face mm2": round(f.area), "cuts": []}
for nm, c in [("level z", z) for z in (-5, -8, -11, -15, -20, -26, -34)] + [("upright x", x) for x in (-278, -272, -266, -260, -256)]:
    g = np.arange(bb.min.X + .1, bb.max.X, .2) if nm[0] == "l" else np.arange(-36, bb.max.Z, .2)
    r = np.array([(t, h[0][0].Y) for t in g if (h := f.find_intersection_points(b.Axis((t, -60, c) if nm[0] == "l" else (c, -60, t), (0, 1, 0))))])
    if len(r) < 20:
        continue
    d = np.gradient(r[:, 1], r[:, 0]); k = np.gradient(d, r[:, 0]) / (1 + d ** 2) ** 1.5; k = np.convolve(k, np.ones(5) / 5, "valid")[3:-3]
    e = k[abs(k) > .004]
    out["cuts"].append({nm: c, "from, to": [round(float(r[0, 0]), 1), round(float(r[-1, 0]), 1)], "turns": int((np.diff(np.sign(e)) != 0).sum()), "bend 1/mm every 2 mm": np.round(k[::10], 3).tolist()}); print(out["cuts"][-1])
json.dump(out, open("docs/handles/rear/waves_metal.json", "w", encoding="utf-8", newline="\n"), indent=1)
