"""OTHER-EDGES: the two outlines that go soft again, carriage plate (chin) and front spacer (notch), and their room in the stow swing.
    python docs/cad/OTHER-EDGES/edges.py            -> table over radii
Outlines are read from the CAD export's own faces (pick.py), part frame, mm. Swing: tools/pad_room.py's path."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE)]
from tools import pad_room as R  # noqa: E402

TMP = REPO / "scratch/oe"


def outline(part, z):
    """outer outline of the flat cut at height z of a part's STEP"""
    import gmsh
    import pick
    f = TMP / f"{part}.step"
    TMP.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        pick.pick(part, f)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    v = [d for d in o.importShapes(str(f)) if d[0] == 3]
    o.synchronize()
    b = gmsh.model.getBoundingBox(*v[0])
    s = o.addRectangle(b[0] - 5, b[1] - 5, z, b[3] - b[0] + 10, b[4] - b[1] + 10)
    g, _ = o.intersect([(2, s)], v)
    o.synchronize()
    lines = []
    for q in g:
        for _, c in gmsh.model.getBoundary([q], oriented=False):
            lo, hi = gmsh.model.getParametrizationBounds(1, c)
            lines.append(np.array(gmsh.model.getValue(1, c, np.linspace(lo[0], hi[0], 121))).reshape(-1, 3)[:, :2])
    area = sum(o.getMass(*q) for q in g)
    gmsh.finalize()
    loops = []
    while lines:                                                          # chain the curves end to end
        r = lines.pop(0)
        while np.hypot(*(r[-1] - r[0])) > 2e-3:
            d, i, back = min((np.hypot(*(r[-1] - x[e])), i, e) for i, x in enumerate(lines) for e in (0, -1))
            assert d < 2e-3, d
            x = lines.pop(i)
            r = np.vstack([r, (x[::-1] if back else x)[1:]])
        loops.append(shapely.Polygon(r))
    p = max(loops, key=lambda q: q.area)
    p = shapely.Polygon(p.exterior, [q.exterior for q in loops if q is not p])
    assert abs(p.area - area) < 0.05, (p.area, area)
    return p


def corner(p1, d1, p2, d2):
    t = np.linalg.solve(np.c_[d1, -np.asarray(d2)], np.subtract(p2, p1))
    return np.asarray(p1) + t[0] * np.asarray(d1)


def arc(c, r, a0, a1, n=80):
    a = np.linspace(a0, a1, n)
    return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]


# --- carriage plate: chin between the edges B (-17.10, 9.29)-(-23.57, 1.19) and C (-23.34, -0.92)-(-20.64, -6.49), short flat between
CHIN = np.array([[-17.10, 9.29], [-23.57, 1.19], [-23.34, -0.92], [-20.64, -6.49]])


def round_of(X, e, f, r):
    """round r in the corner X between the edges to e and f: centre, the two tangent points, direction into the metal"""
    u, w = (e - X) / np.linalg.norm(e - X), (f - X) / np.linalg.norm(f - X)
    half = math.acos(np.clip(u @ w, -1, 1)) / 2
    m = (u + w) / np.linalg.norm(u + w)
    return X + m * r / math.sin(half), X + u * r / math.tan(half), X + w * r / math.tan(half), m


def chin(plate, r):
    """plate outline with both ends of the short flat rounded r; (outline, [(centre, tangent, tangent)])"""
    a, b, c, d = CHIN
    arcs = []
    for X, e, f in ((b, a, c), (c, b, d)):
        cc, t1, t2, _ = round_of(X, e, f, r)
        plate = plate.difference(shapely.Polygon([X, t1, cc, t2]).difference(shapely.Point(cc).buffer(r, quad_segs=200)).buffer(1e-6))
        arcs.append((cc, t1, t2))
    return plate.buffer(-1e-3).buffer(1e-3), arcs


# --- front spacer: notch between the arc R29.94 (long upper edge) and the straight lower edge
def notch(spacer, r):
    """spacer with its notch's bottom rounded r instead of 1.1: metal added in the corner; (outline, centre)"""
    air = shapely.box(-60, 180, 40, 250).difference(shapely.Polygon(spacer.exterior))           # what is in front of the edge
    air = max(shapely.get_parts(air), key=lambda q: q.area)
    soft = air.buffer(-r, quad_segs=200).buffer(r, quad_segs=200)
    add = air.difference(soft).intersection(shapely.box(-13, 243, -5, 249))
    return spacer.union(add.buffer(1e-6)), add


def frames_of():
    """part (x, y) -> frame B (x, z) for the stowed plate, from its three pins; for the spacer, from its box"""
    P = np.array([[6.11, 0.0], [-12.5, 13.21]])
    rear, tilt = np.array([R._PATH[-1][0], 6.0]), math.radians(R._PATH[-1][1])
    f = rear + [20 * math.cos(tilt) - 11 * math.sin(tilt), 20 * math.sin(tilt) + 11 * math.cos(tilt)]
    p = P
    da = math.atan2(*(f - rear)[::-1]) - math.atan2(*(p[1] - p[0])[::-1])
    c, s = math.cos(da), math.sin(da)

    def plate(q):
        q = np.asarray(q) - p[0]
        return np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c] + rear
    return plate, lambda q: np.c_[np.asarray(q)[:, 1] - 235.89, -np.asarray(q)[:, 0]]


def swing(plate_b, spacer_b, step=0.25):
    """least gap over the stow swing: plate (stowed, frame B) against the spacer"""
    F0 = R.frames(*R._PATH[-1])["carriage"]
    out = []
    for q in [R.on_arc(a) for a in np.arange(40, R.STOWED, step)] + [R._PATH[-1], R.on_arc(104.1)]:
        F = (q[0], 6.0, q[1])
        out.append((shapely.transform(plate_b, lambda p: R.xf(p, F0, F)).distance(spacer_b), *q))
    return min(out)


if __name__ == "__main__":
    plate, spacer = outline("PlateSliderV3", 1.0), outline("FrontSpacer", 1.5)
    pB, sB = frames_of()
    print("plate box B", shapely.transform(plate, pB).bounds, "spacer", shapely.transform(spacer, sB).bounds)
    print("today", swing(shapely.transform(plate, pB), shapely.transform(spacer, sB)))
    slot = shapely.box(-17.85, -0.2, -14.3, 3).intersection(plate.envelope.difference(shapely.Polygon(plate.exterior)))
    ring = shapely.Point(-16.05, 1.18)
    for r in (4, 5, 6, 7):
        n, arcs = chin(plate, r)
        print("chin", r, [[p.round(3).tolist() for p in q] for q in arcs], "off", round(plate.area - n.area, 3), "mm2")
        for rn in (1.1, 4, 5, 6, 7, 8, 10):
            m, add = notch(spacer, rn)
            holes = min(shapely.Point(h).distance(shapely.difference(shapely.box(-25, 236, 0, 250), shapely.Polygon(m.exterior))) - 1.6 for h in ((-18, 246.19), (-1, 245.39)))
            g = swing(shapely.transform(n, pB), shapely.transform(m, sB), 0.5)
            print("   notch", rn, "added", round(add.area, 3), "gap", [round(x, 3) for x in g], "hole wall", round(holes, 3))
