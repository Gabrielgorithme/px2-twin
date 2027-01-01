"""TENS-TOPO, second route (Gabriel, 1 January 2027): one Fusion study of the whole bar, tips and arms at once. The first study's mount, room and side faces, the tip study's open sleeve, seat and real hole at both knobs.

    python -m docs.tens_topo.room                once (scratch/tens_topo/room.pkl)
    python -m docs.tens_topo.whole.build         -> whole/step/*.step, whole/setup.json
Frame B, mm, N. Loads assumed."""
from __future__ import annotations

import json
import pickle
from contextlib import contextmanager

import gmsh
import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import room as R
from docs.tens_topo import slim as L
from docs.tens_topo import tip as T

HERE = B.HERE / "whole"
S = B.S
SLACK = 0.05                                                     # Fusion refused plugs that touched the mount's holes along a whole cylinder


# The wall the hole needs, from the contact solves (judge.json): 21.1 wide beside the hole read 488 MPa, 24.4 wide and 11 ahead 367. Pulled at the flanks beside the axis (u 0, w +-6.5, z 18.4), little at the nose, next to nothing behind.
# Half outline (along the pull, across it) from the knob's axis: ahead of it the wall of `blend`, which held; behind it drawn in to the sleeve, so that the arm may join as it likes. Only z 13.4 to 19: below, hollows stay free.
# Not used: Gabriel, 1 January: "Make sure to not force shapes at the arm tips so it can grow organically". GIVEN = True brings it back.
GIVEN = False
COLLAR, Z_LOW = [(11.0, 0.0), (10.0, 3.4), (8.0, 6.2), (5.0, 9.1), (2.0, 11.2), (0.0, 12.1), (-2.5, 12.2), (-5.5, 10.4), (-7.8, 7.0), (-8.6, 3.4), (-8.8, 0.0)], T.Z_FLOOR
SWEEP = dict(r0=15.1, r_in=5.0, r_out=9.0, lean=44.0)            # the cable's room behind the knob ends in this hollow, not in an upright wall: that wall gave the sharp ledge Gabriel marked, and our highest stress (fusion/judge.json, z 19.1)


@contextmanager
def hand(h):
    """tip.py draws the left hand; for the right one its axis and pull are mirrored before drawing, so that planes and cylinders stay what they are."""
    old = T.S, T.U, T.W
    if h < 0:
        T.S, T.U, T.W = np.array([S[0], 2 * B.YM - S[1]]), T.U * [1, -1], T.W * [1, -1]
    try:
        yield T.S
    finally:
        T.S, T.U, T.W = old


def collar():
    """The closed outline, one smooth periodic curve, 48 points."""
    from scipy.interpolate import splev, splprep
    q = np.array(COLLAR + [(u, -w) for u, w in COLLAR[-2:0:-1]])
    c = splprep(np.vstack([q, q[:1]]).T, s=0, per=True)[0]
    return np.array(splev(np.linspace(0, 1, 48, endpoint=False), c)).T


def sleeve(occ, h):
    """The open sleeve of the tip study; GIVEN: in a wall shaped by the load, its faces kept apart, so that the same ones can be loaded."""
    with hand(h) as s:
        v = T.sleeve(occ)
        if not GIVEN:
            return v
        p = [occ.addPoint(*(s + u * T.U + w * T.W), Z_LOW) for u, w in collar()]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addBSpline([*p, p[0]], degree=3)])])
        c = [e for e in occ.extrude([(2, f)], 0, 0, 19.0 - Z_LOW) if e[0] == 3]
        c = occ.cut(c, [(3, occ.addCylinder(*s, 8.0, 0, 0, 12.0, T.WALL))])[0]
        gmsh.option.setNumber("Geometry.OCCUnionUnify", 0)
        return occ.fuse(v, c)[0]


def plug(occ, h):
    with hand(h) as s:
        return occ.intersect(T.bore(occ, SLACK), [(3, occ.addCylinder(*s, B.ZB, 0, 0, 10.0, 12.0))])[0]


def cable(occ, xy, h):
    """As in build.py, but over the open hole: there is no post now."""
    g = B.unary_union([s for n, (_, d) in xy.items() if "able" in n for s in d.values()])
    g = B.grow(g, B.MOVING, 0.05).intersection(B.box(B.X0, B.YM, B.X1 + 1, B.YB + 1))
    with hand(h) as s:
        v = B.prism(occ, B.hand(g, h), B.CABLE_Z, B.ZT) + [(3, occ.addCylinder(*s, B.CABLE_Z, 0, 0, B.ZT - B.CABLE_Z, B.EYE))]
        old, L.S = L.S, s
        try:
            v += L.turned(occ, SWEEP["r0"], B.CABLE_Z, B.ZT, SWEEP["r_in"], SWEEP["r_out"], SWEEP["lean"], B.ZT + 1.0)
        finally:
            L.S = old
    return B.inside(occ, B.fuse(occ, v))


def hole(occ, k):
    if k == "cross":
        v = [(3, occ.addCylinder(B.CROSS[0][0], -14, B.CROSS[0][1], 0, 28, 0, B.CROSS[1] - SLACK))]
    else:
        (x, y), r = B.HOLES[k]
        v = [(3, occ.addCylinder(x, y, 9.0, 0, 0, B.ZT - 9.0, r - SLACK))]
    return occ.intersect(v, [(3, occ.addBox(-260, -10.6, 13.5, 60, 21.1, 9.5))])[0]


def bodies():
    xz, xy, _ = pickle.loads((R.OUT / "room.pkl").read_bytes())
    o = {"keep_mount": B.keep_mount, "nogo_frame": B.frame, "nogo_bow_body": lambda c: B.bow_body(c, xz)}
    for n, h in (("left", 1), ("right", -1)):
        o[f"keep_sleeve_{n}"] = lambda c, h=h: sleeve(c, h)
        o[f"nogo_plug_{n}"] = lambda c, h=h: plug(c, h)
        o[f"nogo_cable_{n}"] = lambda c, h=h: cable(c, xy, h)
        o[f"nogo_rear_{n}"] = lambda c, h=h: B.rear(c, xz, xy, h)
    return o | {f"nogo_hole_{k}": (lambda c, k=k: hole(c, k)) for k in (*B.HOLES, "cross")}


def write(name, f):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        v = [e for e in f(occ) if e[0] == 3]
        occ.synchronize()
        occ.remove([e for e in gmsh.model.getEntities(3) if e not in v or occ.getMass(*e) < 1.0], recursive=True)
        occ.synchronize()
        for d in (2, 1, 0):
            up = {abs(t) for e in gmsh.model.getEntities(d + 1) for _, t in gmsh.model.getBoundary([e], oriented=False)}
            occ.remove([(d, t) for _, t in gmsh.model.getEntities(d) if t not in up])
            occ.synchronize()
        p = HERE / f"step/{name}.step"
        gmsh.write(str(p))
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
        o = dict(solids=len(gmsh.model.getEntities(3)), mm3=round(sum(occ.getMass(*e) for e in gmsh.model.getEntities(3)), 1), box=np.round(gmsh.model.getBoundingBox(-1, -1), 2).tolist())
        if name.startswith("keep_sleeve"):
            o["faces"] = [dict(kind=gmsh.model.getType(*e), mm2=round(occ.getMass(*e), 1), centre=np.round(occ.getCenterOfMass(*e), 2).tolist()) for e in gmsh.model.getEntities(2)]
        return o
    finally:
        gmsh.finalize()


def overlaps(names):
    """Every pair of files read back together: mm3 that two bodies share."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ, out = gmsh.model.occ, {}
    try:
        v = {}
        for n in names:
            w = [e for e in occ.importShapes(str(HERE / f"step/{n}.step")) if e[0] == 3]
            occ.affineTransform(w, B.AFFINE)
            v[n] = w
        occ.synchronize()
        bb = {n: np.array([gmsh.model.getBoundingBox(*e) for e in w]) for n, w in v.items()}
        bb = {n: np.r_[q[:, :3].min(0), q[:, 3:].max(0)] for n, q in bb.items()}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if a.startswith("nogo") and b.startswith("nogo") or (np.maximum(bb[a][:3], bb[b][:3]) > np.minimum(bb[a][3:], bb[b][3:])).any():
                    continue                                     # no-go bodies may overlap each other
                c = occ.intersect(v[a], v[b], removeObject=False, removeTool=False)[0]
                m = sum(occ.getMass(*e) for e in c if e[0] == 3)
                if m > 1e-3:
                    out[f"{a} x {b}"] = round(m, 4)
    finally:
        gmsh.finalize()
    return out


def main():
    (HERE / "step").mkdir(parents=True, exist_ok=True)
    out = {}
    for n, f in bodies().items():
        out[n] = write(n, f)
        print(n, {k: v for k, v in out[n].items() if k != "faces"}, flush=True)
    both = {}
    for k, v in T.CASES.items():
        q = T.loads(*v)[0]
        both[k] = {"left": q, "right": {f: [x, -y + 0.0, z] for f, (x, y, z) in q.items()}}
    o = dict(label="loads assumed; frame B, mm, N; both hands; bar's middle y -0.05", hold="keep_mount's flat side faces y 10.5 and y -10.6, fixed in x, y, z",
             load_faces=dict(wall="the bore's wall, D13.02, front half", foot="the sleeve's top, z 19, front half", seat="the screw's 90 degree seat, both halves"),
             load_cases_N=both, shared_mm3=overlaps(list(out)), bodies=out)
    (HERE / "setup.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("shared", o["shared_mm3"])


if __name__ == "__main__":
    main()
