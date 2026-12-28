"""LIMBCLAMP-ONE: the limb clamp in one piece, drawn on his current clamp (docs/cad/DRYFIRE-GAINS/LimbClamp_s31.step, the same solid as the
25 December export), and what it does to its neighbours. The shape was worked out ahead of this task (scratch/ahead/LIMBCLAMP-ONE/work/lgeom.py).

Part frame of LimbClamp, mm: x along the limb (pocket floor 3, mouth 20), y across the pocket (axle side negative), z along the limb's width.
Below z 10 nothing changes: floor, axle seat, cap's screws, pin hole, the closed end at z -15.00.
Above it: the pocket ends at z 15.10 in a full round R2.55 (R1.5 at the mouth as on the other sides), and an end wall W thick follows it.

    python -m docs.limbclamp_one.clamp        -> clamp_new.step, clamp_new_lower.step, clamp.json"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
NOW = REPO / "docs/cad/DRYFIRE-GAINS/LimbClamp_s31.step"
NOW_LOWER = REPO / "docs/limbclamp_one/LimbClamp_Lower.step"
SPACER = REPO / "docs/limbclamp_one/LimbClampSpacer.step"
R, ZC, RHO = 2.55, 12.55, 2.81e-3      # pocket's half height, centre of its new end round, g/mm3
Y0, Y1 = -5.65, 4.55                   # the clamp's outer faces


def clamp(occ, W=2.0, lower=False, lead=None):
    """lower: his Lower configuration (lower limbs), the same part with x turned round; drawn, because mirrored solids cut badly here.
    lead (x0, radius): the pocket opens from x0 to the mouth on a large radius, all round, in place of the mouth's R1.5."""
    now = [x for x in occ.importShapes(str(NOW_LOWER if lower else NOW)) if x[0] == 3]
    keep, _ = occ.intersect(now, [(3, occ.addBox(-1, -20, -30, 30, 40, 40))])
    X = (lambda x: 20.0 - x) if lower else (lambda x: x)
    sx = -1 if lower else 1
    box = lambda x0, x1, y0, y1, z0, z1: (3, occ.addBox(min(X(x0), X(x1)), y0, z0, x1 - x0, y1 - y0, z1 - z0))  # noqa: E731
    p, line, arc, zt, ro = occ.addPoint, occ.addLine, occ.addCircleArc, ZC + R + W, R + 2.0
    # outside, drawn in y-z: R4.55 on both corners, round the pocket's own end
    a, b, c = p(0, Y0, 10), p(0, Y1, 10), p(0, Y1, zt - ro)
    d, e, f = p(0, Y1 - ro, zt), p(0, Y0 + ro, zt), p(0, Y0, zt - ro)
    loop = [line(a, b), line(b, c), arc(c, p(0, Y1 - ro, zt - ro), d), line(d, e), arc(e, p(0, Y0 + ro, zt - ro), f), line(f, a)]
    end = [x for x in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(loop)]))], 20, 0, 0) if x[0] == 3]
    occ.synchronize()
    # his 0.5 x 45 deg on both outer edges goes on round the new end
    edges, faces = [], []
    for x in (0.0, 20.0):
        face = occ.getEntitiesInBoundingBox(x - 0.01, -9, 9, x + 0.01, 9, 20, 2)[0][1]
        rim = [t for _, t in occ.getEntitiesInBoundingBox(x - 0.01, -9, 9.9, x + 0.01, 9, 20, 1) if occ.getBoundingBox(1, t)[5] - 10 > 0.1]
        edges, faces = edges + rim, faces + [face] * len(rim)
    end = [x for x in occ.chamfer([end[0][1]], edges, faces, [0.5] * len(edges)) if x[0] == 3]

    def mouth(z, s=1):                 # half of the mouth's R1.5 round, from the pocket's middle plane out to side s
        q = [p(X(18.5), 0, z), p(X(18.5), s * R, z), p(X(20), s * (R + 1.5), z), p(X(20.5), s * (R + 1.5), z), p(X(20.5), 0, z)]
        k = [line(q[0], q[1]), arc(q[1], p(X(18.5), s * (R + 1.5), z), q[2]), line(q[2], q[3]), line(q[3], q[4]), line(q[4], q[0])]
        return occ.addPlaneSurface([occ.addCurveLoop(k)])
    tools = [box(3, 21, -R, R, 9, ZC), (3, occ.addCylinder(X(3), 0, ZC, 18 * sx, 0, 0, R))]
    for s in (1, -1):
        tools += [x for x in occ.extrude([(2, mouth(9, s))], 0, 0, ZC - 9) if x[0] == 3]
    tools += [x for x in occ.revolve([(2, mouth(ZC))], 0, 0, ZC, 1, 0, 0, math.pi) if x[0] == 3]
    for t in tools:                    # one at a time: together, one of the mouth's halves was lost
        end, _ = occ.cut(end, [t])
    out, _ = occ.fuse(keep, end)
    if lead:
        x0, rl = lead
        zs = (-12.45, ZC)

        def track(xa, xb, r):              # the pocket's own outline, grown to half height r
            return [box(xa, xb, -r, r, *zs)] + [(3, occ.addCylinder(X(xa), 0, z, (xb - xa) * sx, 0, 0, r)) for z in zs]
        grown = track(18, 20, R + 1.5)
        ring, _ = occ.fuse(grown[:1], grown[1:])
        for t in track(17, 21, R):         # the old round filled up again, the pocket kept open
            ring, _ = occ.cut(ring, [t])
        out, _ = occ.fuse(out, ring)
        xe = 20.5
        de = rl - math.sqrt(rl**2 - (xe - x0) ** 2)

        def flare(z, s):
            q = [p(X(x0), 0, z), p(X(x0), s * R, z), p(X(xe), s * (R + de), z), p(X(xe), 0, z)]
            k = [line(q[0], q[1]), arc(q[1], p(X(x0), s * (R + rl), z), q[2]), line(q[2], q[3]), line(q[3], q[0])]
            return occ.addPlaneSurface([occ.addCurveLoop(k)])
        cuts = [x for s in (1, -1) for x in occ.extrude([(2, flare(zs[0], s))], 0, 0, zs[1] - zs[0]) if x[0] == 3]
        cuts += [x for z, a in zip(zs, (-math.pi, math.pi)) for x in occ.revolve([(2, flare(z, 1))], 0, 0, z, 1, 0, 0, a) if x[0] == 3]
        for t in cuts:
            out, _ = occ.cut(out, [t])
    occ.synchronize()
    return out


def sections(occ, v, lower=False):
    """y range of the metal on five lines across the solid; both hands must read the same."""
    out = {}
    for x, z in ((0.1, 9.9), (0.1, 12.0), (10.0, 12.0), (19.9, 9.9), (19.9, 12.0)):
        s, _ = occ.intersect(occ.copy(v), [(3, occ.addBox((20 - x if lower else x) - 0.005, -20, z, 0.01, 40, 0.02))])
        out[f"x {x} z {z}"] = sorted([round(t, 2) + 0.0 for t in np.array(occ.getBoundingBox(*q))[[1, 4]]] for q in s)
        occ.remove(s, recursive=True)
    return out


def main():
    import gmsh

    W = 2.0
    out = {"label": "geometry from his CAD export", "end_wall_mm": W}
    for name, lower in (("clamp_new", False), ("clamp_new_lower", True)):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        v = clamp(occ, W, lower)
        sec = sections(occ, v, lower)
        occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 30)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
        gmsh.model.mesh.generate(3)      # volume from the mesh: the kernel's own figure moved by 5 mm3 between equal solids
        vol = float(gmsh.model.mesh.getElementQualities(gmsh.model.mesh.getElementsByType(4)[0], "volume").sum())
        hi = float(gmsh.model.mesh.getNodes()[1].reshape(-1, 3)[:, 2].max())
        out[name] = dict(solids=len(v), volume_mm3=round(vol, 1), grams=round(vol * RHO, 2), z_top=round(hi, 2), sections=sec)
        gmsh.write(str(HERE / f"{name}.step"))
        gmsh.finalize()
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    load = lambda f: [x for x in occ.importShapes(str(f)) if x[0] == 3]  # noqa: E731
    vol = lambda v: round(sum(occ.getMass(*x) for x in v if x[0] == 3), 3)  # noqa: E731
    new, now, sp = load(HERE / "clamp_new.step"), load(NOW), load(SPACER)
    occ.rotate(sp, 0, 0, 0, 0, 1, 0, math.pi / 2)
    occ.translate(sp, 10, 0, 17.583)   # its place in A. Cam (cad_sync reference: 18.516 from the clamp's origin to its weight's centre)
    below = lambda v: occ.intersect(occ.copy(v), [(3, occ.addBox(-5, -20, -30, 40, 40, 39.99))])[0]  # noqa: E731
    p, q = below(new), below(now)
    out["change_below_z10_mm3"] = [vol(occ.cut(occ.copy(p), occ.copy(q))[0]), vol(occ.cut(occ.copy(q), occ.copy(p))[0])]
    beyond, _ = occ.cut(occ.copy(new), occ.copy(now) + occ.copy(sp))
    out["new_metal_outside_todays_clamp_and_spacer"] = [dict(mm3=vol([x]), box=[round(t, 2) for t in occ.getBoundingBox(*x)]) for x in beyond if x[0] == 3 and vol([x]) > 0.01]
    # the limb: 30 x 5, edges R2.5, end on the floor, in the middle of the pocket
    c0 = (15.10 - 15.0) / 2
    limb, _ = occ.fuse([(3, occ.addBox(3, -2.5, c0 - 12.5, 40, 5, 25))], [(3, occ.addCylinder(3, 0, c0 + s * 12.5, 40, 0, 0, 2.5)) for s in (-1, 1)])
    occ.synchronize()
    out["limb_in_metal_mm3"] = vol(occ.intersect(occ.copy(limb), occ.copy(new))[0])
    out["limb_floor_area_mm2"] = round(25 * 5 + math.pi * 2.5**2, 1)
    gmsh.finalize()
    (HERE / "clamp.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
