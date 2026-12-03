"""TRIG-MFG: trigger release block made as one wire-EDM profile (no ground steps) and pocket corners an end mill cuts.

Frame: TRIG-CHK2's block frame (docs/trigger_chk2/chk2v2_peel_block.py): u along the block back from the back
corner B(-196.4698, 1.3964) toward the lower end, v along the back normal (+ into the block, toward the face).
The back is the pocket floor (v = 0), the lower end is the pocket end wall (u = U_END).

old  TRIG-FIX 5.4/5.5: square floor/end-wall corner K; lift held by 0.8 mm 7075 lips over 0.95-deep ground steps at
     |y| 2.75-3.5 (out of plane: the block is not one 2D profile, the steps need a second operation).
lobe (rejected, kept for the record): a round lobe R1.08 in an R1.1 hole at K. Captures every in-plane direction, but
     the hole sits in the path from the floor backing to the trigger body: 7075 von Mises p95 562 MPa (level 2) against
     242.7 MPa on `old` (docs/trigger_mfg/mfg_block_fe.json, run "lobe").
pin  (chosen): K gets an R0.60 fillet in the 7075 (Ø1 end mill) and a 0.65 x 45 deg chamfer on the block; the end wall
     stops at v 1.60 and the 7075 is chamfered off the block's lower-left corner (TRIG-FIX's 0.04-0.18 sliver goes);
     the block carries a Ø1.05 hole (wire-EDM) for a Ø1 m6 x 9.30 hardened dowel in Ø1 H7 x 1.20 flat-bottom blind holes
     plunged into both halves' cheeks from the recess floors |y| 3.5 (see DOWEL / dowel_check()). The dowel holds lift (+v) and up-the-back (-u) with 0.025 play;
     the end wall holds +u, the floor -v. Lips and steps are gone.
    python docs/trigger_mfg/block_geom.py   -> prints the checks
"""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_chk2"))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import chk2v2_peel_block as PB  # noqa: E402

_BASE = PB.geometry                          # TRIG-FIX geometry generator (kept if PB.geometry is patched)

U_END = 3.7387692134
R_K, CH_K = 0.60, 0.65                       # 7075 fillet at K (Ø1 end mill), block chamfer legs (>= R_K + 0.03 + 0.02)
V_TOP, U_CH = 1.60, 0.25                     # end wall stops at v 1.60, chamfer to the 7075 face at u U_END + 0.25
PIN_UV, PIN_D, PIN_HOLE = np.array([2.60, 0.95]), 1.00, 1.05
# Halves in y at the block (each half y 0 .. 5.25 there: the block sits on TRIG-03's pad, outside the CAD outline; the
# nearest CAD edge, 4.65 mm away, is the lobe's front edge, whose y 0 and y 5.25 outlines coincide, so the pad continues
# the lobe band. data/cad_snapshots/2026-12-01_asbuilt.json, TriggerLeft-1 stack.bands). Recess from the inner face
# to |y| 3.5 (block 7.0 wide); 7075 cheek |y| 3.5 .. 5.25 over the block footprint, edge 0.15 behind the block face.
DOWEL = {"half_outer_y": 5.25, "recess_floor_y": 3.50, "block_w": (6.99, 7.00), "hole_d_max": 1.010,
         "hole_depth": (1.20, 1.25), "pin_L": (9.25, 9.30), "pin_d": 1.0, "face_plane_back": 0.15,
         "Sy_7075": 503.0, "bearing_allow": 250.0, "pin_bend_allow": 1500.0, "pin_shear_allow": 600.0}
# lobe variant (rejected)
R_H, R_L, DELTA = 1.10, 1.08, 0.15


def to_B(u, v):
    return PB.to_B(u, v)


def _poly_uv(pts):
    return Polygon([to_B(u, v) for u, v in pts])


def geometry(variant="pin"):
    """(block, 7075 body) in frame B for variant 'old', 'lobe' or 'pin'."""
    blade, body = _BASE()
    if variant == "old":
        return blade, body
    tri = _poly_uv([(U_END - 0.05, V_TOP), (U_END + U_CH, 1.95), (U_END - 0.05, 1.95)])
    if variant == "relief":
        # K kept square on the block (0.1 break); the 7075 corner is a semicircle relief R_K into the end wall,
        # tangent to the floor at K (floor straight to K, end wall from v = 2 R_K)
        c = Point(*to_B(U_END, R_K))
        hole = Point(*to_B(*PIN_UV)).buffer(PIN_HOLE / 2, quad_segs=64)
        blade = blade.difference(hole).buffer(0)
        body = body.difference(c.buffer(R_K, quad_segs=96)).difference(tri).buffer(0)
    elif variant == "lobe":
        c = Point(*to_B(U_END + DELTA, -DELTA))
        blade = blade.union(c.buffer(R_L, quad_segs=128)).buffer(0)
        body = body.difference(c.buffer(R_H, quad_segs=128)).difference(tri).buffer(0)
    else:
        # 7075 fills the corner outside the R_K arc (centre K + (-R_K, +R_K)); block chamfered CH_K x 45 deg
        cK = np.array([U_END - R_K, R_K])
        a = np.radians(np.linspace(-90, 0, 40))
        arc = [(cK[0] + R_K * np.cos(t), cK[1] + R_K * np.sin(t)) for t in a]
        fill = _poly_uv([(U_END - R_K, 0.0), (U_END, 0.0), (U_END, R_K)] + arc[::-1][1:-1])
        chamf = _poly_uv([(U_END - CH_K, -0.01), (U_END + 0.01, -0.01), (U_END + 0.01, CH_K)])
        hole = Point(*to_B(*PIN_UV)).buffer(PIN_HOLE / 2, quad_segs=64)
        blade = blade.difference(chamf).difference(hole).buffer(0)
        body = body.union(fill).difference(tri).buffer(0)
    if body.geom_type == "MultiPolygon":
        body = max(body.geoms, key=lambda g: g.area)
    return blade, body


def checks():
    blade, body = geometry("pin")
    out = {"K_fillet_R": R_K, "block_corner_chamfer": CH_K, "backed_floor_u": [0.909, round(U_END - R_K, 3)],
           "end_wall_v": [R_K, V_TOP], "pin_centre_B": [round(float(x), 4) for x in to_B(*PIN_UV)],
           "pin_hole_d": PIN_HOLE, "overlap_block_body_mm2": round(blade.intersection(body).area, 6),
           "least_gap_block_body_mm": round(blade.distance(body), 4)}
    # pin-hole walls in the block (to the back, the face and the corner chamfer)
    ring = Point(*to_B(*PIN_UV)).buffer(PIN_HOLE / 2, quad_segs=64)
    outer = Polygon(blade.exterior.coords)
    out["pin_hole_least_wall_mm"] = round(ring.exterior.distance(outer.exterior), 4)
    xs = []
    for c, n in PB.contacts():
        p = PB.to_uv(c)
        d = np.array([n @ PB.EU, n @ PB.EV])
        xs.append(p[0] - p[1] / d[1] * d[0])
    out["roller_floor_intercept_u"] = [round(float(min(xs)), 3), round(float(max(xs)), 3)]
    return out


def dowel_check(N=(327.6, 331.8, 380.4, 385.4)):
    """Dowel and cheek hand checks, full N_st (run max / D12 corner max at 517 N, then at 600 N) on the dowel as a bound (it carries 0 N in service)."""
    D = DOWEL
    blade, body = geometry("pin")
    outer = Polygon(blade.exterior.coords)
    cheek = outer.buffer(-D["face_plane_back"], join_style=2)
    r = D["hole_d_max"] / 2
    lig = []
    for ang in range(45, 136, 1):                       # lift (+v) sector: free cheek edge on the face side
        d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        t = r
        while cheek.contains(Point(*to_B(*(PIN_UV + d * t)))):
            t += 0.0005
        lig.append(t - r)
    l_min = min(lig)
    play = [2 * D["hole_depth"][0] + D["block_w"][0] - D["pin_L"][1], 2 * D["hole_depth"][1] + D["block_w"][1] - D["pin_L"][0]]
    e_min = D["pin_L"][0] - D["block_w"][1] - D["hole_depth"][1]   # dowel pushed to the bottom of the other hole
    e_max = D["hole_depth"][1]
    wall = [round(D["half_outer_y"] - D["recess_floor_y"] - D["hole_depth"][1], 3),
            round(D["half_outer_y"] - D["recess_floor_y"] - D["hole_depth"][0], 3)]
    out = {"cheek_y": [D["recess_floor_y"], D["half_outer_y"]], "hole_bottom_y": [D["recess_floor_y"] + D["hole_depth"][0],
           D["recess_floor_y"] + D["hole_depth"][1]], "flat_bottom_wall_mm": wall,
           "twist_drill_point_wall_mm": round(wall[0] - 0.30, 3), "end_play_mm": [round(x, 3) for x in play],
           "engagement_mm": [round(e_min, 3), e_max], "cheek_ligament_lift_min_mm": round(l_min, 3), "loads": {}}
    for n in N:
        F = n / 2
        M = F * e_max / 2                                  # uniform cheek bearing, arm e/2 (upper bound)
        out["loads"][str(n)] = {"cheek_bearing_MPa": round(F / (D["pin_d"] * e_min), 1),
                                "cheek_shear_out_MPa": round(F / (2 * e_min * l_min), 1),
                                "pin_shear_double_MPa": round(float(n / (2 * np.pi / 4 * D["pin_d"] ** 2)), 1),
                                "pin_bending_MPa": round(float(32 * M / (np.pi * D["pin_d"] ** 3)), 1)}
    out["limits"] = {"bearing": D["bearing_allow"], "shear_7075": round(float(D["Sy_7075"] / np.sqrt(3)), 1),
                     "pin_bending": D["pin_bend_allow"], "pin_shear": D["pin_shear_allow"]}
    return out


def corner_scan(poly, r=0.59):
    """Concave regions of `poly` that a tool of radius r cannot reach (morphological closing)."""
    C = poly.buffer(r, quad_segs=96).buffer(-r, quad_segs=96)
    D = C.difference(poly)
    rows = []
    for q in getattr(D, "geoms", [D]):
        if q.area < 2e-4:
            continue
        pts = np.array(q.exterior.coords)
        dep = max(Point(p).distance(poly.exterior) for p in pts)
        rows.append({"area": round(q.area, 4), "depth": round(dep, 3), "B_box": [round(x, 2) for x in q.bounds]})
    return rows


if __name__ == "__main__":
    print(checks())
    print(dowel_check())
    for var in ("old", "pin"):
        blade, body = geometry(var)
        print(var, "7075 body corners < R0.6 (depth > 0.002):", [r for r in corner_scan(body) if r["depth"] > 0.002])
