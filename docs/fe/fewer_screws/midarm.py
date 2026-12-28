"""FEWER-SCREWS: the lever's middle arm with one tie screw (rear) against two: how far the halves open, what the screw carries, stress.

    python -m docs.fe.fewer_screws.midarm <one|two>:<cock|side|snap|snapfree>[:h] ...     -> midarm_results.json
    python -m docs.fe.fewer_screws.midarm one+1.0:snap:2.8:0.5 ...                -> neck.json (EAR-AND-NECK: neck this much thicker on its back, mesh at the neck)
Frame: the left half's part axes (z 5.5 = the plane between the halves). Shapes: docs/cad/TRIGGER-TOUCH/new_PlateMidarmV2.step, the next CAD
shape; the right half is the left one mirrored, with the screws' clear holes and head recesses; rear screw at its final place (-17.5, 17.85).
- halves: two bodies that touch (friction 0.1) and can part; a tie screw = the head's seat and the thread move together, no tightening counted
  (the worst case for opening); rear eye held round its bore; no help from the two pins against opening (cock, side);
- cock: 644 N pull (rear stop, per lever); side: the same with 25 N sideways on one half's crank end, inwards, as the lever's arm pushes it (LEVER-RING: at 120 N sideways on the grip the
  eye is bent by 11 N per half); snap: 2708 N push when the lever snaps back (upper bound, TOY-STOP), the crank ends held sideways by the lever's arms;
  snapfree: 1670 N, the same push with the body free to jump (LEVER-LAND).
- +w or +w+r: his R25 along the neck's back (D19@Sketch1) grows by w about the same centre, the R40 beside it (D5@Sketch1) becomes r and stays tangent; pocket and trigger side untouched.
- half rows are read by read_neck: neck_MPa is the very highest point; half_mm_off_it_MPa the highest more than 0.5 mm from it.
- pin...: the eye turns on its pin (held radially), as it does; without it the bore is clamped, which takes load off the neck (FEWER-SCREWS' runs).
- half: one half on the mirror plane, eye on its pin, the crank's push along the line between the pins; linear, to compare shapes (as docs/cad/TRIGGER-TOUCH/arm_fe.py).
Linear metal, one mesh density unless the neck's size is given. Loads simulated, friction assumed.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from tools import fe

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT, NECK = HERE / "midarm_results.json", HERE / "neck.json"
SRC = ROOT / "docs/cad/TRIGGER-TOUCH"
WHERE = "winder"                                             # 4.4 GB with the fine neck: too much for the shared PC
MID, EYE, CRANK, REAR, FRONT = 5.5, (-54.916, 3.4556), (70.4313, -0.1777), (-17.5, 17.85), (37.0705, 4.2221)


C25, C11, R25, R40, R11 = (-37.7759, -8.6776), (-4.133, 26.929), 25.0, 40.0, 11.0      # his Sketch1, part x, y (docs/cad/CAD-03_midarm_reads/sketch1_pre.json)
EYE_R = 4.75
# mesh at the neck, x, y, z, ball radius, times hn: along the R1.0 round at the scallop's foot (as docs/cad/TRIGGER-TOUCH/arm_fe.py), the R1.5 corner nearer the eye, round them
NECK_MESH = [(-40.0, 8.1, 0.2, 1.5, 1), (-38.5, 8.9, 0.2, 1.5, 1), (-36.4, 9.8, 0.2, 1.5, 1), (-41.0, 8.3, 0.0, 2.5, 1.7), (-41.0, 8.3, 3.0, 2.5, 1.7), (-43.2, 6.2, 3.5, 1.8, 1.7),
             (-43.2, 6.2, 5.0, 1.8, 1.7), (-39.5, 9.5, 0.5, 5.0, 3.3), (-39.5, 9.5, 4.0, 5.0, 3.3), (-33.0, 11.0, 2.0, 4.0, 4)]

PEAK = (-38.8, 7.94, 0.0)                                    # the neck's highest stress, today and thicker: a last small ball there checks that it settles


def back(w, r40=R40):
    """The arm's back edge from the eye to the elbow with R25 + w and the elbow side's R40 as r40: (point on the eye's round, R25|R40 joint, R40|R11 joint, centre of the R40)."""
    a, b, d = R25 + w + r40, r40 + R11, math.dist(C25, C11)
    t = (a * a - b * b + d * d) / (2 * d)
    e = ((C11[0] - C25[0]) / d, (C11[1] - C25[1]) / d)
    q = math.sqrt(a * a - t * t)
    c = (C25[0] + t * e[0] - q * e[1], C25[1] + t * e[1] + q * e[0])
    r, d = R25 + w, math.dist(C25, EYE)
    t = (r * r - EYE_R ** 2 + d * d) / (2 * d)
    e, q = ((EYE[0] - C25[0]) / d, (EYE[1] - C25[1]) / d), math.sqrt(r * r - t * t)
    s = (C25[0] + t * e[0] + q * e[1], C25[1] + t * e[1] - q * e[0])
    on = lambda c1, r1, c2, r2: tuple((c1[i] * r2 + c2[i] * r1) / (r1 + r2) for i in (0, 1))  # noqa: E731
    return s, on(C25, r, c, r40), on(c, r40, C11, R11), c


def thicker(gmsh, a, w, r40=R40):
    """The left half with the back edge moved out by w. The stretch over the full plate is cut out and put back with its outer round (0.5, growing to 5 at the elbow)."""
    o = gmsh.model.occ
    s, j, k, c = back(w, r40)
    pt = lambda p, z: o.addPoint(p[0], p[1], z)  # noqa: E731
    at = lambda x: (x, C25[1] + math.sqrt((R25 + w) ** 2 - (x - C25[0]) ** 2))  # noqa: E731

    def solid(pts, arcs, z0, z1):
        p = [pt(q, z0) for q in pts]
        e = [o.addCircleArc(p[i], pt(arcs[i], z0), p[(i + 1) % len(p)]) if i in arcs else o.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
        return [q for q in o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(e)]))], 0, 0, z1 - z0) if q[0] == 3]

    x0 = -44.5
    inner = [(-12.4, 29.5), (-14.5, 23.0), (-24.0, 17.6), (-32.0, 14.2), (-39.0, 13.2), (x0, 12.5)]
    body = solid([at(x0), j, k, *inner], {0: C25, 1: c}, -0.95, MID)
    o.synchronize()
    edge = lambda p, q: next(t for _, t in gmsh.model.getEntities(1) if t in own and ends(t) in ({p, q},))  # noqa: E731
    rnd = lambda v: tuple(round(float(u), 3) for u in v)  # noqa: E731
    own = {abs(t) for _, f in gmsh.model.getBoundary(body, oriented=False) for _, t in gmsh.model.getBoundary([(2, f)], oriented=False)}
    ends = lambda t: {rnd(gmsh.model.getValue(0, v, [])) for _, v in gmsh.model.getBoundary([(1, t)], oriented=False)}  # noqa: E731
    e1, e2 = edge(rnd((*at(x0), -0.95)), rnd((*j, -0.95))), edge(rnd((*j, -0.95)), rnd((*k, -0.95)))
    first = min(gmsh.model.getBoundary([(1, e2)], oriented=False), key=lambda v: gmsh.model.getValue(0, v[1], [])[0])
    ordered = gmsh.model.getBoundary([(1, e2)], oriented=True)[0] == first
    big = 4.95 if r40 == R40 else 3.5 if r40 < 75 else 2.0                             # a flatter back leaves the solid cut less room at the elbow: a little more metal there, 25 mm from the neck
    body = o.fillet([body[0][1]], [e1, e2], [0.5, 0.5, *((0.5, big) if ordered else (big, 0.5))])
    room = solid([(x0, 20.0), (-30.0, 24.0), (k[0], k[1] + 1.5), k, *inner], {}, -2.0, 7.0)
    a, _ = o.cut(a, room)
    lug = solid([s, at(x0), (x0, at(x0)[1] - w - 0.6), (-52.0, 11.0 - 0.6), (-55.0, 7.4)], {0: C25}, 3.0, MID)
    a, _ = o.fuse(a, body + lug)
    o.synchronize()
    return a


def build(gmsh, front=True, w=0.0, r40=R40, half=False):
    o = gmsh.model.occ
    zc = lambda p, z0, z1, r: (3, o.addCylinder(p[0], p[1], z0, 0, 0, z1 - z0, r))  # noqa: E731
    a = o.importShapes(str(SRC / "new_PlateMidarmV2.step"))
    fill = [zc(REAR, -0.95, MID, 1.3)] + ([] if front else [zc(FRONT, -0.95, MID, 1.3)])          # no front screw: its holes are simply not there
    a, _ = o.fuse(a, fill)
    if w:
        a = thicker(gmsh, a, w, r40)
    if half:
        a, _ = o.cut(a, [zc(REAR, -3, 9, 1.25)])
        o.synchronize()
        return
    b = o.copy(a)
    o.affineTransform(b, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 2 * MID])
    a, _ = o.cut(a, [zc(REAR, -3, 9, 1.25)])
    b, _ = o.cut(b, [q for p in ((REAR, FRONT) if front else (REAR,)) for q in (zc(p, 4, 14, 1.55), zc(p, MID + 3.45, 14, 3.1))])
    o.synchronize()


def case(n, load, h=2.2, hn=0.0, hp=0.0):
    n, w, r40 = (n.split("+") + ["0", "40"])[:3] if n.count("+") != 1 else (*n.split("+"), "40")
    w, r40 = float(w), float(r40)
    pin, half = n.startswith("pin"), n == "half"
    n = n[3:] if pin else n
    args = {"front": n == "two"} | ({"half": True} if half else {}) | ({"w": w} if w else {}) | ({"r40": r40} if r40 != R40 else {})
    ax = [0, 0, 1]
    L = np.array([CRANK[0] - EYE[0], CRANK[1] - EYE[1], 0.0])
    d = L / np.linalg.norm(L)
    nb = (0,) if half else (0, 1)
    F = {"cock": 644.0, "side": 644.0, "snap": -2708.0, "snapfree": -1670.0}[load] / 2 * d
    bore = lambda b: fe.cyl([*CRANK, 0], ax, 1.55, tol=0.14, body=b)  # noqa: E731
    loads = [fe.bearing(bore(b), F.tolist()) for b in nb]
    if load == "side":
        loads.append(fe.force(bore(0), [0, 0, 25.0]))                # the lever's arm pushes from outside, on one half only
    ties = []
    for p in () if half else (REAR, FRONT)[: 2 if n == "two" else 1]:
        ring = {"box": [[p[0] - 2.75, p[1] - 2.75, MID + 3.44], [p[0] + 2.75, p[1] + 2.75, MID + 3.46]], "body": 1, "centroid": True}
        ties.append(fe.tie(ring, fe.cyl([*p, 0], ax, 1.25, tol=0.12, body=0, centroid=True, box=[[p[0] - 2, p[1] - 2, -1], [p[0] + 2, p[1] + 2, 3.0]])))
    hold = [fe.fix(fe.cyl([*EYE, 0], ax, 2.55, tol=0.2, body=b), *(("xz",) if pin or half else ("xyz",)), **({"cyl": [[*EYE, 0], ax]} if pin or half else {})) for b in nb]
    if half:
        hold = [fe.fix(fe.cyl([*EYE, 0], ax, 2.55, tol=0.2, body=0), "x", cyl=[[*EYE, 0], ax]), fe.fix(fe.plane("z", MID, tol=0.01), "z"), fe.fix(bore(0), "y")]
    elif load.startswith("snap"):                                          # the lever's two arms stand 0.1 beside the halves at the crank and keep them there
        hold += [fe.fix(bore(b), "yz" if pin else "z") for b in nb]
    tag = (f"w{w:g}" + (f"r{r40:g}" if r40 != R40 else "")).replace(".", "p") if w else ""
    return dict(name=f"FS_midarm_{'pin' if pin else ''}{n}{tag}_{load}", geometry={"py": "docs.fe.fewer_screws.midarm:build", "args": args, "cache_tag": "v1"},
                material="7075-T6", allowable=460.0, h=h, curvature=8, converge=False, high_order_optimize=0, straighten_bad=True, second_order_linear=True,
                nlgeom=False, fix=hold, loads=loads, ties=ties,
                contacts=[] if half else [fe.contact(fe.plane("z", MID, tol=0.01, body=0), fe.plane("z", MID, tol=0.01, body=1), 0.1, 5e4)],
                refine=[dict(at=[*REAR, 7.0], r=4.0, h=0.9), dict(at=[*CRANK, MID], r=4.0, h=1.0)]
                + ([dict(at=[x, y, abs(m - z)], r=q, h=k * hn) for m in ((0.0,) if half else (0.0, 2 * MID)) for x, y, z, q, k in NECK_MESH] if hn else [])
                + ([dict(at=[*PEAK], r=0.6, h=hp)] if hp else []))


def read_neck(out, a, r, X, vm, n):
    """The neck's highest stress and the arm's highest away from the two pins, written into neck.json."""
    far = lambda p, q: np.hypot(X[n, 0] - p[0], X[n, 1] - p[1]) > q  # noqa: E731
    n = n[far(EYE, 6.0) & far(CRANK, 4.0)]
    near = n[np.hypot(X[n, 0] + 38.8, X[n, 1] - 8.0) < 12]
    i, k = near[np.argmax(vm[near])], n[np.argmax(vm[n])]
    off = near[np.linalg.norm(X[near] - X[i], axis=1) > 0.5]
    out[a] = dict(key=r["key"], label="simulated", nodes=int(len(X)), neck_MPa=round(float(vm[i]), 1), neck_at=X[i].round(2).tolist(), neck_u=round(float(vm[i] / 460), 3),
                  half_mm_off_it_MPa=round(float(vm[off].max()), 1), arm_MPa=round(float(vm[k]), 1), arm_at=X[k].round(2).tolist())
    NECK.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(a, out[a], flush=True)


def main(args):
    for a in args:
        q = a.split(":")
        path = NECK if len(q) > 3 or "+" in a or q[1] == "snapfree" or q[0].startswith(("half", "pin")) else OUT
        c = case(q[0], q[1], *(float(v) for v in q[2:]))
        r = fe.solve(c, where="local" if q[0].startswith("half") else WHERE, quiet=True, timeout_s=3000)
        out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        f = r.fields()
        X, U, vm, T, b = f["nodes"], f["disp"], f["vm"], f["tets"], f["body"]
        if q[0].startswith("half"):
            read_neck(out, a, r, X, vm, np.unique(T))
            continue
        na, nb = (np.unique(T[b == i]) for i in (0, 1))
        pa, pb = (n[np.abs(X[n, 2] - MID) < 0.01] for n in (na, nb))
        from scipy.spatial import cKDTree
        t = cKDTree(X[pb, :2])
        dist, j = t.query(X[pa, :2])
        k = dist < 1.0
        gap = (U[pb[j[k]], 2] - U[pa[k], 2])
        P = X[pa[k]]
        i = int(np.argmax(gap))
        away = lambda n: (np.hypot(X[n, 0] - EYE[0], X[n, 1] - EYE[1]) > 3.5) & (np.hypot(X[n, 0] - CRANK[0], X[n, 1] - CRANK[1]) > 2.6)  # noqa: E731
        n = np.r_[na, nb]
        m = n[away(n)]
        w = m[np.argmax(vm[m])]
        near = lambda p: round(float(gap[np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) < 6].max()), 4)  # noqa: E731
        out[a] = dict(key=r["key"], label="simulated, one density", nodes=int(len(X)), opens_mm=round(float(gap[i]), 4), opens_at=P[i, :2].round(1).tolist(),
                      opens_at_front_place_mm=near(FRONT), opens_at_crank_mm=near(CRANK), crank_moves_sideways_mm=round(float(U[n[np.hypot(X[n, 0] - CRANK[0], X[n, 1] - CRANK[1]) < 2.0], 2].mean()), 3),
                      stress_away_from_pins_MPa=round(float(vm[w]), 1), at=X[w].round(1).tolist(), u=round(float(vm[w] / 460), 2), warnings=r["warnings"][:3])
        if path == NECK:
            row = out.pop(a)
            read_neck(out, a, r, X, vm, n)
            out[a] = row | out[a]
        path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, out[a], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
