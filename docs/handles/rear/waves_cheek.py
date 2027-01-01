"""The upper wood's curved face in place (frame B), exact STEP face, no triangles: upright cuts every 2 mm and level cuts. Each cut's bend (1/mm), where it turns over, and how high each bump stands between two turns -> waves_cheek.json. Simulated geometry."""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
sys.argv = ["x"]
import build123d as b
import numpy as np
import shapes as S

out = {"label": "simulated geometry, exact faces, points every 0.1 mm, frame B; bend below 0.01 per mm counts as straight"}
for n in ("HandleCheekLeft",):                                       # the right one is the same surface mirrored (same numbers in the first run)
    p = S.part(n).solids()[0]
    f = max((q for q in p.faces() if q.geom_type == b.GeomType.BSPLINE), key=lambda q: q.area)
    bb = f.bounding_box()
    out[n] = {"face mm2": round(f.area), "box": [round(t, 1) for t in (*bb.min, *bb.max)], "cuts": []}
    for nm, c, pts in [("upright x", x, [(x, z) for z in np.arange(bb.min.Z + .05, bb.max.Z, .1)]) for x in range(-310, -281, 2)] + [("level z", z, [(x, z) for x in np.arange(bb.min.X + .05, bb.max.X, .1)]) for z in (-2, 0, 2, 3, 4)]:
        r = []
        for x, z in pts:
            h = f.find_intersection_points(b.Axis((x, 50, z), (0, -1, 0)))
            if h:
                r.append((x if nm[0] == "l" else z, h[0][0].Y))
        r = np.array(r)
        if len(r) < 20:
            continue
        g = np.arange(r[0, 0], r[-1, 0], .1)
        y = np.convolve(np.interp(g, *r.T), np.ones(3) / 3, "valid"); g = g[1:-1]
        k = np.gradient(np.gradient(y, .1), .1)[2:-2]; k = k / (1 + np.gradient(y, .1)[2:-2] ** 2) ** 1.5; g, y = g[2:-2], y[2:-2]
        sg = np.where(abs(k) < .01, 0, np.sign(k))
        seg, a = [], 0
        for i in range(1, len(sg) + 1):
            if i == len(sg) or sg[i] != sg[a]:
                if sg[a] and i - a > 3:
                    ch = y[a] + (y[i - 1] - y[a]) * np.linspace(0, 1, i - a)
                    seg.append([round(float(g[a]), 1), round(float(g[i - 1]), 1), "out" if sg[a] < 0 else "in", round(float(abs(y[a:i] - ch).max()), 3), round(float(abs(k[a:i]).max()), 3)])
                a = i
        out[n]["cuts"].append({nm: c, "length": round(float(np.ptp(r[:, 0])), 1), "bumps [from, to, which way, height mm, sharpest bend]": seg})
        print(nm, c, out[n]["cuts"][-1]["length"], seg)
json.dump(out, open("docs/handles/rear/waves_cheek.json", "w", encoding="utf-8", newline="\n"), indent=1)
