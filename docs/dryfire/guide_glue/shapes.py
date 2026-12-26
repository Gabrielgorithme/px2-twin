"""GUIDE-GLUE: MidPlateV2 with its two lug pockets closed at the top, and the bolt guide whose lugs fit them (frame B, mm). For gmsh, through tools/fe.

    python -m docs.dryfire.guide_glue.shapes        volumes, contact flats and gaps of today's and the new shape -> shapes.json

Starts from his CAD's solids (GUIDE-HOLD's mid.brep and guide.brep, out of the export behind px2_2026-12-25). Nothing here touches his CAD."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
BREP = Path(os.environ.get("PX2_GH_BREP", "C:/PX2work/wt2/w5/scratch/gh"))
TILT = 0.003043  # the guide's underside climbs this much per mm forward
LUGS = {"rear": (-168.628, -160.628), "front": (-37.200, -29.200)}  # today -165.578 and -34.150 ahead
DEEPER = 0.5  # the whole underside, lugs with it, and the pockets' floors
LUG_TOP, ROOF = 22.00, 22.05  # today 23.0 and open
SIDE = 0.05  # gap along the bow at each end of a lug, as today
FRONT_GAP = 1.5  # and at the front lug, which carries but does not place the guide: room for its rounds
RC = 0.6  # corner reliefs: a 1.2 mm cutter
R_LUG = 2.0  # round from the front lug's ends into the bar's side, instead of a relief cut into the bar where it bends most: a 4 mm cutter
LUG_Y, POCKET_Y, FACE_Y, BAR_Y = 4.4, 4.6, 3.5, 3.4  # lug and pocket today 3.9 and 4.1: 0.9 mm of the lug lies over the plate instead of 0.4


def z_under(x: float) -> float:
    return 20.384 + TILT * (x + 172.14)


def _prism(occ, pts, y0, y1):
    q = [occ.addPoint(x, y0, z) for x, z in pts]
    s = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(q[i], q[(i + 1) % len(q)]) for i in range(len(q))])])
    return next(v for v in occ.extrude([(2, s)], 0, y1 - y0, 0) if v[0] == 3)


def mid(gmsh, new: bool = True, deeper: float = DEEPER, roof: float = ROOF, r: float = RC) -> None:
    occ = gmsh.model.occ
    v = occ.importShapes(str(BREP / "mid.brep"))
    if not new:
        return
    fill = [occ.addBox(a, FACE_Y, 20.0, b - a, 4.6 - FACE_Y, 3.0) for a, b in ((-169.3, -164.9), (-37.9, -33.5))]
    v, _ = occ.fuse(v, [(3, q) for q in fill])
    cut = []
    for n, (a, b) in LUGS.items():
        gap = SIDE if n == "rear" else FRONT_GAP
        a, b = a - gap, b + gap
        za, zb = z_under(a) - deeper, z_under(b) - deeper
        cut.append(_prism(occ, [(a, za), (b, zb), (b, roof), (a, roof)], 3.0, POCKET_Y))
        k = r / math.sqrt(2)
        cut += [(3, occ.addCylinder(x, 3.0, z, 0, POCKET_Y - 3.0, 0, r)) for x, z in ((a + k, za + k), (b - k, zb + k), (b - k, roof - k), (a + k, roof - k))]
    occ.cut(v, cut)


def guide(gmsh, new: bool = True, deeper: float = DEEPER, lug_top: float = LUG_TOP) -> None:
    occ = gmsh.model.occ
    v = occ.importShapes(str(BREP / "guide.brep"))
    if not new:
        return
    add = []
    for s in (1, -1):  # today's lugs off, today's reliefs filled
        off = [occ.addBox(a, min(s * BAR_Y, s * 6.0), 19, b - a, 6.0 - BAR_Y, 5) for a, b in ((-169.5, -164.5), (-38, -33))]
        v, _ = occ.cut(v, [(3, q) for q in off])
        for x0, x1, zt in ((-170.0, -168.4, 23.36), (-165.7, -164.3, 23.36), (-38.5, -37.0, 23.64), (-34.3, -32.9, 23.64)):
            add.append(_prism(occ, [(x0, z_under(x0)), (x1, z_under(x1)), (x1, zt), (x0, zt)], *sorted((s * 2.6, s * BAR_Y))))
    x0, x1 = -170.4, -13.0
    add.append(_prism(occ, [(x0, z_under(x0) - deeper), (x1, z_under(x1) - deeper), (x1, z_under(x1) + 0.2), (x0, z_under(x0) + 0.2)], -BAR_Y, BAR_Y))
    for a, b in LUGS.values():
        add.append(_prism(occ, [(a, z_under(a) - deeper), (b, z_under(b) - deeper), (b, lug_top), (a, lug_top)], -LUG_Y, LUG_Y))
    k = math.sqrt(R_LUG**2 - (R_LUG - (LUG_Y - BAR_Y))**2)  # how far the round reaches along the bow
    a, b = LUGS["front"]
    slab = _prism(occ, [(a - k, z_under(a) - deeper), (b + k, z_under(b) - deeper), (b + k, lug_top), (a - k, lug_top)], -LUG_Y, LUG_Y)
    ends, _ = occ.cut([slab], [(3, occ.addCylinder(x, s * (BAR_Y + R_LUG), 18, 0, 0, 8, R_LUG)) for x in (a - k, b + k) for s in (1, -1)])
    v, _ = occ.fuse(v, add + ends)
    a, b = LUGS["rear"]
    occ.cut([q for q in v if q[0] == 3], [(3, occ.addCylinder(x, s * BAR_Y, 18, 0, 0, 8, RC)) for x in (a - RC, b + RC) for s in (1, -1)])


def main() -> None:
    import gmsh

    out = {"label": "his CAD's export 2026-12-25; mm, mm3, g"}
    for n, f, rho in (("MidPlateV2", mid, 2.81e-3), ("BoltGuide", guide, 2.70e-3)):
        for new in (False, True):
            gmsh.initialize(interruptible=False)
            gmsh.option.setNumber("General.Terminal", 0)
            f(gmsh, new)
            gmsh.model.occ.synchronize()
            e = gmsh.model.getEntities(3)
            V = sum(gmsh.model.occ.getMass(*q) for q in e)
            out[f"{n}, {'new' if new else 'today'}"] = dict(bodies=len(e), volume=round(V, 1), mass_g=round(V * rho, 2), box=[round(q, 2) for q in gmsh.model.getBoundingBox(-1, -1)])
            gmsh.finalize()
    # flat floor left between a pocket's two corner reliefs, times the lug's width over the plate
    out["one lug's flat seat"] = dict(today_mm=[0.60, 0.40], new_mm=dict(rear=[round(8.1 - 2 * math.sqrt(2) * RC, 2), 0.90], front=[8.0, 0.90]))
    (HERE / "shapes.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
