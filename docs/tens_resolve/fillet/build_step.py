"""TENSIONER-FILLET-REJUDGE: the Tensioner with Gabriel's Fillet25 (R3.5, 12-21) as a STEP, WITHOUT a SolidWorks
export: the read-only lane on Winder refuses every save, a STEP copy included. So the solid is the audited 12-20
STEP (all other faces unchanged, compare.json) plus the material Fillet25 adds, built from the read-back.

The face is a rolling ball of radius R touching the plate underside (Y -5.1) and riding on the arc where the rear
block's R12 scoop meets its side face (Z +/-10.55): the side face is only a 0..1 mm sliver there, so the ball rides on
its lower edge. For edge point E(t), centre C has Y = -5.1 - R, |C - E| = R, C - E perpendicular to the edge.
It is trimmed by the plate's own rear outline (R2 corner, then the leg's rear plane), as in the CAD.

    python docs/tens_resolve/fillet/build_step.py [out.step]   (part frame, mm)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE = REPO / "docs" / "fe" / "inputs" / "Tensioner_2026-12-20.step"
OUT = REPO / "docs" / "fe" / "inputs" / "Tensioner_2026-12-21.step"
RB = HERE / "readback_2026-12-21.json"
R, R12, X12, YU, ZS = 3.5, 12.0, 31.5, -5.1, 10.55   # Fillet25; scoop radius, scoop axis X; underside; block side


def ball(s, r=R):
    """Edge point E, ball centre C, tangent point T for sin(theta) = s along the scoop edge (+Z side)."""
    c = math.sqrt(1 - s * s)
    e = np.array([X12 - R12 * s, YU - R12 * (1 - c), ZS])
    cy = YU - r
    cx = e[0] - (cy - e[1]) * s / c
    cz = ZS + math.sqrt(r * r - (cx - e[0]) ** 2 - (cy - e[1]) ** 2)
    cc = np.array([cx, cy, cz])
    return e, cc, np.array([cx, YU, cz])


def tool(occ, sgn, r2, leg):
    """Fillet material of one side (+ overlap inside the solid), trimmed to the plate's rear outline."""
    wires = []
    for s in np.linspace(0.02, 0.46, 23):
        e, c, t = ball(s)
        h = (c - e) * [1, 0, 1]                # the section plane holds E, C, T and the Y axis: keep the wire in it
        q = e - 0.5 * h / h[2]
        up = [t + [0, 0.6, 0], np.array([q[0], YU + 0.6, q[2]]), np.array([q[0], e[1] + 0.35, q[2]])]
        p = [occ.addPoint(q[0], q[1], sgn * q[2]) for q in [e, c, t] + up]
        ln = [occ.addCircleArc(p[0], p[1], p[2]), occ.addLine(p[2], p[3]), occ.addLine(p[3], p[4]),
              occ.addLine(p[4], p[5]), occ.addLine(p[5], p[0])]
        wires.append(occ.addWire(ln))
    body = [x for x in occ.addThruSections(wires, makeSolid=True, makeRuled=False) if x[0] == 3]
    # the empty side of the outline: the R2 disc and everything behind it (tangent on the block side and on the leg)
    (cx, cz), n = r2, np.array(leg)            # leg: outward (rearward) unit normal in (X, Z), +Z side
    a = np.array([cx, cz])
    t_leg = a - 2.0 * n                        # tangent point on the leg plane (material is on the -n side)
    d = np.array([-n[1], n[0]])
    d = d if d[1] > 0 else -d                  # along the leg, away from the block
    pts = [a, np.array([cx, cz - 2.0]), np.array([cx - 9, cz - 2.0]), t_leg + 9 * d + 9 * n, t_leg + 9 * d, t_leg]
    ids = [occ.addPoint(q[0], YU - 4, sgn * q[1]) for q in pts]
    loop = occ.addCurveLoop([occ.addLine(ids[i], ids[(i + 1) % len(ids)]) for i in range(len(ids))])
    pr = [x for x in occ.extrude([(2, occ.addPlaneSurface([loop]))], 0, 8, 0) if x[0] == 3]
    cyl = [(3, occ.addCylinder(cx, YU - 4, sgn * cz, 0, 8, 0, 2.0))]
    return occ.cut(body, pr + cyl)[0]


def main(out=OUT):
    rb = json.loads(RB.read_text(encoding="utf-8"))
    f = rb["faces"][44]                        # R2 corner, +Z (Mirror1), read-back
    g = rb["faces"][45]                        # leg rear plane, +Z
    o = np.array(f["origin"]) * 1e3
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        gmsh.option.setNumber("Geometry.ToleranceBoolean", 1e-6)
        base = occ.importShapes(str(BASE))
        v0 = sum(occ.getMass(*b) for b in base)
        nrm = np.array([g["normal"][0], g["normal"][2]])
        print("R2 centre", o[[0, 2]], "leg normal", nrm)
        tl = tool(occ, 1, (o[0], o[2]), nrm)
        m = occ.copy(tl)                       # -Z side by mirror: built directly, OCC refuses its fuse
        occ.mirror(m, 0, 0, 1, 0)
        tl = tl + m
        print("tools", tl, [round(occ.getMass(*x), 4) for x in tl])
        res, _ = occ.fuse(base, tl)
        occ.synchronize()
        v = sum(occ.getMass(*b) for b in res)
        sw = rb["mass"]["volume_mm3"]
        print("solids", len(res), "volume", round(v, 4), "added", round(v - v0, 4), "SolidWorks", round(sw, 4),
              f"{100 * (v / sw - 1):+.5f} %")
        for _, t in gmsh.model.getEntities(2):
            b = occ.getBoundingBox(2, t)
            if b[0] > 25 and b[3] < 32 and b[1] > -7 and abs(b[2]) < 13 and abs(b[5]) < 13 and b[4] < 0.1:
                print("  face", t, gmsh.model.getType(2, t), round(occ.getMass(2, t), 4), np.round(b, 3))
        gmsh.write(str(out))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main(*sys.argv[1:])
