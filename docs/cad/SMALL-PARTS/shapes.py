"""Exact new solids of SMALL-PARTS from the CAD's own (export of 2026-12-25, same files as today by SHA-256): volumes the edit scripts check against.
    python docs/cad/SMALL-PARTS/shapes.py        -> shapes.json, solids/*_new.step      (part frames, mm; from the CAD)"""
import json
import math
import sys
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEAR = ROOT / "docs/cad/SEAR-ROUNDS-CAD/Sear_rounds_2026-12-23.step"
AX = (6.4122, 8.9442)                    # roller axle in the sear part
RW, PAD, FOOT = 4.05, 0.3, 0.75


def load(path):
    gmsh.clear()
    o = gmsh.model.occ
    v = [d for d in o.importShapes(str(path)) if d[0] == 3]
    o.synchronize()
    return o, v


def vol(o, v):
    return round(sum(o.getMass(*d) for d in v if d[0] == 3), 3)


def done(o, v, name):
    o.synchronize()
    v = [d for d in v if d[0] == 3]
    bb = [round(x, 3) for x in gmsh.model.getBoundingBox(-1, -1)]
    gmsh.write(str(HERE / "solids" / (name + "_new.step")))
    return {"new_mm3": vol(o, v), "solids": len(v), "box_mm": bb}


def arm():
    o, v = load(HERE / "solids/BoltHoldArm.step")
    old = vol(o, v)
    fill = [(3, o.addCylinder(-3, 0, -2.2, 0, 0, 3.2, 0.8))]                                # the M2 tap hole, closed up to the plate's top
    top = [(3, o.addBox(-6, -5, 0.8, 3.302, 10, 5)), (3, o.addCylinder(-2.698, -5, 1.9, 0, 10, 0, 1.1))]        # and its R1.1 round
    fill, _ = o.cut(fill, top)
    v, _ = o.fuse(v, fill)
    keep, _ = o.intersect(v, [(3, o.addBox(-3.0, -5, -20, 80, 10, 40))])                    # tail end 5.0 -> 3.0
    return {"old_mm3": old, **done(o, keep, "BoltHoldArm")}


def bracket():
    o, v = load(HERE / "solids/BoltHoldBracket.step")
    old = vol(o, v)
    t = o.addBox(18.0, -2, 0, 6.15, 6, 2.5)
    o.synchronize()
    e = [g[1] for g in gmsh.model.getEntities(1) if abs((b := gmsh.model.getBoundingBox(*g))[0] - 24.15) < 1e-3 and b[5] - b[2] > 2.4]
    tt = o.fillet([t], e, [1.0])
    plug = o.addCylinder(12.147, -7.5, 15.0, 0, 2.5, 0, 1.0)
    v, _ = o.fuse(v, tt + [(3, plug)])
    v, _ = o.cut(v, [(3, o.addCylinder(21.65, 1.0, -1, 0, 0, 5, 1.25))])
    return {"old_mm3": old, **done(o, v, "BoltHoldBracket")}


def bush():
    o, v = load(HERE / "solids/EccentricBush.step")
    old = vol(o, v)
    ring, _ = o.cut([(3, o.addCylinder(0, 0, 0, 7, 0, 0, 3.0))], [(3, o.addCylinder(-1, -0.2, 0, 9, 0, 0, 2.0))])
    o.remove(v, True)
    ring, _ = o.cut(ring, [(3, o.addBox(6.2, -0.6, -4, 2, 1.2, 8))])
    return {"old_mm3": old, **done(o, ring, "EccentricBush")}


def sear():
    o, v = load(SEAR)
    old = vol(o, v)
    out = []
    for d in v:
        b = gmsh.model.getBoundingBox(*d)
        up = b[2] < 1.0                                     # +Y half: part z -0.18 .. 5.25, cheek's inner face at 1.75
        f0, f1 = (1.75, 1.75 + PAD) if up else (8.75, 8.75 - PAD)
        s = 1 if up else -1
        slab = o.addCylinder(*AX, f0 - s * 0.5, 0, 0, s * 1.3, RW)
        col, _ = o.intersect([d], [(3, slab)], removeObject=False)      # what the cheek is there, axle hole and all
        base, _ = o.intersect(o.copy(col), [(3, o.addBox(-20, -20, min(f0, f0 - s * 0.5), 60, 60, 0.5))])
        o.remove(col, True)
        more = []
        for k in range(1, 4):                               # copies of the 0.5 slab, stacked past the round's top
            c = o.copy(base)
            o.translate(c, 0, 0, s * 0.45 * k)
            more += c
        body, _ = o.fuse([d], base + more)
        c = o.addCylinder(*AX, f1, 0, 0, s * (5.25 - 2.05), RW)
        o.synchronize()
        foot = [e[1] for e in gmsh.model.getEntities(1) if abs((q := gmsh.model.getBoundingBox(*e))[2] - f1) < 1e-3 and abs(q[5] - f1) < 1e-3
                and abs(q[3] - q[0] - 2 * RW) < 1e-2]
        tool = o.fillet([c], foot, [FOOT])
        body, _ = o.cut(body, tool)
        out += body
    o.synchronize()
    solids = [d for d in out if d[0] == 3]
    r = {"old_mm3": old, "per_half_mm3": [vol(o, [d]) for d in solids], **done(o, solids, "Sear")}
    return r


if __name__ == "__main__":
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    res = {}
    for f in (arm, bracket, bush, sear):
        res[f.__name__] = f()
        print(f.__name__, res[f.__name__])
    gmsh.finalize()
    res["trigger_pin_hole"] = {"depth_mm": 1.2, "dV_each_mm3": round(-math.pi * (0.55 ** 2 - 0.5 ** 2) * 1.2, 3)}
    (HERE / "shapes.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    sys.exit(0)
