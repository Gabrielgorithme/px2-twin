"""HOLDER-SLIP step 4: the holder with a smaller outer round at its rear top edge (his CAD: R5, which cuts into the rear counterbore)."""
from __future__ import annotations

from docs.dryfire.holder import model as M


def build_round(gmsh, gaps, r_out):
    """His holder, its rear end above the joint plane drawn again from plain solids (same planes, same hole and counterbore) with r_out in
    place of R5. The last 4 mm at the end keep R5, far from the screws. r_out 5 gives his own shape back (checked by volume)."""
    occ = gmsh.model.occ
    M.build(gmsh, gaps)
    vols = sorted(gmsh.model.getEntities(3), key=lambda v: -occ.getMass(*v))
    hold, rest = vols[:1], vols[1:]
    top, low, x = 7.5 - M.PRESS, M.JOINT - M.PRESS, M.SCREWS["rear"]
    boxes = lambda e: [(3, occ.addBox(-61.0 - e, low, -e, 12.0 + e, top + e - low, 30.0 + e)), (3, occ.addBox(-61.0 - e, 2.0, -e, 1.5 + e, top + e - 2.0, 30.0 + e))]  # noqa: E731
    hold, _ = occ.cut(hold, boxes(1.0))
    block, _ = occ.fuse(*[[v] for v in boxes(0.0)])
    corner = [(3, occ.addBox(-61.5, top - r_out, -1.0, r_out + 0.5, r_out + 0.5, 36.0))]
    corner, _ = occ.cut(corner, [(3, occ.addCylinder(-61.0 + r_out, top - r_out, -2.0, 0, 0, 38.0, r_out))])
    block, _ = occ.cut(block, corner + [(3, occ.addCylinder(x, M.SEAT - M.PRESS, 0, 0, 3, 0, 3.75)), (3, occ.addCylinder(x, 0, 0, 0, 9, 0, M.R_HOLE))])
    new, _ = occ.fuse(hold, block)
    occ.synchronize()
    assert len(new) == 1, new
    assert len(gmsh.model.getEntities(3)) == len(rest) + 1


def rounded(r_out):
    def apply(c, gaps, mu):
        return {**c, "geometry": {"py": "docs.dryfire.holder.variants:build_round", "args": {"gaps": list(gaps), "r_out": r_out}}}
    return {"apply": apply}


VARIANTS = {"r3": rounded(3.0), "r2": rounded(2.0)}
