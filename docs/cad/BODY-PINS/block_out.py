"""Can the printed sear stop block come off its steel flat and out of the body with the flat left in place? Out first: Tensioner, bolt hold parts, sear with
its pin and roller, sear spring, pin D with its two spacers. Everything else stays. Rigid slide in the plane of the plates, no turning, 0.1 mm steps.
    python docs/cad/BODY-PINS/block_out.py -> block_out.json"""
import heapq
import sys

import numpy as np
import shapely
from geo import dump, parts
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

OUT = ("Tensioner", "BoltHold", "M2x10", "M2x4", "2x10", "M3x8 Countersunk", "Sear", "M2 Washer", "3x10 Dowel#5", "TriggerPivotPin#2", "StopDowel3x24#2", "Bolt_", "BoltFletch", "LoadPrimary",
       "RiserClamp", "M4x30#6", "M4 Nut#5", "LoadCable", "M4x12")
KEEP_SEAR = "sear-in" in sys.argv
if KEEP_SEAR:
    OUT = tuple(o for o in OUT if o not in ("Sear", "M2 Washer", "TriggerPivotPin#2")) + ("SearSpring#", "SearSpringSpacer")


def cut(tri, y):
    """filled section of a closed triangle mesh at height y, as polygons in (x, z)"""
    d = tri[..., 1] - y
    t, d = tri[(d.min(1) < 0) & (d.max(1) > 0)], d[(d.min(1) < 0) & (d.max(1) > 0)]
    seg = []
    for q, e in zip(t, d):
        p = [q[a] + (q[b] - q[a]) * e[a] / (e[a] - e[b]) for a, b in ((0, 1), (1, 2), (2, 0)) if e[a] * e[b] < 0]
        if len(p) == 2:
            seg.append(LineString([np.round(p[0][[0, 2]], 3), np.round(p[1][[0, 2]], 3)]))
    if not seg:
        return Polygon()
    g = Polygon()
    for f in sorted(polygonize(unary_union(seg)), key=lambda f: -f.area):       # holes: even-odd
        g = g.symmetric_difference(Polygon(f.exterior)) if g.contains(f.representative_point()) and False else g.union(f) if inside(tri, y, f.representative_point()) else g
    return g


def inside(tri, y, p):
    """ray along +z from (p.x, y, p.y): odd number of hits is inside"""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    def s(u, v):
        return (v[:, 0] - u[:, 0]) * (y - u[:, 1]) - (v[:, 1] - u[:, 1]) * (p.x + 1.3e-5 - u[:, 0])
    w0, w1, w2 = s(b, c), s(c, a), s(a, b)
    A = w0 + w1 + w2
    k = ((w0 > 0) == (w1 > 0)) & ((w1 > 0) == (w2 > 0)) & (np.abs(A) > 1e-12)
    z = (w0[k] * a[k, 2] + w1[k] * b[k, 2] + w2[k] * c[k, 2]) / A[k]
    return int((z > p.y).sum()) % 2 == 1


if __name__ == "__main__":
    T = {n: t for n, t in parts().items() if t[..., 0].min() < -170 and t[..., 0].max() > -260}
    blk = T.pop("StopBlock98A#1")
    T = {n: t for n, t in T.items() if not n.startswith(OUT)}
    lay = np.arange(-5.45, 2.6, .5)
    B = [cut(blk, y) for y in lay]
    obs, who = [], []
    for y in lay:
        q = {n: cut(t, y) for n, t in T.items() if t[..., 1].min() < y < t[..., 1].max()}
        q = {n: g for n, g in q.items() if g.area > 0 and g.distance(Polygon(B[0]).buffer(40)) == 0}
        who.append(q)
        obs.append(unary_union(list(q.values())))
        shapely.prepare(obs[-1])
    print("in the way at some height:", sorted({n for q in who for n in q}))
    from shapely.affinity import translate

    def gap(i, j):
        return min(o.distance(translate(b, i / 10, j / 10)) if b.area else 9 for b, o in zip(B, obs))
    print("at rest, gap", gap(0, 0), "overlap", max(o.intersection(b).area for b, o in zip(B, obs)))
    TOUCH = .03                                             # it sits on the flat, so a slide may touch it: overlap up to this depth counts as touching
    Bs = [b.buffer(-TOUCH) for b in B]

    def free(i, j):
        return all(not o.intersects(translate(b, i / 10, j / 10)) for b, o in zip(Bs, obs) if b.area)
    flat = shapely.get_coordinates(cut(parts()["BackerFlatHSS2x4#1"], 0.0).minimum_rotated_rectangle)
    e = max((flat[1] - flat[0], flat[2] - flat[1]), key=lambda v: float(np.hypot(*v)))
    u = e / np.hypot(*e) * -np.sign(e[0])                    # along the flat, toward pin D
    s0 = 0.0
    while s0 < 12 and all(not o.intersects(translate(b, *(u * (s0 + .05)))) for b, o in zip(Bs, obs) if b.area):
        s0 += .05
    hit = [n for q, b in zip(who, Bs) for n, g in q.items() if b.area and g.intersects(translate(b, *(u * (s0 + .05))))]
    print("slides along the flat toward pin D by", round(s0, 2), "along", u.round(3), "then meets", sorted(set(hit)))
    path, key = [], []
    for start in np.arange(s0, 0, -.2):                      # from the far end of that slide, search a free way up
        S0 = u * start
        obsS = [translate(o, *(-S0)) for o in obs]
        for o in obsS:
            shapely.prepare(o)

        def free(i, j):
            return all(not o.intersects(translate(b, i / 10, j / 10)) for b, o in zip(Bs, obsS) if b.area)
        seen, heap, goal = {(0, 0): None}, [(0, 0, (0, 0))], None
        while heap and len(seen) < 60000:
            _, c, p = heapq.heappop(heap)
            if p[1] > 200:
                goal = p
                break
            for di, dj in ((2, 0), (-2, 0), (0, 2), (0, -2), (2, 2), (-2, 2), (2, -2), (-2, -2)):
                q = (p[0] + di, p[1] + dj)
                if q in seen or abs(q[0]) > 300 or q[1] < -100 or not free(*q):
                    continue
                seen[q] = p
                heapq.heappush(heap, (c + 2 + (200 - q[1]), c + 2, q))
        print("  start", round(start, 2), "cells", len(seen), "out" if goal else "shut in", flush=True)
        if goal:
            while goal:
                path.append((S0[0] + goal[0] / 10, S0[1] + goal[1] / 10))
                goal = seen[goal]
            path = [(0., 0.)] + path[::-1]
            key = [path[0]] + [b for a, b, c in zip(path, path[1:], path[2:]) if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9] + path[-1:]
            key = [tuple(round(float(v), 1) for v in k) for k in key]
            print("way out (x, z shifts):", key)
            break
        if len(seen) < 3 and start < 2:
            break
    dump("block_out_sear_in.json" if KEEP_SEAR else "block_out.json", dict(label="simulated on CAD geometry of 27 December, rigid, nominal, mm", left_out=OUT, still_in=sorted({n for q in who for n in q}),
         touching_allowed=TOUCH, comes_out=bool(path), way_out_shift_x_z=key))
