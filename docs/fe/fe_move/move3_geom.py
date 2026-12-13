"""FE-MOVE3: geometry for the outer plate's slow-slide frames: the STEP plate (body 0) and two oblong sliders made in
OpenCASCADE (bodies 1, 2), each an oblong of `flat` x `h_across` in x-z with round ends, through y0..y1, minus its pin
bore. The bodies only touch the slot walls (no fragment): separate meshes for the contact pairs."""

from __future__ import annotations


def plate_and_sliders(gmsh, step: str, sliders: list[dict]) -> None:
    occ = gmsh.model.occ
    occ.importShapes(step)
    for s in sliders:
        xc, z0, h, flat, r_b, y0, y1 = (s[k] for k in ("xc", "z0", "h_across", "flat", "bore_r", "y0", "y1"))
        r = h / 2.0
        zc = z0 + r
        dy = y1 - y0
        box = occ.addBox(xc - flat / 2.0, y0, z0, flat, dy, h)
        c1 = occ.addCylinder(xc - flat / 2.0, y0, zc, 0.0, dy, 0.0, r)
        c2 = occ.addCylinder(xc + flat / 2.0, y0, zc, 0.0, dy, 0.0, r)
        body, _ = occ.fuse([(3, box)], [(3, c1), (3, c2)])
        bore = occ.addCylinder(xc, y0 - 0.1, zc, 0.0, dy + 0.2, 0.0, r_b)
        occ.cut(body, [(3, bore)])
    occ.synchronize()
