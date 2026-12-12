"""FE-1212 (coordinator 17:08): FE-only fixes of the 0.1 mm skin on LeftCam_2026-12-12_b (no CAD edit).

The skin is the part of the final cam that is solid only from z 0 to z 0.1 (part frame) at polar ~97-105 deg,
r ~11-13 mm, made by Fillet10's vertical R2.2 corner round (centre (-0.361, 13.251)) over the z 0.1 string-side floor.
  skin piece  = cam  AND  sector(polar 94..108 deg, r 10.9..13.6)  AND  slab(z 0..0.1)
                minus the columns under the lobe wall (cam AND sector AND slab(z 0.45..0.6), moved down 0.5 mm),
so the lobe and its R0.5 root stay whole.
  variant "open": cam minus everything in the sector from z 0 to 0.6 outside the lobe's vertical wall (the skin and the
                  R0.5 root flare over it): the opening goes through, back to the old outline between the lobe wall
                  and the R11 disc; the R0.5 hub step fillet below z 0 stays.
  variant "web":  cam plus the skin piece stretched to z 0..`web_top` (default 0.5: a 0.5 mm web, its plan outline the
                  skin's, i.e. the R2.2 round; 0.1 mm under the string groove at z 0.6).
  variants "web2" / "floor03" (session 4): the floor in the WIDE sector (polar 90..116, r 7.6..13.6) raised to z 0.5 /
                  0.3, outside the lobe columns: no step inside the floor (screening geometry, cam1212_screen.py).
"""

from __future__ import annotations

import math

from docs.fe.cam.cam_geom import R_PART_TO_B, T_PART_TO_B
from docs.fe.fe1212.cam1212_geom import STEP_1212

ANG0, ANG1, R0, R1 = 94.0, 108.0, 10.9, 13.6


def _sector(occ, z0: float, z1: float, a0: float = ANG0, a1: float = ANG1, r0: float = R0, r1: float = R1):
    outer = occ.addCylinder(0, 0, z0, 0, 0, z1 - z0, r1, angle=math.radians(a1 - a0))
    inner = occ.addCylinder(0, 0, z0, 0, 0, z1 - z0, r0, angle=math.radians(a1 - a0))
    ring, _ = occ.cut([(3, outer)], [(3, inner)])
    occ.rotate(ring, 0, 0, 0, 0, 0, 1, math.radians(a0))
    return ring


# session 4 (coordinator 17:53): the wide sector of the floor variants. It starts at the string-side hub boss (r 7.6, R7.5
# boss, r 7.5), so the raised floor has no step at r 10.9 (web's 773 MPa groove-lip spot sat on that step).
WIDE = dict(a0=90.0, a1=116.0, r0=7.6, r1=R1)


def skin_piece(occ, cam, **sec):
    cp = occ.copy(cam)
    slab, _ = occ.intersect(cp, _sector(occ, 0.0, 0.1, **sec))
    cp2 = occ.copy(cam)
    wall, _ = occ.intersect(cp2, _sector(occ, 0.45, 0.6, **sec))
    occ.translate(wall, 0, 0, -0.5)
    piece, _ = occ.cut(slab, wall)
    return piece


def build_leftcam1212_skinfix_B(gmsh, variant: str = "open", web_top: float = 0.5, web_bottom: float = 0.0) -> None:
    occ = gmsh.model.occ
    cam = [d for d in occ.importShapes(str(STEP_1212)) if d[0] == 3]
    piece = skin_piece(occ, cam)
    if variant == "open":
        # everything in the sector from z 0 to 0.6 outside the lobe's vertical wall (its outline at z 0.55..0.6, above
        # the R0.5 root, extended down to z 0): the skin and the root flare over it go, the opening reaches the wall
        occ.remove(piece, recursive=True)
        cp = occ.copy(cam)
        body, _ = occ.intersect(cp, _sector(occ, 0.0, 0.6))
        cp2 = occ.copy(cam)
        wall, _ = occ.intersect(cp2, _sector(occ, 0.55, 0.6))
        occ.dilate(wall, 0, 0, 0.6, 1.0, 1.0, 12.0)
        cutp, _ = occ.cut(body, wall)
        out, _ = occ.cut(cam, cutp)
    elif variant in ("web2", "floor03"):
        # the string-side floor in the wide sector raised from z 0.1 to z 0.5 ("web2") or 0.3 ("floor03")
        occ.remove(piece, recursive=True)
        top = 0.5 if variant == "web2" else 0.3
        wp = skin_piece(occ, cam, **WIDE)
        occ.dilate(wp, 0, 0, 0, 1.0, 1.0, top / 0.1)
        out, _ = occ.fuse(cam, list(wp))
    elif variant == "web":
        occ.dilate(piece, 0, 0, 0, 1.0, 1.0, web_top / 0.1)
        parts = list(piece)
        if web_bottom < 0.0:
            low = occ.copy(piece)
            occ.dilate(low, 0, 0, 0, 1.0, 1.0, web_bottom / web_top)  # mirrored to z web_bottom..0
            parts += low
        out, _ = occ.fuse(cam, parts)
    else:
        raise ValueError(variant)
    out = [d for d in out if d[0] == 3]
    phi = math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0])
    occ.rotate(out, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, phi)
    occ.translate(out, float(T_PART_TO_B[0]), float(T_PART_TO_B[1]), float(T_PART_TO_B[2]))
    occ.synchronize()
