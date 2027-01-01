"""The upper wood's curved face drawn clean: one filled surface on today's own edges (crease, metal, seam), led by 19 points of the calmest surface through today's face that keeps those edges within 0.03 (cheek_fit.py); everything else as it is -> scratch/rear/keep_soft/HandleCheek{Left,Right}.step + .stl and cheek.json. Simulated geometry. His CAD unchanged."""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
sys.argv = ["x"]
import build123d as b
import numpy as np
import shapes as S


def bumps(f, s):
    """upright cuts every 2 mm: turns of the bend, highest bump that bends the other way (mm)"""
    bb, r_ = f.bounding_box(), {}
    for x in range(-310, -281, 2):
        r = np.array([(z, s * h[0][0].Y) for z in np.arange(bb.min.Z + .05, bb.max.Z, .1) if (h := f.find_intersection_points(b.Axis((x, s * 50, z), (0, -s, 0))))])
        if len(r) < 20:
            continue
        g = np.arange(r[0, 0], r[-1, 0], .1); y = np.convolve(np.interp(g, *r.T), np.ones(3) / 3, "valid")
        d = np.gradient(y, .1); k = (np.gradient(d, .1) / (1 + d ** 2) ** 1.5)[2:-2]; y = y[2:-2]
        sg = np.where(abs(k) < .01, 0, np.sign(k)); a, seg = 0, []
        for i in range(1, len(sg) + 1):
            if i == len(sg) or sg[i] != sg[a]:
                if sg[a] and i - a > 3:
                    seg.append((int(sg[a]), round(float(abs(y[a:i] - np.linspace(y[a], y[i - 1], i - a)).max()), 3)))
                a = i
        r_[x] = {"turns": int((np.diff([q[0] for q in seg]) != 0).sum()), "hollow mm": max([q[1] for q in seg if q[0] > 0] or [0])}
    return r_


if __name__ == "__main__":
    out = {"label": "simulated geometry, exact faces"}
    for n in ("HandleCheekLeft", "HandleCheekRight"):
        s = 1 if "Left" in n else -1
        p = S.part(n).solids()[0]
        f = max((q for q in p.faces() if q.geom_type == b.GeomType.BSPLINE), key=lambda q: q.area)
        if s > 0:
            pts = np.load("scratch/rear/cheeklead.npy")                 # from cheek_fit.py
            xs = np.unique(pts[:, 0]); pts = pts[[int(np.argmin(abs(xs - q[0]))) % 2 == 0 for q in pts]]
            print("lead points", len(pts))
        g = b.Face.make_surface(list(f.outer_wire().edges()), [(x, y if s > 0 else -.1 - y, z) for x, y, z in pts])
        sh = b.Shell([q for q in p.faces() if not q.is_same(f)] + [g])
        t = b.Solid(sh)
        print(n, "valid", t.is_valid, "mm3", round(p.volume, 1), "->", round(t.volume, 1), "faces", len(t.faces()))
        out[n] = {"mm3 before, after": [round(p.volume, 1), round(t.volume, 1)], "valid": t.is_valid, "before": bumps(f, s), "after": bumps(g, s)}
        for k in ("before", "after"):
            print("  ", k, out[n][k])
        b.export_step(t, f"scratch/rear/keep_soft/{n}.step")
    json.dump(out, open("docs/handles/rear/cheek.json", "w", encoding="utf-8", newline="\n"), indent=1)
