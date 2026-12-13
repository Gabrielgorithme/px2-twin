"""DRY-FIX: FE screen geometries on FE-1212's trial-7 LeftCam (part frame, then FE-CAM's transform to frame B).

Variants (`variant` arg):
  oval     : the main string post AND the cam edge under it stretched `L` mm toward 86.1 deg (part frame), the side
             next to the throat unchanged (DRY-LOADS B.4's oval post). The post stands at the cam's outline (no
             aluminium beyond r 3.5 mm in the stretch direction at any z, probe 12-13), so the column of material within
             r_col of the post centre is swept, not the post alone: the cam outline grows by L there.
  core     : a steel core of diameter `d` through the main post, bonded (one conformal mesh, two bodies).
  steelpost: the whole main post a steel pin r 4.0 through the cam's full thickness at the post, bonded (upper bound
             of a pressed pin: the R0.5 root round outside r 4 stays aluminium).
  h1insert : the H1 boss's d 6.97 fixture hole filled with a bonded steel plug.
Bodies are retagged so body 0 is the aluminium cam and body 1 (if any) the steel part: material ["7075-T6", "steel"].
"""
from __future__ import annotations

import math

from docs.fe.cam.cam_geom import R_PART_TO_B, T_PART_TO_B
from docs.dryfire.cam1212_geom import REPO

STEP_T7 = REPO / "docs" / "dryfire" / "LeftCam_2026-12-12_trial7.step"
MAIN = (12.581, 8.559)
H1 = (-8.115, 21.332)
AWAY_DEG = 86.1
ZMIN, ZMAX = -4.25, 4.25


def _to_B(gmsh, dims):
    occ = gmsh.model.occ
    phi = math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0])
    occ.rotate(dims, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, phi)
    occ.translate(dims, float(T_PART_TO_B[0]), float(T_PART_TO_B[1]), float(T_PART_TO_B[2]))


def build(gmsh, variant: str, L: float = 3.2, d: float = 4.0, r_col: float = 4.6) -> None:
    occ = gmsh.model.occ
    cam = [x for x in occ.importShapes(str(STEP_T7)) if x[0] == 3]
    steel = []
    cx, cy = MAIN
    if variant == "oval":
        a = math.radians(AWAY_DEG)
        ux, uy = math.cos(a), math.sin(a)
        col = occ.addCylinder(cx, cy, ZMIN, 0, 0, ZMAX - ZMIN, r_col)
        P, _ = occ.intersect(cam, [(3, col)], removeObject=False, removeTool=True)
        Pc = occ.copy(P)
        occ.translate(Pc, L * ux, L * uy, 0.0)
        # bridge: the column's section in the plane through the axis normal to the stretch, extruded by L
        w = 2 * r_col + 2.0
        rect = occ.addRectangle(-w / 2, ZMIN - 0.5, 0.0, w, ZMAX - ZMIN + 1.0)
        # rectangle in its local xy (x across, y = z); turn it into the plane spanned by (-uy, ux, 0) and z
        occ.rotate([(2, rect)], 0, 0, 0, 1, 0, 0, math.pi / 2)            # local y -> z
        occ.rotate([(2, rect)], 0, 0, 0, 0, 0, 1, a + math.pi / 2)        # local x -> (-uy, ux)
        occ.translate([(2, rect)], cx, cy, 0.0)
        Pb = occ.copy(P)
        sec, _ = occ.intersect(Pb, [(2, rect)], removeObject=True, removeTool=True)
        faces = [s for s in sec if s[0] == 2]
        br = occ.extrude(faces, L * ux, L * uy, 0.0)
        brv = [x for x in br if x[0] == 3]
        # sequential fuses (one fuse of all four returns nothing in OCC; cam+copy then +bridge: +194 mm3, 12-13)
        o1, _ = occ.fuse(cam, Pc)
        out, _ = occ.fuse(o1, brv)
        occ.remove(P, recursive=True)
        occ.synchronize()
        cam = [x for x in out if x[0] == 3]
    elif variant in ("core", "steelpost", "h1insert"):
        if variant == "core":
            tool = occ.addCylinder(cx, cy, ZMIN, 0, 0, ZMAX - ZMIN, d / 2)
        elif variant == "steelpost":
            tool = occ.addCylinder(cx, cy, ZMIN, 0, 0, ZMAX - ZMIN, 4.0)
        else:
            tool = occ.addCylinder(H1[0], H1[1], ZMIN, 0, 0, ZMAX - ZMIN, 6.97 / 2)
        if variant == "h1insert":  # the through hole, filled over the boss's height (z -3.6..3.6, probe 12-13)
            occ.remove([(3, tool)])
            steel_in = [(3, occ.addCylinder(H1[0], H1[1], -3.6, 0, 0, 7.2, 6.97 / 2))]
        else:
            steel_in, _ = occ.intersect(cam, [(3, tool)], removeObject=False, removeTool=True)
        fr, mp = occ.fragment(cam, steel_in)
        occ.synchronize()
        n_cam = len(cam)
        degen = {x for x in fr if x[0] == 3 and occ.getMass(*x) < 0.05}   # r 4.0 = flange radius: a zero sliver
        if degen:
            occ.remove(sorted(degen))
            occ.synchronize()
        steel = sorted({x for m in mp[n_cam:] for x in m if x[0] == 3} - degen)
        cam = sorted({x for m in mp[:n_cam] for x in m if x[0] == 3} - set(steel) - degen)
    occ.synchronize()
    alls = cam + steel
    _to_B(gmsh, alls)
    occ.synchronize()
    # retag: cam volumes first (low tags), steel after
    big = 10000
    for i, (dm, t) in enumerate(alls):
        gmsh.model.setTag(3, t, big + i)
    for i in range(len(alls)):
        gmsh.model.setTag(3, big + i, i + 1)
