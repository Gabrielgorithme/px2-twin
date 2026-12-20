"""SEAR-BACKER: the saved CAD (read back from disk, 12-20) against SEAR-MARGIN's FE geometry and the plate-wall / coil rows.

Inputs (all from this task's CAD read-back, frame B, mm; measured in CAD):
  - Sketch19 of SliderBody_MidPlateV2 (saved): the four relief centres = slot corners, relief diameter 1.5
    (part frame -> B: x_B = sy - 235.8867, z_B = -sx, the transform STOPS-CAD / SEAR-CAD use for this plate);
  - BackerFlatHSS2x4 (saved): its sketch corners mapped to B with the BackerBar7075 sketch-frame fit (8 corners of the
    old bar against SEAR-MARGIN's OLD_CAD read, max error 0.0005 mm): seat corner B(-206.778, 11.677), 4.0 x 2.0;
  - the S1 leg vertices of SearSpring-1 as placed in A. Slider (legS1_vertices_B.json, rigid drawn pose).
Checks:
  1. slot (rectangle + four r 0.75 reliefs) vs SEAR-MARGIN's FE slot (docs/sear_margin/fe/geom/geom.json slot_xz):
     Hausdorff distance; bar rectangle vs the FE bar (hss_geom.bar_rect);
  2. MidPlateV2 walls, slot to pin D hole (Ø3 at B(-210.5, 12.25)) and slot to the plate's outline, on the mid-plane
     section y 6.5 of FE-PLATES-1219's plate chunk (pre-edit plate, the outline and pin D hole are not edited here),
     old slot and new slot;
  3. bar to the pin D coil (outer r 3.5, centred on pin D as in CAD) and to the drawn S1 leg (2D, x-z), old and new bar.

    python docs/sear_backer/geom_check.py  -> docs/sear_backer/geom_check.json
Labels: measured in CAD (inputs), simulated 2D (distances).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "docs/sear_margin/fe"))
import hss_geom as G  # noqa: E402

SLOT_CAD = [(-206.778, 11.677), (-202.8598, 10.652), (-202.341, 12.6353), (-206.2592, 13.6603)]   # saved Sketch19 read
RELIEF_D = 1.5
OLD_SLOT_SK = [(-12.4105, 34.5589), (-10.7247, 32.5499), (-11.586, 29.2577), (-11.7277, 28.9933), (-12.644, 28.8476),
               (-14.3259, 30.8521), (-13.3994, 30.9994), (-13.2867, 31.2096)]                       # Sketch19 before
OLD_SLOT = [(sy - 235.8867, -sx) for sx, sy in OLD_SLOT_SK]
B0 = np.array([-206.778, 11.677])
BAR_CAD = [B0, B0 - 4.0 * G.U, B0 - 4.0 * G.U + 2.0 * G.P, B0 + 2.0 * G.P]
PIN_D, R_HOLE, R_COIL = (-210.5, 12.25), 1.5, 3.5


def slot_new():
    return unary_union([Polygon(SLOT_CAD)] + [Point(c).buffer(RELIEF_D / 2, 256) for c in SLOT_CAD])


def plate_section():
    import trimesh
    m = trimesh.load(REPO / "scratch/fp/geom/midplateV2_chunk_plus.stl")
    sec = m.section(plane_origin=[0, 6.5, 0], plane_normal=[0, 1, 0])
    polys = []
    for ent in sec.entities:
        pts = sec.vertices[ent.points]
        polys.append(Polygon(pts[:, [0, 2]]))
    polys.sort(key=lambda p: -p.area)
    outer = polys[0]
    holes = polys[1:]
    return outer, holes


def main() -> dict:
    out = {"_labels": __doc__.split("Labels: ")[1].strip()}
    fe_slot = Polygon(json.loads((REPO / "docs/sear_margin/fe/geom/geom.json").read_text())["slot_xz"])
    sn = slot_new()
    out["slot_vs_fe_hausdorff_mm"] = round(float(sn.hausdorff_distance(fe_slot)), 4)
    out["slot_area_mm2"] = {"cad": round(sn.area, 4), "fe": round(fe_slot.area, 4), "old": round(Polygon(OLD_SLOT).area, 4)}
    out["bar_vs_fe_hausdorff_mm"] = round(float(Polygon(BAR_CAD).hausdorff_distance(Polygon(G.bar_rect()))), 4)
    sides = [float(np.hypot(*np.subtract(SLOT_CAD[i], SLOT_CAD[(i + 1) % 4]))) for i in range(4)]
    out["slot_sides_mm"] = [round(s, 4) for s in sides]
    out["slot_long_side_deg_B"] = round(float(np.degrees(np.arctan2(SLOT_CAD[0][1] - SLOT_CAD[1][1], SLOT_CAD[0][0] - SLOT_CAD[1][0]))), 3)
    spec = [(-206.778, 11.677), (-202.860, 10.652), (-202.341, 12.635), (-206.259, 13.660)]
    out["slot_corner_error_vs_spec_mm"] = round(max(float(np.hypot(*np.subtract(a, b))) for a, b in zip(SLOT_CAD, spec)), 4)
    # fits: bar to slot walls
    bar = Polygon(BAR_CAD)
    out["bar_area_outside_slot_mm2"] = round(float(bar.difference(sn).area), 6)
    # walls (mid-plane of the + chunk; the - chunk is its mirror)
    outer, holes = plate_section()
    pin = Point(PIN_D).buffer(R_HOLE, 256)
    hole_pd = min(holes, key=lambda h: h.centroid.distance(Point(PIN_D)))
    old = Polygon(OLD_SLOT)
    box = Polygon([(-215, 6), (-193, 6), (-193, 20), (-215, 20)]).exterior

    def outline_dist(s):
        # distance to the plate's true outline: the chunk's outer boundary minus its four cut lines
        ext = outer.exterior
        pts = np.array(ext.coords)
        keep = [i for i in range(len(pts) - 1) if box.distance(Point(pts[i])) > 1e-3 or box.distance(Point(pts[i + 1])) > 1e-3]
        from shapely.geometry import LineString
        return min(s.exterior.distance(LineString([pts[i], pts[i + 1]])) for i in keep)

    out["wall_slot_to_pinD_hole_mm"] = {"old": round(old.distance(pin), 3), "new": round(sn.distance(pin), 3),
                                         "pinD_hole_in_section_matches_r1.5": round(float(np.sqrt(hole_pd.area / np.pi)), 3)}
    out["wall_slot_to_outline_mm"] = {"old": round(outline_dist(old), 3), "new": round(outline_dist(sn), 3)}
    coil = Point(PIN_D).buffer(R_COIL, 256)
    oldbar = Polygon(G.OLD_CAD)
    out["bar_to_coil_centred_CAD_mm"] = {"old": round(oldbar.distance(coil), 3), "new": round(bar.distance(coil), 3)}
    V = json.loads((HERE / "legS1_vertices_B.json").read_text())
    leg = MultiPoint([(v[0], v[2]) for v in V if abs(v[1] - 3.975) < 1e-6]).convex_hull
    out["bar_to_drawn_S1_leg_mm"] = {"old": round(oldbar.distance(leg), 4), "new": round(bar.distance(leg), 4)}
    (HERE / "geom_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
