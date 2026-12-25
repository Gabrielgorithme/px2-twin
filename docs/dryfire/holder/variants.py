"""HOLDER-SLIP step 4: the holder with more metal behind its rear screw (his CAD: outer round R5 cuts into the rear counterbore, screw at s -54.5).

r_out: outer round at the rear top edge; dx: the rear screw moved forward (holder hole, counterbore and riser hole);
flat: screws whose 1 mm counterbore is left out, so their head sits on the holder's outer face (n 7.5)."""
from __future__ import annotations

from docs.dryfire.holder import model as M

REAR = M.SCREWS["rear"]


def ring(occ, x):
    r, _ = occ.cut([(3, occ.addCylinder(x, M.SEAT - M.PRESS, 0, 0, 1, 0, 3.75))], [(3, occ.addCylinder(x, 0, 0, 0, 9, 0, M.R_HOLE))])
    r, _ = occ.intersect(r, [(3, occ.addBox(x - 5, 0, 0, 10, 12, 5))])
    return r


def build_round(gmsh, gaps, r_out, dx=0.0, flat=()):
    """His holder, its rear end above the joint plane drawn again from plain solids (same planes, same hole and counterbore) with r_out in
    place of R5. The last 4 mm at the end keep R5, far from the screws. r_out 5 gives his own shape back (checked by volume)."""
    occ = gmsh.model.occ
    M.build(gmsh, gaps, plug=dx != 0)
    vols = sorted(gmsh.model.getEntities(3), key=lambda v: -occ.getMass(*v))
    hold, rest = vols[:1], vols[1:]
    top, low, x = 7.5 - M.PRESS, M.JOINT - M.PRESS, M.SCREWS["rear"]
    boxes = lambda e: [(3, occ.addBox(-61.0 - e, low, -e, 12.0 + e, top + e - low, 30.0 + e)), (3, occ.addBox(-61.0 - e, 2.0, -e, 1.5 + e, top + e - 2.0, 30.0 + e))]  # noqa: E731
    hold, _ = occ.cut(hold, boxes(1.0))
    block, _ = occ.fuse(*[[v] for v in boxes(0.0)])
    corner = [(3, occ.addBox(-61.5, top - r_out, -1.0, r_out + 0.5, r_out + 0.5, 36.0))]
    corner, _ = occ.cut(corner, [(3, occ.addCylinder(-61.0 + r_out, top - r_out, -2.0, 0, 0, 38.0, r_out))])
    block, _ = occ.cut(block, corner + [(3, occ.addCylinder(x, M.SEAT - M.PRESS, 0, 0, 3, 0, 3.75)), (3, occ.addCylinder(x, 0, 0, 0, 9, 0, M.R_HOLE))])
    if "rear" in flat:                                                # fill its counterbore again
        block, _ = occ.fuse(block, ring(occ, x))
    for n in set(flat) - {"rear"}:
        hold, _ = occ.fuse(hold, ring(occ, M.SCREWS[n]))
    new, _ = occ.fuse(hold, block)
    occ.synchronize()
    assert len(new) == 1, new
    assert len(gmsh.model.getEntities(3)) == len(rest) + 1


def shape(r_out, dx=0.0, flat=()):
    """prepare() moves the screw everywhere the model reads it (contacts, sizes, forces, spots); call it before M.case."""
    def prepare():
        M.SCREWS["rear"] = REAR + dx
        M.SEATS.update({n: 7.5 for n in flat})
        M.EDGE = (REAR + dx - 3.75, 7.0 if r_out > 3 else 7.4)

    def apply(c, gaps, mu):
        return {**c, "geometry": {"py": "docs.dryfire.holder.variants:build_round", "args": {"gaps": list(gaps), "r_out": r_out, "dx": dx, "flat": list(flat)}}}
    return {"prepare": prepare, "apply": apply}


VARIANTS = {"r3": shape(3.0), "r2": shape(2.0), "r5s1": shape(5.0, 1.0), "r5s2": shape(5.0, 2.0), "r2s1": shape(2.0, 1.0), "r2s2": shape(2.0, 2.0),
            "r2f": shape(2.0, flat=("rear",)), "r2fff": shape(2.0, flat=("front", "middle", "rear"))}
