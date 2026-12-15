"""PLATE-FIX: PlateSliderV3_M (CAD-CARW shape, FE-COCK's STEP) with its floor-to-head corner rounded to the end mill's
corner radius r, as the real part comes off the mill. Frame B, mm.

The lane face (the plate's inner face, y -8.1) meets the head's walls along a concave chain: two straight edges from
the string window (edges 123, 124 of the STEP, walls normal 0.572/-0.820 and 0.763/-0.646) and the head's R3 end
(edge 32 onward). The head is milled from the inner side down to the lane face, so a corner-radius end mill leaves a
radius r all along that chain. OCC's fillet refuses these edges, so the fillet is built: the section (square r x r
minus the quarter disc, pushed 2 um into the solid) extruded along each straight edge, revolved about the vertical edge
at the 14.9 deg kink between them and about the R3 axis along the head end (to -6 deg, where the floor between the head and the outline is still wider than r), fused on.
Exact edge ends and normals are read from the STEP (rounded values left sliver faces). The window end of the first
section lies in the window wall's plane.

    python docs/fe/platefix/fillet_geom.py <r>   -> docs/fe/inputs/platefix/PlateSliderV3_M_CARW_r<r>.step (never rewritten)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "docs" / "fe" / "inputs" / "PlateSliderV3_M_CARW.step"
OUT_DIR = REPO / "docs" / "fe" / "inputs" / "platefix"
EPS = 0.002
PIPE_TRIHEDRON = "DiscreteTrihedron"
REV_END_DEG = -6.0      # the head-end part stops here (R3 centre angle, frame B x-z): past it the floor between the head and
                        # the plate outline is narrower than r (0.37 mm at the arc's end), and the cut outline trims the round; left sharp


def build(r: float) -> dict:
    import gmsh
    out = OUT_DIR / f"PlateSliderV3_M_CARW_r{str(r).replace('.', 'p')}.step"
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    V = [x for x in occ.importShapes(str(SRC)) if x[0] == 3]
    occ.synchronize()
    v0 = occ.getMass(*V[0])

    def ends(c):
        lo, hi = gmsh.model.getParametrizationBounds(1, c)
        return np.array(gmsh.model.getValue(1, c, [lo[0], hi[0]])).reshape(2, 3)

    def normal(f, p):
        return np.array(gmsh.model.getNormal(f, gmsh.model.getParametrization(2, f, list(p))))

    e123, e124, e32 = ends(123), ends(124), ends(32)
    nf = np.array([0.0, 1.0, 0.0])
    yhat = nf

    def section(a, nw, inner=-EPS):
        nw = nw - nf * (nw @ nf); nw /= np.linalg.norm(nw)
        P1, P2, C = a + r * nf, a + r * nw, a + r * nf + r * nw
        Q1, Q0, Q2 = P1 + inner * nw, a - EPS * nf + inner * nw, P2 - EPS * nf
        p = [occ.addPoint(*q) for q in (P1, P2, C, Q1, Q0, Q2)]
        arc = occ.addCircleArc(p[0], p[2], p[1])
        ls = [occ.addLine(p[1], p[5]), occ.addLine(p[5], p[4]), occ.addLine(p[4], p[3]), occ.addLine(p[3], p[0])]
        return occ.addPlaneSurface([occ.addCurveLoop([arc] + ls)])

    def ang(n):
        return math.atan2(n[2], n[0])

    n43, n44, n_a = normal(43, e123[0]), normal(44, e124[0]), normal(8, e32[0])
    n_a = n_a - nf * (n_a @ nf); n_a /= np.linalg.norm(n_a)
    c = e32[0] - 3.0 * n_a                                   # R3 axis (frame B x, z)
    th0, th1 = ang(n_a), math.radians(REV_END_DEG)
    pe = c + 3.0 * np.array([math.cos(th1), 0.0, math.sin(th1)])
    pe[1] = e32[0][1]
    # one path along the corner: window -> kink -> R3 start -> REV_END_DEG on the R3 arc; one section swept along it
    pts = [occ.addPoint(*q) for q in (e123[0], e123[1], e124[1], pe, c)]
    path = occ.addWire([occ.addLine(pts[0], pts[1]), occ.addLine(pts[1], pts[2]), occ.addCircleArc(pts[2], pts[4], pts[3])])
    s = section(e123[0], n43)
    tools = [x for x in occ.addPipe([(2, s)], path, PIPE_TRIHEDRON) if x[0] == 3]
    d = ang(n44) - ang(n43)
    sweep = th1 - th0
    occ.fuse(V, tools)
    occ.synchronize()
    vs = gmsh.model.getEntities(3)
    vol = sum(occ.getMass(*v) for v in vs)
    small = [t for _, t in gmsh.model.getEntities(2) if occ.getMass(2, t) < 0.01]
    info = dict(r_mm=r, step=str(out.relative_to(REPO)).replace("\\", "/"), n_volumes=len(vs), volume_mm3=round(vol, 4),
                added_mm3=round(vol - v0, 4), small_faces_lt_0p01mm2=len(small), kink_deg=round(math.degrees(d), 2),
                head_end_sweep_deg=round(math.degrees(sweep), 2), r3_axis_B=[round(float(x), 4) for x in c])
    if not out.exists():
        gmsh.write(str(out))
    gmsh.finalize()
    return info


if __name__ == "__main__":
    print(json.dumps(build(float(sys.argv[1]))))
