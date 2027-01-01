"""TENS-TOPO-SETUP: the optimiser's bodies as STEP files, frame B, mm: what must stay, the box it may fill, where nothing may go.

    python -m docs.tens_topo.room        first, once
    python -m docs.tens_topo.build       -> step/*.step, bodies.json"""
from __future__ import annotations

import json
import pickle

import gmsh
import numpy as np
from shapely.affinity import scale
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from docs.dryfire.parts import geom as G
from docs.tens_topo import room as R

HERE = G.REPO / "docs/tens_topo"
STEP = HERE / "step"
BAR = G.REPO / "docs/dryfire/knob_b/Tensioner_B.step"
YM = G.Y_SYM
S = np.array([-190.4868, 38.5])                                  # knob's axis, +y hand
X0, X1, YB, ZB, ZT = -250.687, -165.0, 62.0, 9.0, 23.0           # outer box: rear face of the bar, 11 mm past today's nose, 9.6 mm past today's side
CUT, STRIP_X, STRIP_Y = -222.6, -209.5, 3.5                      # the mount as it is behind CUT; in front of it a strip with the bolt holder's two screw holes
RK, RP, ZP, RF = 11.0, 8.3, 22.0, 1.0                            # knob's seat in the arm; the post that stands for knob and screw: radius, top, round at its foot
EYE = 15.0                                                       # 14 mm is what the cable's eye needs to slip over the largest knob's D22 rim
M_TOP = 19.0                                                       # the arm's top face
FIXED, MOVING, CABLE_Z = 0.3, 1.0, 19.0                          # gaps; under the cable today's 0.5 is kept (it sits on the knob and moves with the arm)
BANDS = (9, 13, 14, 16.5, 21, 22, 23)
NOSE = -224.0
HOLES = {"m4_left": ((-241.887, 5.20), 1.65), "m4_right": ((-241.887, -5.30), 1.65), "m3_rear": ((-221.147, YM), 1.25), "m3_front": ((-212.487, YM), 1.25)}
CROSS = ((-226.387, 17.668), 2.05)
AFFINE = G.AFFINE


def prism(occ, poly, a, b, plane="z"):
    """Areas of one plane pushed to a height a..b: XY along z, or XZ along y."""
    out = []
    for p in getattr(poly, "geoms", [poly]):
        if p.area < 0.05:
            continue
        loops = []
        for ring in (p.exterior, *[q for q in p.interiors if box(*q.bounds).area > 0.5]):
            q = np.array(ring.coords)[:-1]
            pts = [occ.addPoint(x, y, a) if plane == "z" else occ.addPoint(x, a, y) for x, y in q]
            loops.append(occ.addCurveLoop([occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]))
        f = occ.addPlaneSurface(loops)
        v = (0, 0, b - a) if plane == "z" else (0, b - a, 0)
        out += [e for e in occ.extrude([(2, f)], *v) if e[0] == 3]
    return out


def fuse(occ, v):
    return v if len(v) < 2 else occ.fuse(v[:1], v[1:])[0]


def grow(g, gap, tol=0.05):
    """gap kept everywhere, few corners: a little more is added first than the simplifying may take away."""
    return g.buffer(gap + 1.5 * tol, quad_segs=6).simplify(tol)


def bar(occ):
    w = [e for e in occ.importShapes(str(BAR)) if e[0] == 3]
    occ.affineTransform(w, AFFINE)
    return w


def keep_mount(occ):
    b = [(3, occ.addBox(-260, -20, 0, CUT + 260, 40, 40)), (3, occ.addBox(CUT - 1, YM - STRIP_Y, 0, STRIP_X - CUT + 1, 2 * STRIP_Y, 40))]
    return occ.intersect(bar(occ), fuse(occ, b))[0]


def keep_knob(occ, h):
    y = YM + h * (S[1] - YM)
    v = [(3, occ.addCylinder(S[0], y, ZB, 0, 0, 10.0, RK)), (3, occ.addCylinder(S[0], y, 18.0, 0, 0, ZP - 18.0, RP))]
    ring = occ.cut([(3, occ.addCylinder(S[0], y, 18.5, 0, 0, 0.5 + RF, RP + RF))], [(3, occ.addTorus(S[0], y, 19.0 + RF, RP + RF, RF))])[0]
    return fuse(occ, v + ring)


def hand(g, h):
    """An outline of the left hand (+y), or the right hand's."""
    return g if h > 0 else scale(g, 1, -1, origin=(0, YM))


def inside(occ, v):
    return occ.intersect(v, [(3, occ.addBox(X0, -YB, ZB, X1 - X0, 2 * YB, ZT - ZB))])[0]


def outer(occ):
    return [(3, occ.addBox(X0, -YB, ZB, X1 - X0, 2 * YB, ZT - ZB))]


def frame(occ):
    return occ.cut([(3, occ.addBox(X0 - 5, -YB - 5, ZB - 5, X1 - X0 + 10, 2 * YB + 10, ZT - ZB + 10))], outer(occ))[0]


def bow_body(occ, xz):
    """Body plates, trigger, sear, nut, pins, carriage: their outline from the side, in layers by how far to the side they reach (trigger parts, each pair of plates, the carriage's pins)."""
    by = {12.5: [(0.0, box(X0, ZB, -227.3, 13.45))]}              # under the mount, between the plates: closed, nothing useful can grow there
    for n, (mo, y, g) in xz.items():
        if n.startswith("PlateArm"):
            continue
        reach = next(r for r in (5.5, 7.5, 10.5, 12.5, 17.5) if y[1] < r + 0.11)
        if n.startswith("M3x8"):                                 # the bolt holder's screw end: run into the plates' block in front of it
            g = g.union(box(g.bounds[0], g.bounds[1], -194, g.bounds[3]))
        by.setdefault(reach, []).append((0.0 if mo else y[0] - FIXED, grow(g, MOVING if mo else FIXED)))
    v, mm3, a, lay = [], 0.0, 0.0, sorted(by)
    for i, reach in enumerate(lay):                              # side by side in y, never overlapping: OpenCASCADE loses a piece when prisms overlap with faces in one plane
        w = reach + (FIXED if reach in (7.5, 10.5, 12.5) else MOVING) + 0.05          # the carriage's plates reach 10.1, 1.0 clear of it by the next layer's own room. 0.05: the bar's middle is at y -0.05
        g = unary_union([q for r in lay[i:] for y0, q in by[r] if y0 < w]).intersection(box(X0, ZB, X1, ZT))
        g = g.union(g.buffer(0.5).buffer(-0.5))                  # slots under 1 mm closed
        g = unary_union([Polygon(q.exterior) for q in getattr(g, "geoms", [g])]).simplify(0.05).intersection(box(X0, ZB, X1, ZT))
        for h in (1, -1) if i else (1,):
            v += prism(occ, g, YM + h * a, YM + h * w, "y") if i else prism(occ, g, YM - w, YM + w, "y")
            mm3 += g.area * (w - a) * (1 if i else 2)
        a = w
    v = fuse(occ, v)
    got = sum(occ.getMass(*e) for e in v)
    assert abs(got / mm3 - 1) < 1e-3, (got, mm3)
    return occ.cut(v, keep_mount(occ))[0]


def rear(occ, xz, xy, h):
    """Side handle, riser and the lever's arm. Behind the handle's nose the whole space outboard of the mount is closed: the pull never goes there.
    It starts at the mount's side face, y 10.5, which the handle touches; round the nose it keeps its gap."""
    lever = unary_union([grow(g, MOVING) for n, (_, _, g) in xz.items() if n.startswith("PlateArm")])
    v = []
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        q = [box(X0 - 1, 10.5, NOSE, YB + 1)]
        q += [grow(g, FIXED, 0.05) for g in [unary_union([s for n, (_, d) in xy.items() if n.startswith("Handle") for z, s in d.items() if a - 0.3 < z < b + 0.3])] if not g.is_empty]
        k = lever.intersection(box(X0, a, X1, b))
        if not k.is_empty:
            q.append(box(X0 - 1, YM + 12.5 - MOVING, k.bounds[2], YM + 16.95 + MOVING))
        g = unary_union(q).intersection(unary_union([box(X0 - 1, 10.5, X1, YB + 1), box(CUT, 9.5, X1, YB + 1)]))
        v += prism(occ, hand(g.simplify(0.05), h), a, b)
    return inside(occ, fuse(occ, v))


def cable(occ, xy, h):
    """The cable's eye with the way it takes over the knob, and the cable itself as it swings with the cam."""
    g = unary_union([s for n, (_, d) in xy.items() if "able" in n for s in d.values()])
    g = grow(g, MOVING, 0.05).intersection(box(X0, YM, X1 + 1, YB + 1))
    v = prism(occ, hand(g, h), CABLE_Z, ZT) + [(3, occ.addCylinder(S[0], YM + h * (S[1] - YM), CABLE_Z, 0, 0, ZT - CABLE_Z, EYE))]
    return occ.cut(inside(occ, fuse(occ, v)), keep_knob(occ, h))[0]


def hole(occ, k):
    """A screw hole of the mount, filled, so that the optimiser leaves it open."""
    if k == "cross":
        v = [(3, occ.addCylinder(CROSS[0][0], -14, CROSS[0][1], 0, 28, 0, CROSS[1]))]
    else:
        (x, y), r = HOLES[k]
        v = [(3, occ.addCylinder(x, y, 9.0, 0, 0, ZT - 9.0, r))]
    return occ.intersect(v, [(3, occ.addBox(-260, -10.6, 13.5, 60, 21.1, 9.5))])[0]


def bodies():
    xz, xy, _ = pickle.loads((R.OUT / "room.pkl").read_bytes())
    o = {"bar_today": bar, "keep_mount": keep_mount, "keep_knob_left": lambda c: keep_knob(c, 1), "keep_knob_right": lambda c: keep_knob(c, -1), "outer_box": outer,
         "nogo_frame": frame, "nogo_bow_body": lambda c: bow_body(c, xz), "nogo_rear_left": lambda c: rear(c, xz, xy, 1), "nogo_rear_right": lambda c: rear(c, xz, xy, -1),
         "nogo_cable_left": lambda c: cable(c, xy, 1), "nogo_cable_right": lambda c: cable(c, xy, -1)}
    return o | {f"nogo_hole_{k}": (lambda c, k=k: hole(c, k)) for k in (*HOLES, "cross")}


def main():
    STEP.mkdir(exist_ok=True)
    out = {}
    for n, f in bodies().items():
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            occ = gmsh.model.occ
            v = [e for e in f(occ) if e[0] == 3]
            occ.synchronize()
            occ.remove([e for e in gmsh.model.getEntities(3) if e not in v], recursive=True)
            occ.synchronize()
            vol = [round(occ.getMass(3, t), 1) for _, t in gmsh.model.getEntities(3)]
            for e in [e for e, q in zip(gmsh.model.getEntities(3), vol) if q < 1.0]:
                occ.remove([e], recursive=True)                  # slivers
            occ.synchronize()
            for d in (2, 1, 0):                                  # construction left-overs, or they end up in the file
                up = {abs(t) for e in gmsh.model.getEntities(d + 1) for _, t in gmsh.model.getBoundary([e], oriented=False)}
                occ.remove([(d, t) for _, t in gmsh.model.getEntities(d) if t not in up])
                occ.synchronize()
            vol = [round(occ.getMass(3, t), 1) for _, t in gmsh.model.getEntities(3)]
            f_ = STEP / f"{n}.step"
            gmsh.write(str(f_))
            f_.write_bytes(f_.read_bytes().replace(b"\r\n", b"\n"))
            out[n] = dict(solids=len(vol), mm3=vol, faces=len(gmsh.model.getEntities(2)), box=np.round(gmsh.model.getBoundingBox(-1, -1), 2).tolist())
        finally:
            gmsh.finalize()
        print(n, out[n], flush=True)
    (HERE / "bodies.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
