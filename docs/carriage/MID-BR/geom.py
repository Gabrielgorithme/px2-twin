"""MID-BR geometry: MidPlateV2's front (CAD mesh), CAD-CARW's stow groove for the as-drawn tooth, bridge ligaments.

    python docs/carriage/MID-BR/geom.py      # -> geom_metrics.json

Sources (read only):
- data/meshes/px2_2026-12-04/px2.glb: SliderBody_MidPlateV2#1 (|y| 3.5-7.5), SliderBody_OutPlateV2#1 (|y| 10.5-12.5),
  FrontSpacer (CAD, tessellated). MidPlateV2 has not changed since that export (CAD-CARW did not touch it).
- inputs/PlateSliderV3_CAD-CARW.STL: the as-drawn carriage plate after CAD-CARW (Gabriel's tooth to x_C 8.0, Chamfer1,
  Fillet8), copied from CAD-CARW's scratch export (part frame). Swept with CAR-W's CAD stow kinematics exactly as
  CAD-CARW's stow_groove.py did (same frame change, same poses, 0.3 mm clearance), so the groove is CAD-CARW's 66.1 mm2.
Frame B: x forward, z up, |y| from the centre plane.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "CAR-W"))

import car_w_study as S  # noqa: E402

STL = HERE / "inputs" / "PlateSliderV3_CAD-CARW.STL"
OUT = HERE / "geom_metrics.json"
CLR = 0.3                       # CAD-CARW / CAR-W groove clearance
Y_INNER = (3.5, 6.2)            # groove band from the inner face (tooth |y| 3.9-5.9 + 0.3)
Y_OUTER = (6.2, 7.5)            # outer layer: only the head's outer part passes there
ARC_C = (-15.192, 0.0)          # front-slot arc centre (CAR-W cad_stow, CAD)
R_SLOT_OUT = 19.1               # outer flank of the curved front slot (CAD mesh)
TH = math.radians(25.82106542051993)   # CAD-CARW stow_groove.py: part model -> Sketch1 -> C


def _model_to_C(X, Y):
    c, s = math.cos(TH), math.sin(TH)
    sx, sy = Y, -X + 6.11
    return c * sx + s * sy, -s * sx + c * sy


def plate_section_C(mesh, absy):
    z = 10.0 - absy
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return Polygon()
    out = Polygon()
    for e in sec.discrete:
        if len(e) > 3:
            out = out.symmetric_difference(Polygon([_model_to_C(p[0], p[1]) for p in e]).buffer(0))
    return out.buffer(0)


def load_all():
    import trimesh
    geo = S.load_mesh()
    plate = trimesh.load(str(STL))
    if plate.bounds[1][2] < 0.01:
        plate.apply_scale(1000.0)
    _, _, (_, _, _, cx) = S.plate_now_C(geo)
    return geo, plate, cx


def groove_polys(geo, plate, cx, clr=CLR, extra_arc_deg=0.0):
    """Swept plate (stow) + clearance, in the inner band and in the outer layer of MidPlateV2 (x-z, frame B)."""
    poses = S.stow_poses(cx)
    if extra_arc_deg > 0:                     # sensitivity: sweep past the CAD stowed pose
        pitch = math.hypot(20.0, 11.0)
        base = math.degrees(math.atan2(11.0, 20.0))
        for ph in np.linspace(104.1, 104.1 + extra_arc_deg, 6)[1:]:
            fx = cx + 17.0 * math.sin(math.radians(ph))
            fz = 17.0 * math.cos(math.radians(ph))
            rx = fx - math.sqrt(pitch ** 2 - (fz - S.PIN_Z) ** 2)
            poses.append((rx, S.PIN_Z, math.degrees(math.atan2(fz - S.PIN_Z, fx - rx)) - base, ("arc", ph)))
    mp = {y: S.xz_section(geo["SliderBody_MidPlateV2#1"], y) for y in (3.95, 5.0, 5.85, 6.6, 7.0, 7.45)}
    out = {}
    for band, ys in (("inner", (3.95, 5.0, 5.85)), ("outer", (6.6, 7.0, 7.45))):
        parts = []
        for y in ys:
            pc = plate_section_C(plate, y)
            if pc.is_empty:
                continue
            sw = unary_union([S.c_to_b(pc, q[0], q[1], q[2]) for q in poses]).buffer(0)
            parts.append(sw.buffer(clr).intersection(mp[y]))
        out[band] = unary_union(parts).buffer(0)
    return out


def front_section(geo, y=5.0, x0=-60.0):
    sec = S.xz_section(geo["SliderBody_MidPlateV2#1"], y).intersection(box(x0, -20, 30, 30))
    if hasattr(sec, "geoms"):
        sec = max(sec.geoms, key=lambda g: g.area)
    return sec


def cutout_edge(sec):
    """The rear edge of the top cut-out (open at z 23 between x -9.0 and 1.7): the bridge's outer edge."""
    ext = np.asarray(sec.exterior.coords)
    sel = ext[(ext[:, 0] > -9.2) & (ext[:, 0] < 4.6) & (ext[:, 1] > 10.6) & (ext[:, 1] < 23.01)]
    # keep the rear wall only: points left of the cut-out bottom, on the descending curve
    return sel


def ligaments(sec, groove_outer=None, n=181):
    """Narrowest in-plane width of the bridge band: from the slot's outer flank (R19.1 about ARC_C) out to the
    cut-out (or the outer-layer groove), along radial lines between 10 and 70 deg from vertical."""
    solid = sec if groove_outer is None else sec.difference(groove_outer)
    rows = []
    for ph in np.linspace(5.0, 75.0, n):
        u = np.array([math.sin(math.radians(ph)), math.cos(math.radians(ph))])
        p0 = np.array(ARC_C) + (R_SLOT_OUT + 0.02) * u
        ray = LineString([tuple(p0), tuple(np.array(ARC_C) + 40.0 * u)])
        hit = ray.intersection(solid)
        segs = [g for g in getattr(hit, "geoms", [hit]) if not g.is_empty and g.length > 1e-6]
        if not segs:
            rows.append((ph, 0.0))
            continue
        first = min(segs, key=lambda g: Point(p0).distance(g))
        rows.append((ph, first.length if Point(p0).distance(first) < 0.05 else 0.0))
    return rows


def main():
    geo, plate, cx = load_all()
    res = {"task": "MID-BR", "arc_centre_x_B": round(cx, 3)}
    g = groove_polys(geo, plate, cx)
    res["groove"] = {"inner_band_y": Y_INNER, "inner_mm2": round(g["inner"].area, 2),
                     "inner_bounds_B": [round(v, 2) for v in g["inner"].bounds],
                     "outer_layer_y": Y_OUTER, "outer_mm2": round(g["outer"].area, 3),
                     "outer_bounds_B": [round(v, 2) for v in g["outer"].bounds] if not g["outer"].is_empty else None,
                     "check": "CAD-CARW stow_groove_out.json: 66.14 mm2 inner, 2.07 outer (y 7.0-7.45)"}
    # prismatic check of the front region (x > -60) across the plate thickness
    areas = {y: round(front_section(geo, y).area, 2) for y in (3.6, 4.5, 5.0, 6.0, 7.0, 7.4)}
    res["front_section_area_by_y_mm2"] = areas
    sec = front_section(geo)
    lig = ligaments(sec)
    lig_g = ligaments(sec, g["outer"])
    k = int(np.argmin([w for _, w in lig]))
    k2 = int(np.argmin([w for _, w in lig_g]))
    res["bridge"] = {
        "definition": "band between the curved front slot's outer flank (R19.1 about the arc centre) and the top "
                      "cut-out; ties the top strip (z 19.1-23.0) to the front block (screws at B (10.3, 18.0), (9.5, 1.0))",
        "min_width_as_drawn_mm": round(lig[k][1], 3), "at_deg_from_vertical": round(lig[k][0], 1),
        "min_width_with_outer_groove_mm": round(lig_g[k2][1], 3), "at_deg_g": round(lig_g[k2][0], 1),
        "width_profile": [[round(a, 1), round(w, 2)] for a, w in lig[::10]],
        "thickness_mm": 4.0, "web_left_under_groove_mm": round(Y_OUTER[1] - Y_INNER[1], 2)}
    # sweep past the stowed pose (rear pin has 1.0 mm left in its slot, CAD-GAB2): groove growth
    g2 = groove_polys(geo, plate, cx, extra_arc_deg=3.0)
    res["groove_sens_past_stow_3deg"] = {"inner_mm2": round(g2["inner"].area, 2), "outer_mm2": round(g2["outer"].area, 3)}
    # OutPlateV2's front (for the load-share question): its top strip and bridge
    so = S.xz_section(geo["SliderBody_OutPlateV2#1"], 11.5).intersection(box(-60, -20, 30, 30))
    if hasattr(so, "geoms"):
        so = max(so.geoms, key=lambda q: q.area)
    res["OutPlateV2_front_area_mm2"] = round(so.area, 2)
    res["OutPlateV2_bridge_min_width_mm"] = round(min(w for _, w in ligaments(so) if w > 0), 3)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
