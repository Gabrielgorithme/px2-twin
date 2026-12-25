"""HOLDER-SLIP step 4: the holder with a smaller outer round at its rear top edge (his CAD: R5, which cuts into the rear counterbore)."""
from __future__ import annotations

from docs.dryfire.holder import model as M


def build_round(gmsh, gaps, r_out):
    """His holder with the R5 outer round (s -61, n 7.5) filled back and cut again at r_out; the last 4 mm at the end keep R5 (far from the screws)."""
    occ = gmsh.model.occ
    M.build(gmsh, gaps)
    vols = sorted(gmsh.model.getEntities(3), key=lambda v: -occ.getMass(*v))
    hold, rest = vols[:1], vols[1:]
    top, p = 7.5 - M.PRESS, 5.0
    strip = [(3, occ.addBox(-61.0, top - p, 0.0, p, p, 30.0))]
    corner = [(3, occ.addBox(-61.0, top - r_out, -1.0, r_out, r_out, 36.0))]
    corner, _ = occ.cut(corner, [(3, occ.addCylinder(-61.0 + r_out, top - r_out, -2.0, 0, 0, 38.0, r_out))])
    strip, _ = occ.cut(strip, corner)
    strip, _ = occ.cut(strip, [(3, occ.addCylinder(M.SCREWS["rear"], M.SEAT - M.PRESS, 0, 0, 3, 0, 3.75)), (3, occ.addCylinder(M.SCREWS["rear"], -1, 0, 0, 9, 0, M.R_HOLE))])
    new, _ = occ.fuse(hold, strip)
    occ.synchronize()
    assert len(new) == 1, new
    assert len(gmsh.model.getEntities(3)) == len(rest) + 1


def rounded(r_out):
    def apply(c, gaps, mu):
        return {**c, "geometry": {"py": "docs.dryfire.holder.variants:build_round", "args": {"gaps": list(gaps), "r_out": r_out}}}
    return {"apply": apply}


VARIANTS = {"r3": rounded(3.0), "r2": rounded(2.0)}
