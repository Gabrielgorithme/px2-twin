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
  variant "blend" (session 4): the hub step R0.5 under the floor replaced at polar 88..124 by an asymmetric blend 0.6 mm
                  down the hub wall x 1.5 mm along the underside ("blend_web2": plus web2's floor). "blend2_web2": the blend
                  2.0 mm out over polar 84..128, web2's floor (the R0.5 where the floor top meets the lobe wall is tried; OCC
                  fails on it, so that edge stays sharp and its maxima are not quotable). "blend2_floor03": the same with the
                  floor at z 0.3 (Gabriel 12-12: R0.2 allowed there, 0.3 mm under the groove edge at z 0.6).
  variants "c<RR>_<base>" (session 5), e.g. "c35_blend2_web2": <base> plus window corner 1 (Fillet10's R2.2, axis
                  (-0.361, 13.251)) re-rounded to R<RR>/10, tangent to the same two edges (the window's lobe-side straight
                  edge, normal at 158.3 deg from the axis, probed straight out to r 16.4, and the R11.056 hub wall). The
                  corner material between the old and the new round is added over z 0..floor top only (0.5 / 0.3), a
                  conservative stand-in for the CAD edit (Fillet10 corner 1 through the whole height).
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


LEDGE_P = (4.99, -9.56)  # part frame: the 0.006 mm plane ledge at z 0.6 (faces 103/106) where gmsh leaves a flat tet


def _ledge_pad(occ, vols):
    """FE-only: a 0.4 x 0.4 mm block, z 0.45..0.6, centred on the ledge and aligned radially, fused so the ledge corner
    is filled up to its own z 0.6 plane (< 0.024 mm3; polar -62 deg, far from every spot at polar 90..116 deg)."""
    import math as _m
    box = occ.addBox(-0.2, -0.2, 0.45, 0.4, 0.4, 0.15)
    occ.rotate([(3, box)], 0, 0, 0, 0, 0, 1, _m.atan2(LEDGE_P[1], LEDGE_P[0]))
    occ.translate([(3, box)], LEDGE_P[0], LEDGE_P[1], 0.0)
    out, _ = occ.fuse(vols, [(3, box)])
    return out


BLEND_A0, BLEND_A1, BLEND_W, BLEND_H, HUB_R = 88.0, 124.0, 1.5, 0.6, 11.0


def _hub_blend(occ, cam, a0: float = None, a1: float = None, w: float = None):
    """r-z profile: the box r HUB_R..HUB_R+W, z -H..0 minus the ellipse centred (HUB_R+W, -H), semi-axes W, H; revolved over
    polar BLEND_A0..A1 and cut to the columns under the existing z 0..0.05 floor (r > 10.9), so it never hangs into a
    window. The old R0.5 lies inside it."""
    import math as _m
    a0 = BLEND_A0 if a0 is None else a0
    a1 = BLEND_A1 if a1 is None else a1
    w = BLEND_W if w is None else w
    rect = occ.addRectangle(HUB_R - 0.05, -BLEND_H, 0, w + 0.05, BLEND_H)
    ell = occ.addDisk(HUB_R + w, -BLEND_H, 0, w, BLEND_H)
    prof, _ = occ.cut([(2, rect)], [(2, ell)])
    occ.rotate(prof, 0, 0, 0, 1, 0, 0, _m.pi / 2)  # (r, z, 0) -> (r, 0, z)
    rev = occ.revolve(prof, 0, 0, 0, 0, 0, 1, _m.radians(a1 - a0))
    vols = [d for d in rev if d[0] == 3]
    occ.rotate(vols, 0, 0, 0, 0, 0, 1, _m.radians(a0))
    cp = occ.copy(cam)
    cols, _ = occ.intersect(cp, _sector(occ, 0.0, 0.05, a0=a0, a1=a1, r0=10.9, r1=R1))
    occ.dilate(cols, 0, 0, 0.05, 1.0, 1.0, (0.05 + BLEND_H + 0.02) / 0.05)
    bl, _ = occ.intersect(vols, cols)
    return [d for d in bl if d[0] == 3]


BLEND2_A0, BLEND2_A1, BLEND2_W, FLOOR_LOBE_R = 84.0, 128.0, 2.0, 0.5


def _fillet_floor_lobe(gmsh, vols, radius, top: float = 0.5):
    """Fillet the concave edges at z 0.5 inside the WIDE sector: edges lying in z = 0.5 with material just above them
    (the lobe wall side). Convex edges (the raised floor's window edges) are left sharp."""
    import math as _m
    occ = gmsh.model.occ
    occ.synchronize()
    vt = vols[0][1]
    picked = []
    for _, e in gmsh.model.getEntitiesInBoundingBox(-16, -2, top - 0.01, 6, 16, top + 0.01, dim=1):
        lo, hi = gmsh.model.getParametrizationBounds(1, e)
        x, y, z = gmsh.model.getValue(1, e, [0.5 * (lo[0] + hi[0])])
        ang = _m.degrees(_m.atan2(y, x))
        if not (WIDE["a0"] - 1 <= ang <= WIDE["a1"] + 1 and _m.hypot(x, y) > 9.0):
            continue
        if any(gmsh.model.isInside(3, vt, [x + 0.08 * _m.cos(t), y + 0.08 * _m.sin(t), z + 0.08])
               for t in [k * _m.pi / 6 for k in range(12)]):
            picked.append(e)
    if not picked:
        return vols
    try:  # OCC cannot fillet these STEP BSpline faces (session 4: R0.5 and R0.3 both fail): the edge then stays sharp
        out = occ.fillet([vt], picked, [radius], removeVolume=False)
    except Exception:
        return vols
    occ.remove(vols, recursive=True)
    return [d for d in out if d[0] == 3]


CORNER1_C, CORNER1_R, CORNER1_NDEG = (-0.361, 13.251), 2.2, 158.3  # probed (session 5): the arc spans 158.3..276.8 deg


def corner1_circle(rp: float) -> tuple[tuple[float, float], dict]:
    """Centre of the R`rp` round tangent to the lobe-side straight edge and the hub wall circle (part frame), with
    the tangent points and the old corner vertex."""
    c = (CORNER1_C[0], CORNER1_C[1])
    rh = math.hypot(*c) - CORNER1_R
    n = (math.cos(math.radians(CORNER1_NDEG)), math.sin(math.radians(CORNER1_NDEG)))
    t = (-n[1], n[0])
    base = (c[0] + (CORNER1_R - rp) * n[0], c[1] + (CORNER1_R - rp) * n[1])
    b = base[0] * t[0] + base[1] * t[1]
    cc = base[0] ** 2 + base[1] ** 2 - (rh + rp) ** 2
    cands = [(base[0] + s * t[0], base[1] + s * t[1]) for s in (-b + math.sqrt(b * b - cc), -b - math.sqrt(b * b - cc))]
    cp = min(cands, key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1]))  # the root next to the old corner (other: 25 mm)
    tu = (cp[0] + rp * n[0], cp[1] + rp * n[1])
    rc = math.hypot(*cp)
    tl = (cp[0] * (1 - rp / rc), cp[1] * (1 - rp / rc))
    # old corner vertex: the edge line p = c + R n + l t meets the hub circle |p| = rh, on the hub's side (l < 0)
    q = (c[0] + CORNER1_R * n[0], c[1] + CORNER1_R * n[1])
    bq = q[0] * t[0] + q[1] * t[1]
    cq = q[0] ** 2 + q[1] ** 2 - rh ** 2
    lv = -bq - math.sqrt(bq * bq - cq)
    v = (q[0] + lv * t[0], q[1] + lv * t[1])
    return cp, dict(t_up=tu, t_low=tl, vertex=v, n=n, r_hub=rh)


def _corner1_fill(occ, rp: float, top: float):
    """The material between the old R2.2 round and the new R`rp` round, z 0..top (part frame). Its sides on the
    lobe edge and the hub sit 0.05 mm inside the existing material, so the fuse has no coincident faces."""
    cp, g = corner1_circle(rp)
    n, tu, tl, v = g["n"], g["t_up"], g["t_low"], g["vertex"]
    e = 0.05
    tl_in = (tl[0] * (1 - e / math.hypot(*tl)), tl[1] * (1 - e / math.hypot(*tl)))
    pts = [cp, (tu[0] + e * n[0], tu[1] + e * n[1]), (v[0] + e * n[0], v[1] + e * n[1]), tl_in]
    tags = [occ.addPoint(x, y, 0.0) for x, y in pts]
    lines = [occ.addLine(tags[i], tags[(i + 1) % 4]) for i in range(4)]
    quad = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    disk = occ.addDisk(cp[0], cp[1], 0.0, rp, rp)
    reg, _ = occ.cut([(2, quad)], [(2, disk)])
    ext = occ.extrude(reg, 0, 0, top)
    return [d for d in ext if d[0] == 3]


def build_leftcam1212_skinfix_B(gmsh, variant: str = "open", web_top: float = 0.5, web_bottom: float = 0.0,
                                ledge_pad: bool = False) -> None:
    occ = gmsh.model.occ
    cam = [d for d in occ.importShapes(str(STEP_1212)) if d[0] == 3]
    if variant.startswith("c") and "_" in variant and variant.split("_", 1)[0][1:].isdigit():
        head, variant = variant.split("_", 1)
        top = 0.3 if variant.endswith("floor03") else 0.5
        out, _ = occ.fuse(cam, _corner1_fill(occ, int(head[1:]) / 10.0, top))
        cam = [d for d in out if d[0] == 3]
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
        if ledge_pad:
            out = _ledge_pad(occ, [d for d in out if d[0] == 3])
    elif variant in ("web2", "floor03"):
        # the string-side floor in the wide sector raised from z 0.1 to z 0.5 ("web2") or 0.3 ("floor03")
        occ.remove(piece, recursive=True)
        top = 0.5 if variant == "web2" else 0.3
        wp = skin_piece(occ, cam, **WIDE)
        occ.dilate(wp, 0, 0, 0, 1.0, 1.0, top / 0.1)
        out, _ = occ.fuse(cam, list(wp))
    elif variant in ("blend", "blend_web2"):
        # session 4, own idea: the hub step's R0.5 under the floor (peak band polar 100..112 on web2) replaced in polar
        # BLEND_A0..A1 by an asymmetric (elliptic) blend 0.6 mm down the hub wall (to the groove top, z -0.6) and
        # BLEND_W out along the floor's underside, kept under existing floor only. "blend_web2" adds web2's floor.
        occ.remove(piece, recursive=True)
        bl = _hub_blend(occ, cam)
        out, _ = occ.fuse(cam, bl)
        if variant == "blend_web2":
            out = [d for d in out if d[0] == 3]
            wp = skin_piece(occ, out, **WIDE)
            occ.dilate(wp, 0, 0, 0, 1.0, 1.0, 5.0)
            out, _ = occ.fuse(out, list(wp))
    elif variant in ("blend2_web2", "blend2_floor03"):
        # coordinator 18:14: blend run out to BLEND2_W along the underside over polar BLEND2_A0..A1, web2's floor, and
        # an R0.5 (as a cutter leaves it) on the concave edges where the z 0.5 floor top meets the lobe wall
        occ.remove(piece, recursive=True)
        bl = _hub_blend(occ, cam, BLEND2_A0, BLEND2_A1, BLEND2_W)
        out, _ = occ.fuse(cam, bl)
        out = [d for d in out if d[0] == 3]
        wp = skin_piece(occ, out, **WIDE)
        top = 0.5 if variant == "blend2_web2" else 0.3
        occ.dilate(wp, 0, 0, 0, 1.0, 1.0, top / 0.1)
        out, _ = occ.fuse(out, list(wp))
        out = _fillet_floor_lobe(gmsh, [d for d in out if d[0] == 3], FLOOR_LOBE_R, top)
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
