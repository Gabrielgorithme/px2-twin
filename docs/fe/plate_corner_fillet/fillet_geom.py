"""PLATE-CORNER-FILLET step 2: both carriage plates with a floor fillet r on the lane-to-head corner (frame B, mm).

One section (square r x r minus the quarter disc) swept along the CAD chain window -> kink -> R3 arc, as PLATE-FIX's
fillet_geom.py, cut off at the plate's outline line in front of the head (that is how the real cut runs out), fused on.
For r > 1.4 the round also runs on past the head's end plane to the curved window wall (0.05 mm
or less; it changes the r 1.5 peak from 316 to 313 MPa).
The sweep stops at R3 angle END_DEG, where the floor is about 1.0 mm wide: the taper to the arc's end is left
sharp in the FE model only, 4 mm from the peak. The left plate is built from its own STEP (y mirrored section).

    python docs/fe/plate_corner_fillet/fillet_geom.py <R|L> <r>   -> scratch/plate_corner_fillet/<side>_r<r>.step
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
SRC = {"R": REPO / "docs/fe/inputs/PlateSliderV3_M_CARW.step", "L": REPO / "docs/fe/inputs/PlateSliderV3_CARW.step"}
OUT = REPO / "docs/fe/inputs/plate_corner_fillet"
P0, P1, P2 = [3.6171, 10.3752], [4.1828, 10.7698], [6.0448, 12.9690]
O1, O2 = np.array([6.2157, 16.6227]), np.array([9.7561, 11.5467])
END_DEG, EPS = -6.0, 0.002
CB_AXIS = np.array([3.95, 14.79])             # M2.5 counterbore axis, frame B x, z (C 6.00, 24.00)


def step_path(side, r):
    return OUT / f"{side}_r{str(r).replace('.', 'p')}.step"


def build(side: str, r: float) -> dict:
    import gmsh
    s = -1.0 if side == "R" else 1.0
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    V = [x for x in occ.importShapes(str(SRC[side])) if x[0] == 3]
    occ.synchronize()
    v0 = occ.getMass(*V[0])
    # exact end points from the STEP: the vertices nearest the chain's corners on the lane face |y| 8.1
    pts = np.array([gmsh.model.getValue(0, t, []) for _, t in gmsh.model.getEntities(0)])
    def vert(p):
        i = np.linalg.norm(pts - np.array([p[0], s * 8.1, p[1]]), axis=1).argmin()
        assert np.linalg.norm(pts[i] - [p[0], s * 8.1, p[1]]) < 0.02, (p, pts[i])
        return pts[i]
    a, b, c0 = vert(P0), vert(P1), vert(P2)
    pend = vert([6.7168, 15.3801])
    ny = np.array([0.0, -s, 0.0])                                         # out of the lane face, towards the head's side
    m, h = (c0 + pend) / 2, np.linalg.norm(pend - c0) / 2
    u = (pend - c0) / (2 * h); C = m + np.array([-u[2], 0, u[0]]) * math.sqrt(9.0 - h * h)
    th = math.radians(END_DEG)
    pe = C + 3.0 * np.array([math.cos(th), 0, math.sin(th)]); pe[1] = c0[1]
    t = (b - a) / np.linalg.norm(b - a); nw = np.array([t[2], 0, -t[0]])
    Q = [a + r * ny, a + r * nw, a + r * ny + r * nw, a + r * ny - EPS * nw, a - EPS * ny - EPS * nw, a + r * nw - EPS * ny]
    p = [occ.addPoint(*q) for q in Q]
    ls = [occ.addCircleArc(p[0], p[2], p[1]), occ.addLine(p[1], p[5]), occ.addLine(p[5], p[4]), occ.addLine(p[4], p[3]), occ.addLine(p[3], p[0])]
    sec = occ.addPlaneSurface([occ.addCurveLoop(ls)])
    w = [occ.addPoint(*q) for q in (a, b, c0, pe, C)]
    path = occ.addWire([occ.addLine(w[0], w[1]), occ.addLine(w[1], w[2]), occ.addCircleArc(w[2], w[4], w[3])])
    tools = [x for x in occ.addPipe([(2, sec)], path, "DiscreteTrihedron") if x[0] == 3]
    # keep only what stands on the plate: cut beyond the outline line in front of the head
    d = (O2 - O1) / np.linalg.norm(O2 - O1); o = np.array([-d[1], d[0]])     # o points out of the plate
    k = [O1 - 20 * d, O1 + 20 * d, O1 + 20 * d + 20 * o, O1 - 20 * d + 20 * o]
    kp = [occ.addPoint(q[0], -15, q[1]) for q in k]
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(kp[i], kp[(i + 1) % 4]) for i in range(4)])])
    box = [x for x in occ.extrude([(2, f)], 0, 30, 0) if x[0] == 3]
    tools, _ = occ.cut(tools, box)
    ext = []
    if r > 1.4:
        # the straight window edge is 1.25 long; past it the lane runs on behind the head's end plane, and the cutter's round
        # runs on over it to the window wall: the section carried back 1.5 mm, kept only where it stands on the lane face
        occ.synchronize()
        lane = next(f_ for _, f_ in gmsh.model.getEntities(2) if gmsh.model.getType(2, f_) == "Plane" and occ.getMass(2, f_) > 50
                    and abs(occ.getCenterOfMass(2, f_)[1] - s * 8.1) < 1e-3)
        prism = [x for x in occ.extrude([(2, lane)], 0, -s * (r + 1), 0) if x[0] == 3]
        q = [occ.addPoint(*(v)) for v in (a + r * ny, a + r * nw, a + r * ny + r * nw, a)]
        sec2 = occ.addPlaneSurface([occ.addCurveLoop([occ.addCircleArc(q[0], q[2], q[1]), occ.addLine(q[1], q[3]), occ.addLine(q[3], q[0])])])
        bar = [x for x in occ.extrude([(2, sec2)], *(-1.5 * t)) if x[0] == 3]
        ext, _ = occ.intersect(bar, prism)
        ext = [x for x in ext if x[0] == 3 and occ.getMass(*x) > 1e-7]
    ext_v = sum(occ.getMass(*x) for x in ext)
    occ.fuse(V, tools + ext)
    occ.synchronize()
    vs = gmsh.model.getEntities(3)
    occ.remove([(2, sec), (2, f)], recursive=True); occ.synchronize()
    vol = sum(occ.getMass(*x) for x in vs)
    small = [round(occ.getMass(2, t), 5) for _, t in gmsh.model.getEntities(2) if occ.getMass(2, t) < 0.01]
    out = step_path(side, r)
    info = dict(side=side, r_mm=r, step=out.relative_to(REPO).as_posix(), n_volumes=len(vs), volume_mm3=round(vol, 3),
                extension_mm3=round(ext_v, 5), added_mm3=round(vol - v0, 3), added_hand_mm3=round(r * r * (1 - math.pi / 4) * (0.69 + 2.88 + 3.0 * abs(math.atan2(*(c0 - C)[[2, 0]]) - th)), 3), small_faces=small)
    OUT.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        gmsh.write(str(out))
    gmsh.finalize()
    return info


def round_counterbore(r: float, rc: float) -> dict:
    """The right plate with fillet r, its screw counterbore's sharp floor corner (R2.4 at |y| 7.40) rounded to rc."""
    import gmsh
    out = OUT / f"R_r{str(r).replace('.', 'p')}_cb{str(rc).replace('.', 'p')}.step"
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    V = [x for x in occ.importShapes(str(step_path("R", r))) if x[0] == 3]
    occ.synchronize(); v0 = occ.getMass(*V[0])
    e = []
    for _, c in gmsh.model.getEntities(1):
        if gmsh.model.getType(1, c) == "Circle":
            lo, hi = gmsh.model.getParametrizationBounds(1, c)
            P = np.array(gmsh.model.getValue(1, c, list(np.linspace(lo[0], hi[0], 5)))).reshape(-1, 3)
            if np.abs(P[:, 1] + 7.4).max() < 0.01 and np.ptp(P[:, 0]) + np.ptp(P[:, 2]) > 2.0 and abs(np.linalg.norm(P[:, [0, 2]] - CB_AXIS, axis=1) - 2.4).max() < 0.05:
                e.append(c)
    occ.fillet([V[0][1]], e, [rc]); occ.synchronize()
    vs = gmsh.model.getEntities(3); vol = sum(occ.getMass(*x) for x in vs)
    gmsh.write(str(out)); gmsh.finalize()
    return dict(step=out.relative_to(REPO).as_posix(), edges=e, n_volumes=len(vs), added_mm3=round(vol - v0, 4),
                added_hand_mm3=round(rc * rc * (1 - math.pi / 4) * 2 * math.pi * 2.35, 4))


if __name__ == "__main__":
    print(json.dumps(round_counterbore(float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else build(sys.argv[1], float(sys.argv[2]))))
