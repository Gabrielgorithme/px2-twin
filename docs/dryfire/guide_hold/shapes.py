"""GUIDE-HOLD: his CAD's parts as solids (frame B, mm), and the proposed changes cut into them. For gmsh, through tools/fe.

    python -m docs.dryfire.guide_hold.shapes        takes MidPlateV2, OutPlateV2 and BoltGuide out of the CAD export and checks them against the twin's mesh

The export is the one behind mesh set px2_2026-12-25 (git ignores it; STEP below). CAD files' SHA-256 today equal the ones recorded with that set
(data/cad_sync/records/2026-12-25_resynclast.json). Nothing here touches his CAD."""
from __future__ import annotations

from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
STEP = Path("C:/PX2work/wt2/w2/data/cad_exports/2026-12-25_CAD-RESYNC-LAST_raw/PX2_2026-12-25.STEP")
OUT = REPO / "scratch" / "gh"
PARTS = {"mid": "SliderBody_MidPlateV2", "out": "SliderBody_OutPlateV2", "guide": "BoltGuide"}

REAR, FRONT = -166.1, -34.7  # the lugs' middles, today's
SCREW = {-150.0: 21.35, -27.5: 21.3}  # x: height z of each pair of M2 x 6 set screws
TILT = 0.003043  # the guide climbs this much per mm forward
UNDER = 19.4  # height of the new underside, level from end to end: 1.0 mm deeper at the rear, 1.45 at the front
D_HOLE, HOLE_IN = 2.1, 2.1  # screw's hole in the guide: diameter, depth from the bar's side


def z_under(x: float) -> float:
    """Underside of today's guide."""
    return 20.384 + TILT * (x + 172.14)


def take() -> None:
    import gmsh

    from docs.dryfire.hits import behind

    sc = behind.scene()
    OUT.mkdir(parents=True, exist_ok=True)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    v = gmsh.model.occ.importShapes(str(STEP), highestDimOnly=True)
    gmsh.model.occ.synchronize()
    tag = {gmsh.model.getEntityName(d, k).split("/")[-1]: k for d, k in v}
    for key, n in PARTS.items():
        m = behind.part(sc, n + "#1")
        print(n, "volume, export and mesh set:", round(gmsh.model.occ.getMass(3, tag[n]), 1), round(float(m.volume), 1), "mm3")
    gmsh.finalize()
    for key, n in PARTS.items():
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Terminal", 0)
        v = gmsh.model.occ.importShapes(str(STEP), highestDimOnly=True)
        gmsh.model.occ.synchronize()
        drop = [q for q in v if gmsh.model.getEntityName(*q).split("/")[-1] != n]
        gmsh.model.occ.remove(drop, recursive=True)
        gmsh.model.occ.synchronize()
        gmsh.write(str(OUT / f"{key}.brep"))
        gmsh.finalize()


def mid(gmsh, holes=tuple(SCREW), d: float = 2.0, pocket_r: float = 0.0) -> None:
    """MidPlateV2 with a through hole of the screw's outer diameter for each screw; pocket_r: radius left between floor (y 4.1) and wall of the lug pockets."""
    occ = gmsh.model.occ
    v = occ.importShapes(str(OUT / "mid.brep"))
    if holes:
        occ.cut(v, [(3, occ.addCylinder(x, 3, SCREW[x], 0, 5, 0, d / 2)) for x in holes])
    if pocket_r:  # a cove along both end walls from the reliefs to the plate's top; the pocket mouth's 0.1 mm rounding is filled there
        occ.synchronize()
        add, r = [], pocket_r
        for x0 in (REAR, FRONT):
            walls = [sorted((gmsh.model.getValue(0, q, []) for _, q in gmsh.model.getBoundary([(1, c)])), key=lambda q: q[2]) for _, c in gmsh.model.getEntitiesInBoundingBox(x0 - 4, 4.05, 21.5, x0 + 4, 4.15, 22.95, 1)
                     if gmsh.model.getType(1, c) == "Line" and np.ptp(gmsh.model.getBoundingBox(1, c)[2::3]) > 0.5]
            assert len(walls) == 2, walls
            for lo, hi in walls:  # they lean by the pocket's 0.2 degrees
                s = 1 if lo[0] < x0 else -1  # into the pocket
                n = (hi - lo) / (hi[2] - lo[2])  # the wall's own direction
                a = lo + n * 0.05
                p = [occ.addPoint(a[0] + s * u, v, a[2]) for u, v in ((-0.15, 4.14), (-0.15, 3.5), (0, 3.5), (0, 4.1 - r), (r, 4.1), (r, 4.14), (r, 4.1 - r))]
                f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[0], p[1]), occ.addLine(p[1], p[2]), occ.addLine(p[2], p[3]), occ.addCircleArc(p[3], p[6], p[4]), occ.addLine(p[4], p[5]), occ.addLine(p[5], p[0])])])
                add += [q for q in occ.extrude([(2, f)], *(n * (23.0 - a[2]))) if q[0] == 3]
        occ.fuse([(3, k) for _, k in occ.getEntities(3) if (3, k) not in add], add)


def out(gmsh, holes=tuple(SCREW), d: float = 1.6) -> None:
    """OutPlateV2 with a hole for the hex key in front of each screw."""
    occ = gmsh.model.occ
    v = occ.importShapes(str(OUT / "out.brep"))
    if holes:
        occ.cut(v, [(3, occ.addCylinder(x, 10, SCREW[x], 0, 3, 0, d / 2)) for x in holes])


def guide(gmsh, under: float = UNDER, holes=tuple(SCREW)) -> None:
    """BoltGuide with its bar deeper between the lugs' faces (|y| 3.4) down to one level, lugs unchanged, and two blind holes per screw pair."""
    occ = gmsh.model.occ
    v = occ.importShapes(str(OUT / "guide.brep"))
    if under:
        x0, x1 = -171.0, -13.0
        p = [occ.addPoint(x, -3.4, z) for x, z in ((x0, under), (x1, under), (x1, z_under(x1) + 0.2), (x0, z_under(x0) + 0.2))]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[i], p[(i + 1) % 4]) for i in range(4)])])
        b = [q for q in occ.extrude([(2, f)], 0, 6.8, 0) if q[0] == 3]
        v, _ = occ.fuse(v, b)
    if holes:
        c = []
        for x in holes:
            for s in (1, -1):
                c.append((3, occ.addCylinder(x, s * 4.5, SCREW[x], 0, -s * (4.5 - 3.4 + HOLE_IN), 0, D_HOLE / 2)))
        occ.cut(v, c)


if __name__ == "__main__":
    take()
