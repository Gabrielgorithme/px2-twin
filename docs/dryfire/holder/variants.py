"""HOLDER-SLIP step 4: the holder with more metal behind its rear screw (his CAD: outer round R5 cuts into the rear counterbore, screw at s -54.5).

r_out: outer round at the rear top edge; dx: the rear screw moved forward (holder hole, counterbore and riser hole);
flat: ("rear",) leaves out the rear screw's 1 mm counterbore: its head sits on the holder's outer face (n 7.5), the same M4x8 1 mm less deep;
thick: the whole holder 1 mm thicker outward (n 7.5 -> 8.5), its three counterbores still 1 mm deep, so all three M4x8 1 mm less deep;
front: the front end made longer (x -28 -> -27), more wall ahead of the front screw;
m7: his shape in 7075-T6."""
from __future__ import annotations

from docs.dryfire.holder import model as M

REAR = M.SCREWS["rear"]
DOWN = M.PRESS - 0.00159                        # his planes sit 0.0016 mm out in the limb frame; 1e-5 off the exact value on purpose (exactly coplanar cuts fail)


def ring(occ, x, thick):
    r, _ = occ.cut([(3, occ.addCylinder(x, M.SEAT + thick - DOWN, 0, 0, 1, 0, 3.75))], [(3, occ.addCylinder(x, 0, 0, 0, 9, 0, M.R_HOLE))])
    r, _ = occ.intersect(r, [(3, occ.addBox(x - 5, 0, 0, 10, 12, 5))])
    return r


def build_round(gmsh, gaps, r_out, dx=0.0, flat=(), thick=0.0, front=0.0):
    """His holder, its rear end above the joint plane drawn again from plain solids (same planes, same hole and counterbore) with r_out in
    place of R5. The last 4 mm at the end keep R5, far from the screws. r_out 5 gives his own shape back (checked by volume)."""
    occ = gmsh.model.occ
    M.build(gmsh, gaps, plug=dx != 0)
    vols = sorted(gmsh.model.getEntities(3), key=lambda v: -occ.getMass(*v))
    hold, rest = vols[:1], vols[1:]
    top, low, x = 7.5 + thick - DOWN, M.JOINT - DOWN, M.SCREWS["rear"]
    boxes = lambda e: [(3, occ.addBox(-61.0 - e, low, -e, 12.0 + e, top + e - low, 30.0 + e)), (3, occ.addBox(-61.0 - e, 2.0, -e, 1.5 + e, top + e - 2.0, 30.0 + e))]  # noqa: E731
    hold, _ = occ.cut(hold, boxes(1.0))
    if thick:                                                         # ahead of the redrawn end: outer face and counterbore floors move out together
        occ.synchronize()
        out = []                                                      # his outer face and the two counterbore floors (planes are splines after to_local)
        for f in gmsh.model.getBoundary(hold, oriented=False):
            b = occ.getBoundingBox(*f)
            if b[4] - b[1] < 0.01 and min(abs(b[1] - 7.5), abs(b[1] - M.SEAT)) < 0.01:
                out.append(f)
        assert len(out) == 3, out
        hold, _ = occ.fuse(hold, [v for v in occ.extrude(out, 0, thick, 0) if v[0] == 3])
    if front:
        occ.synchronize()
        ends = [f for f in gmsh.model.getBoundary(hold, oriented=False)
                if (b := occ.getBoundingBox(*f))[3] - b[0] < 0.01 and abs(b[0] + 28.0) < 0.01]
        assert ends
        add = [v for v in occ.extrude(ends, front, 0, 0) if v[0] == 3]                         # the front counterbore stays open at the front, as he drew it
        add, _ = occ.intersect(add, [(3, occ.addBox(-29, 4.1, -1, 3, 12, 31))])                # 0.1 mm clear of the riser's round; no arm tips past z 30 (unloaded, slivers)
        hold, _ = occ.fuse(hold, add)
    block, _ = occ.fuse(*[[v] for v in boxes(0.0)])
    corner = [(3, occ.addBox(-61.5, top - r_out, -1.0, r_out + 0.5, r_out + 0.5, 36.0))]
    corner, _ = occ.cut(corner, [(3, occ.addCylinder(-61.0 + r_out, top - r_out, -2.0, 0, 0, 38.0, r_out))])
    block, _ = occ.cut(block, corner + [(3, occ.addCylinder(x, M.SEAT + thick - DOWN, 0, 0, 3, 0, 3.75)), (3, occ.addCylinder(x, 0, 0, 0, 9, 0, M.R_HOLE))])
    if "rear" in flat:                                                # fill its counterbore again
        block, _ = occ.fuse(block, ring(occ, x, thick))
    new, _ = occ.fuse(hold, block)
    occ.synchronize()
    assert len(new) == 1, new
    assert len(gmsh.model.getEntities(3)) == len(rest) + 1


def shape(r_out, dx=0.0, flat=(), thick=0.0, front=0.0):
    """prepare() moves the screw everywhere the model reads it (contacts, sizes, forces, spots); call it before M.case."""
    def prepare():
        M.SCREWS["rear"] = REAR + dx
        M.SEATS.update({n: M.SEAT + thick + (n in flat) for n in M.SEATS})
        M.EDGE = (REAR + dx - 3.75, (7.0 if r_out > 3 else 7.4) + thick)

    def apply(c, gaps, mu):
        return {**c, "geometry": {"py": "docs.dryfire.holder.variants:build_round", "args": {"gaps": list(gaps), "r_out": r_out, "dx": dx, "flat": list(flat), "thick": thick, "front": front}}}
    return {"prepare": prepare, "apply": apply}


VARIANTS = {"r3": shape(3.0), "r2": shape(2.0), "r5s1": shape(5.0, 1.0), "r5s2": shape(5.0, 2.0), "r2s1": shape(2.0, 1.0), "r2s2": shape(2.0, 2.0),
            "r2f": shape(2.0, flat=("rear",)), "t1": shape(5.0, thick=1.0), "t1r2": shape(2.0, thick=1.0), "t1r2e": shape(2.0, thick=1.0, front=1.0), "t1r2f": shape(2.0, flat=("rear",), thick=1.0),
            "m7": {"prepare": lambda: None, "apply": lambda c, gaps, mu: c, "mats": [M.AL7075, M.AL7075] + [M.STEEL] * 9}}
