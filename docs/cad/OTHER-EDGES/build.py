"""OTHER-EDGES: the five changed parts as STEP, in their own part frames, cut from the CAD's STEP files (pick.py).
    python docs/cad/OTHER-EDGES/build.py       -> *_soft.step, build.json (volumes, sizes for his sketches)"""
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(HERE)]
import edges as E  # noqa: E402
import pick  # noqa: E402

CHIN_R, NOTCH_R, WEB_R, BEVEL = 3.0, 2.5, 3.0, 0.5
# right plate's part frame -> frame B, stowed: docs/cad/PLATE-ROUNDS-CAD/recess_fe.py
R_PB, T_PB = np.array([[-0.987496, 0, -0.157643], [0.157643, 0, -0.987496], [0, -1, 0]]), np.array([11.770, -7.165, -25.266])
o = gmsh.model.occ


def start(part):
    f = E.TMP / f"{part}.step"
    E.TMP.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        pick.pick(part, f)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    v = [d for d in o.importShapes(str(f)) if d[0] == 3]
    o.synchronize()
    assert len(v) == 1
    return v, o.getMass(*v[0])


def end(part, v, old, info):
    o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1, gmsh.model.getEntities(3)
    new = o.getMass(*v[0])
    gmsh.write(str(HERE / f"{part}_soft.step"))
    gmsh.finalize()
    print(part, round(old, 2), "->", round(new, 2), info, flush=True)
    return dict(volume_mm3=[round(old, 2), round(new, 2)], **info)


def prism(loop, z0, dz):
    """loop: points, or ("arc", centre) between two points"""
    n = len(loop)
    P = [None if q[0] == "arc" else o.addPoint(q[0], q[1], z0) for q in loop]
    c = []
    for i in range(n):
        if P[i] is None:
            k = o.addPoint(*loop[i][1], z0)
            c.append(o.addCircleArc(P[i - 1], k, P[(i + 1) % n]))
        elif P[(i + 1) % n] is not None:
            c.append(o.addLine(P[i], P[(i + 1) % n]))
    return [d for d in o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(c)]))], 0, 0, dz) if d[0] == 3]


def tangent_line_circle(p, q, side, C, Rc, r):
    """centre of a circle r tangent to the line p-q (on ``side``, a unit normal) and inside the circle C, Rc, nearest q; tangent points"""
    u = (q - p) / np.linalg.norm(q - p)
    b = p + r * side - C
    t = -(b @ u) + np.array([1, -1]) * math.sqrt((b @ u) ** 2 - b @ b + (Rc - r) ** 2)
    c = min((p + r * side + x * u for x in t), key=lambda x: np.linalg.norm(x - q))
    return c, c - r * side, C + (c - C) / np.linalg.norm(c - C) * Rc


def circle(face_bb):
    """centre of a cylinder face found by its box"""
    for _, s in gmsh.model.getEntities(2):
        if gmsh.model.getType(2, s) == "Cylinder" and np.allclose(np.array(gmsh.model.getBoundingBox(2, s))[[0, 1, 3, 4]], face_bb, atol=0.02):
            for _, e in gmsh.model.getBoundary([(2, s)], oriented=False):
                if gmsh.model.getType(1, e) == "Circle":
                    lo, hi = gmsh.model.getParametrizationBounds(1, e)
                    a, b, c = np.array(gmsh.model.getValue(1, e, [lo[0], (lo[0] + hi[0]) / 2, hi[0]])).reshape(-1, 3)[:, :2]
                    m = np.linalg.solve(2 * np.array([b - a, c - a]), [b @ b - a @ a, c @ c - a @ a])
                    return m, float(np.linalg.norm(a - m))
    raise RuntimeError(face_bb)


def chin_tool(near, r, z0, dz, axis=2):
    """What comes off the plate's front corner: its two points rounded r. near: E.CHIN laid on this plate, good to 0.05; the four corners are read from
    its own vertices, so the cut leaves no hair along the edges. axis 2: outline in x, y (part frames); axis 1: in x, z (frame B).
    Returns the tools and [(centre, tangent point, tangent point)] of both rounds."""
    ij = [0, 1] if axis == 2 else [0, 2]
    V = np.array([gmsh.model.getValue(0, t, []) for _, t in gmsh.model.getEntities(0)])[:, ij]
    a, b, c, d = (V[np.linalg.norm(V - q, axis=1).argmin()] for q in near)
    assert max(np.linalg.norm(x - q) for x, q in zip((a, b, c, d), near)) < 0.05
    tools, arcs = [], []
    for X, e, f in ((b, a, c), (c, b, d)):                                # corner, the far ends of its two edges
        cc, t1, t2, m = E.round_of(X, e, f, r)
        n1, n2 = (t1 - cc) / r, (t2 - cc) / r                             # out of the plate
        loop = [t1, cc, t2, t2 + n2, X - 4 * m, t1 + n1]
        p = [o.addPoint(q[0], q[1], z0) if axis == 2 else o.addPoint(q[0], z0, q[1]) for q in loop]
        s = o.addPlaneSurface([o.addCurveLoop([o.addCircleArc(p[0], p[1], p[2])] + [o.addLine(p[i], p[(i + 1) % 6]) for i in (2, 3, 4, 5)])])
        tools += [x for x in o.extrude([(2, s)], *((0, 0, dz) if axis == 2 else (0, dz, 0))) if x[0] == 3]
        arcs.append((cc, t1, t2))
    return tools, arcs


def chin_on_right():
    """E.CHIN on the right plate's part frame, through frame B"""
    B = E.frames_of()[0](E.CHIN)
    return ((np.c_[B[:, 0], np.zeros(4), B[:, 1]] - T_PB) @ R_PB.T)[:, :2]


def plates():
    out = {}
    for part, near in (("PlateSliderV3", E.CHIN), ("PlateSliderV3_M", chin_on_right())):
        v, old = start(part)
        n0 = len(gmsh.model.getEntities(2))
        z = gmsh.model.getBoundingBox(*v[0])[2::3]
        tool, arcs = chin_tool(near, CHIN_R, z[0] - 1, z[1] - z[0] + 2)
        v, _ = o.cut(v, tool)
        o.synchronize()
        assert len(gmsh.model.getEntities(2)) == n0 + 2, "one new face per round"
        out[part] = end(part, v, old, dict(chin_R=CHIN_R, rounds=[dict(centre=c.round(4).tolist(), tangent_points=[p.round(4).tolist(), q.round(4).tolist()]) for c, p, q in arcs]))
    return out


def spacer():
    v, old = start("FrontSpacer")
    z = np.array([gmsh.model.getValue(0, t, [])[2] for _, t in gmsh.model.getEntities(0)])
    z0, z1 = float(z.min()), float(z.max())
    C, Rc = circle([-17.30, 243.41, -9.96, 246.72])
    p, q = np.array([-1.51, 242.29]), np.array([-9.10, 246.62])
    ln = [np.array(gmsh.model.getBoundingBox(2, s)) for _, s in gmsh.model.getEntities(2) if gmsh.model.getType(2, s) == "Plane"]
    bb = next(b for b in ln if np.allclose(b[[0, 1, 3, 4]], [-9.10, 242.29, -1.51, 246.62], atol=0.02))
    p, q = np.array([bb[3], bb[1]]), np.array([bb[0], bb[4]])
    n = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
    n = n if n[1] < 0 else -n                                             # to the open side
    c, tl, ta = tangent_line_circle(p, q, n, C, Rc, NOTCH_R)
    m = c + (NOTCH_R + 1.6) * (0.5 * (tl + ta) - c) / np.linalg.norm(0.5 * (tl + ta) - c)     # a point inside the metal
    v, _ = o.fuse(v, prism([tuple(ta), ("arc", tuple(c)), tuple(tl), tuple(m)], z0, z1 - z0))
    return {"FrontSpacer": end("FrontSpacer", v, old, dict(notch_R=NOTCH_R, centre=c.round(4).tolist(), tangent_points=[ta.round(4).tolist(), tl.round(4).tolist()], upper_arc=[*C.round(3).tolist(), round(Rc, 3)]))}


def trigger(part):
    """web corner R1.05 -> 3 between his R26 front edge and the web's lower edge; his 0.5 x 45 bevel carried on along the back of the shoulder"""
    v, old = start(part)
    z = np.array([gmsh.model.getValue(0, t, [])[2] for _, t in gmsh.model.getEntities(0)])
    z0, z1 = float(z.min()), float(z.max())                               # as stored, so the added metal's faces are one with his
    outer = z1 if part == "TriggerLeft" else z0                           # outer face; the halves meet on the other one
    C, Rc = circle([-1.60, 16.39, 2.00, 26.14])
    web = next(s for _, s in gmsh.model.getEntities(2) if gmsh.model.getType(2, s) == "Plane" and np.allclose(np.array(gmsh.model.getBoundingBox(2, s))[[0, 3]], [4.04, 7.44], atol=0.02))
    P = np.array([gmsh.model.getValue(0, abs(t), []) for _, t in gmsh.model.getBoundary([(2, web)], recursive=True)])[:, :2]
    q, p = P[P[:, 0].argmin()], P[P[:, 0].argmax()]
    n = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
    n = n if n[1] > 0 else -n                                             # to the finger's side
    c, tl, ta = tangent_line_circle(p, q, n, C, Rc, WEB_R)
    e = q + (p - q) / np.linalg.norm(p - q) * 0.05
    loop = [tuple(ta), ("arc", tuple(c)), tuple(tl), tuple(e), (e[0], e[1] - 1.0), (1.0, 14.8)]
    v, _ = o.fuse(v, prism(loop, z0, z1 - z0))
    o.synchronize()
    web_only = o.getMass(*v[0])
    # bevel, a 45 deg cutter's path at two depths: along the shoulder's straight back at the outer face, and on from Chamfer1 at the blade's face
    # (1.5 further in) round his R40 to the inside corner. It stops at the S-step above: nothing near the safety, the stops or the sear changes.
    s = 1 if part == "TriggerLeft" else -1                                # way out of the outer face
    back = next(f for _, f in gmsh.model.getEntities(2) if gmsh.model.getType(2, f) == "Plane" and np.allclose(np.array(gmsh.model.getBoundingBox(2, f))[[0, 1, 3, 4]], [-13.90, 6.45, -10.81, 21.00], atol=0.02))
    P = np.array([gmsh.model.getValue(0, abs(t), []) for _, t in gmsh.model.getBoundary([(2, back)], recursive=True)])
    top = P[np.abs(P[:, 2] - outer) < 1e-3]
    q, p = top[top[:, 1].argmin()][:2], top[top[:, 1].argmax()][:2]
    u = (p - q) / np.linalg.norm(p - q)
    w = np.array([-u[1], u[0]])
    w = w if w[0] < 0 else -w                                             # out of the back
    tri = [o.addPoint(*(q + w * d), outer + s * h) for d, h in ((-BEVEL - .2, .2), (.2, -BEVEL - .2), (.2, .2))]
    f = o.addPlaneSurface([o.addCurveLoop([o.addLine(tri[i], tri[(i + 1) % 3]) for i in range(3)])])
    L = float(np.linalg.norm(p - q)) + 1.0                                # runs out over the step, in the air
    tools = [d for d in o.extrude([(2, f)], *(u * L), 0) if d[0] == 3]
    Cb, Rb = circle([-17.62, 21.51, -14.16, 24.91])                       # hollow arc: the metal is outside the circle
    assert Cb[0] < -17
    lv = outer - s * 1.5
    a0, a1 = (math.atan2(y - Cb[1], x - Cb[0]) % (2 * math.pi) for x, y in ((-14.16, 21.51), (-17.62, 24.91)))
    d = np.array([math.cos(a0), math.sin(a0)])
    tri = [o.addPoint(*(Cb + d * (Rb - e)), lv + s * h) for e, h in ((-BEVEL - .2, .2), (.2, -BEVEL - .2), (.2, .2))]
    f = o.addPlaneSurface([o.addCurveLoop([o.addLine(tri[i], tri[(i + 1) % 3]) for i in range(3)])])
    turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    tools += [x for x in o.revolve([(2, f)], *Cb, 0, 0, 0, 1, turn * 1.2) if x[0] == 3]
    v, _ = o.cut(v, tools)
    o.synchronize()
    if part == "TriggerLeft":
        print("bevel lengths", round(L - 1, 2), round(abs(turn) * Rb, 2), "R", round(Rb, 2))
    info = dict(web_R=WEB_R, centre=c.round(4).tolist(), tangent_points=[ta.round(4).tolist(), tl.round(4).tolist()], bevel=BEVEL, volume_web_only=round(web_only, 2))
    return {part: end(part, v, old, info)}


if __name__ == "__main__":
    r = {**plates(), **spacer(), **trigger("TriggerLeft"), **trigger("TriggerRight")}
    (HERE / "build.json").write_text(json.dumps(r, indent=1) + "\n", newline="\n")
