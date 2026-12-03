"""CAD-D1 check: NutV2 Sketch1 as read back from SolidWorks against TRIG-NUT's drawing table (frame B).

  python docs/cad/CAD-D1/check_nut_outline.py <readback.json>
The readback is the list of Sketch1 segments in sketch mm (see nut_readback.json). The head zone (CAD string groove
r2.25 + horn-tip trim, where the table carries the face outline r2.75 that Fillet4 makes) is reported separately.
"""
import json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nut_d1_geometry as G

HEAD = (-184.70, 22.30, -180.40, 28.20)   # B box: diagonal end, groove, horn-tip trim (x0, z0, x1, z1)


def samp(e, n=None, step=0.0005):
    p0, p1 = np.array(e["p0"]), np.array(e["p1"])
    if n is None:
        L = np.linalg.norm(p1 - p0) if e["t"] == "line" else 2 * math.pi * e["R"]
        n = max(int(L / step), 8)
    if e["t"] == "line":
        return p0 + (p1 - p0) * np.linspace(0, 1, n)[:, None]
    c = np.array(e["c"]); R = e["R"]
    a0 = math.atan2(*(p0 - c)[::-1]); a1 = math.atan2(*(p1 - c)[::-1]); sw = a1 - a0
    if e.get("dir", 1) < 0:
        while sw > 1e-12: sw -= 2 * math.pi
    else:
        while sw < -1e-12: sw += 2 * math.pi
    t = np.linspace(a0, a0 + sw, n)
    return np.c_[c[0] + R * np.cos(t), c[1] + R * np.sin(t)]


def to_B(e):
    f = dict(e)
    for k in ("p0", "p1", "c"):
        if k in f:
            f[k] = G.sk2B(f[k]).tolist()
    return f


def chain(segs):
    """order the outline segments into one closed loop; flips segments as needed (lines and arcs)"""
    rest = [dict(s) for s in segs]; out = [rest.pop(0)]
    while rest:
        end = np.array(out[-1]["p1"]); k = None
        for i, s in enumerate(rest):
            if np.linalg.norm(np.array(s["p0"]) - end) < 1e-6: k = i; break
            if np.linalg.norm(np.array(s["p1"]) - end) < 1e-6:
                s["p0"], s["p1"] = s["p1"], s["p0"]; s["dir"] = -s.get("dir", 1); k = i; break
        if k is None:
            raise SystemExit(f"open chain at {end}")
        out.append(rest.pop(k))
    return out


def in_head(p):
    return (HEAD[0] <= p[0] <= HEAD[2]) and (HEAD[1] <= p[1] <= HEAD[3])


def dist(P, Q):
    """distance from each point of P to the dense polyline Q (0.5 um sampling: error < 1e-6 mm)"""
    from scipy.spatial import cKDTree
    return cKDTree(Q).query(P)[0]


def main(path):
    rb = json.load(open(path))
    segs = [s for s in rb if not s.get("cons") and not s.get("circle")]
    bore = [s for s in rb if s.get("circle")]
    loop = chain([to_B(s) for s in segs])
    P = np.vstack([samp(e)[:-1] for e in loop])
    area = 0.5 * abs(np.dot(P[:, 0], np.roll(P[:, 1], -1)) - np.dot(P[:, 1], np.roll(P[:, 0], -1)))
    T = np.vstack([samp({"t": r["type"], "p0": r["start_B"], "p1": r["end_B"], "c": r.get("centre_B"), "R": r.get("R"),
                         "dir": -1 if r.get("sweep_deg", 1) < 0 else 1})[:-1] for r in G.rows()])
    T = np.vstack([T, T[:1]]); Pc = np.vstack([P, P[:1]])
    d1 = dist(P, T); d2 = dist(T, Pc)
    m1 = np.array([not in_head(p) for p in P]); m2 = np.array([not in_head(p) for p in T])
    res = {"segments": len(loop), "area_mm2": round(float(area), 4), "area_table_mm2": 122.3673,
           "hausdorff_outside_head_mm": round(float(max(d1[m1].max(), d2[m2].max())), 5),
           "max_dev_head_mm": round(float(max(d1[~m1].max(), d2[~m2].max())), 4),
           "bore": [{"centre_B": np.round(G.sk2B(b["c"]), 5).tolist(), "D": round(2 * b["R"], 5)} for b in bore]}
    worst = int(np.argmax(np.where(m1, d1, 0)))
    res["worst_point_B"] = np.round(P[worst], 4).tolist()
    return res


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1]), indent=1))
