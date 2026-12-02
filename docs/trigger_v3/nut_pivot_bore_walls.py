"""TRIG-14 alternative (c): what moving the nut bore from B z 16.0 to z 17.0 costs in the CAD.

For the nut (NutV2-1, data/cad_snapshots/2026-12-01_asbuilt.json via asbuilt_geometry, every y band) and for each
plate the nut screw passes through (CAD-12 `pivot_pins.nut.bores_along_the_axis`: SliderBody_OutPlateV2-1,
SliderBody_MidPlate2-1/-2, SliderBody_MidPlateV2-1, MirrorSliderBody_MidPlateV2-2; outlines from the CAD-01
trigger-zone envelope `neighbours[*].side_faces_B`, exact lines and arcs, merged): the wall left between a d3.0 hole at
z 16.0 (as built) / z 17.0 and the part's outline and its other loops, and every loop edge within 3 mm of the hole
edge. Frame B, mm. Derived from CAD geometry; nothing simulated.

    python docs/trigger_v3/nut_pivot_bore_walls.py <out.json>
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
X = -185.9867
R_HOLE = 1.5
PLATES = ("SliderBody_MidPlateV2-1", "MirrorSliderBody_MidPlateV2-2", "SliderBody_OutPlateV2-1",
          "SliderBody_MidPlate2-1", "SliderBody_MidPlate2-2")


def _seg_lines(loop, n_arc=720):
    """Every edge of an envelope loop as a point list (lines, arcs through pm, circles, polylines); edges need not be
    chained: only distances and the polygonized face are used."""
    out = []
    for sg in loop["segments"]:
        if sg["type"] == "line":
            out.append(np.array([sg["p0"], sg["p1"]], float))
        elif sg["type"] == "circle":
            t = np.linspace(0, 2 * np.pi, n_arc)
            out.append(np.c_[sg["c"][0] + sg["r"] * np.cos(t), sg["c"][1] + sg["r"] * np.sin(t)])
        elif sg["type"] == "polyline":
            out.append(np.asarray(sg["pts"], float))
        elif sg["type"] == "arc":
            from make_asbuilt_geometry import _envelope_loop_points
            out.append(np.asarray(_envelope_loop_points({"segments": [sg]}, n_arc), float))
        else:
            raise ValueError(sg["type"])
    return out


def _face(loop):
    from shapely.ops import polygonize, unary_union
    from shapely.geometry import MultiLineString
    lines = MultiLineString([LineString(a) for a in _seg_lines(loop) if len(a) > 1])
    import shapely
    polys = list(polygonize(unary_union(shapely.set_precision(lines, 1e-4))))   # loops close to 1e-6 mm: snap
    return lines, (unary_union(polys) if polys else Polygon())


def walls_env(outer, holes, z, own_hole_tol=0.05):
    c = Point(X, z)
    lines, face = _face(outer)
    out = {"to_outline_mm": round(float(lines.distance(c)) - R_HOLE, 4), "inside_outline": bool(face.contains(c))}
    others = []
    for lo in holes:
        hl, hf = _face(lo)
        b = hf.bounds if not hf.is_empty else lines.bounds
        cen = np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2])
        if np.hypot(cen[0] - X, cen[1] - 16.0) < own_hole_tol:
            continue
        w = float(hl.distance(c)) - R_HOLE
        if not hf.is_empty and hf.contains(c):
            w = -w - 2 * R_HOLE
        others.append({"centre_B": [round(float(v), 3) for v in cen], "size_mm": round(float(b[2] - b[0]), 3), "wall_mm": round(w, 4)})
    others.sort(key=lambda o: o["wall_mm"])
    out["other_loops_within_3mm"] = [o for o in others if o["wall_mm"] < 3.0]
    out["least_wall_mm"] = min([out["to_outline_mm"]] + [o["wall_mm"] for o in others]) if out["inside_outline"] else None
    return out


def walls(outer_pts, hole_loops, z, own_hole_tol=0.05):
    c = Point(X, z)
    ring = LineString(np.vstack([outer_pts, outer_pts[:1]]))
    out = {"to_outline_mm": round(float(ring.distance(c)) - R_HOLE, 4),
           "inside_outline": bool(Polygon(outer_pts).buffer(0).contains(c))}
    others = []
    for lo in hole_loops:
        pts = np.asarray(lo, float)
        cen = pts.mean(axis=0)
        if np.hypot(cen[0] - X, cen[1] - 16.0) < own_hole_tol:      # the nut bore itself (as built at z 16)
            continue
        poly = Polygon(pts).buffer(0)
        others.append({"centre_B": [round(float(v), 3) for v in cen], "size_mm": round(float(np.ptp(pts[:, 0])), 3),
                       "wall_mm": round(float(poly.exterior.distance(c) if not poly.contains(c) else -poly.exterior.distance(c)) - R_HOLE, 4)})
    others.sort(key=lambda o: o["wall_mm"])
    out["other_loops_within_3mm"] = [o for o in others if o["wall_mm"] < 3.0]
    out["least_wall_mm"] = min([out["to_outline_mm"]] + [o["wall_mm"] for o in others]) if out["inside_outline"] else None
    return out


def main(out):
    from px2_twin.sims.latch_contact.asbuilt_geometry import load_asbuilt
    res = {"hole_d": 2 * R_HOLE, "x_B": X, "nut": {}, "plates": {}}
    nut = load_asbuilt()["NutV2-1"]
    for y in (0.0, 2.5):
        s = nut.section(y)
        pts = s.outer.points(0.001)
        rem = [r.points(0.001) for r in list(s.removed)] if s.removed else []
        res["nut"][f"y {y}"] = {"band": s.band_key, "z16": walls(pts, rem, 16.0), "z17": walls(pts, rem, 17.0)}
        print("nut", y, res["nut"][f"y {y}"]["z16"]["to_outline_mm"], res["nut"][f"y {y}"]["z17"]["to_outline_mm"], flush=True)
    env = json.loads((ROOT / "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json").read_text(encoding="utf-8"))
    for nb in env["neighbours"]:
        if nb["name"] not in PLATES:
            continue
        for sf in nb["side_faces_B"]:
            outer = next((lo for lo in sf["loops"] if lo["outer"]), None)
            if outer is None:
                continue
            if not _face(outer)[1].buffer(2.0).contains(Point(X, 16.0)):
                continue
            holes = [lo for lo in sf["loops"] if not lo["outer"]]
            key = f"{nb['name']} y {sf['level_mm']}"
            res["plates"][key] = {"z16": walls_env(outer, holes, 16.0), "z17": walls_env(outer, holes, 17.0)}
            r = res["plates"][key]
            print(key, "outline", r["z16"]["to_outline_mm"], r["z17"]["to_outline_mm"], "least", r["z16"]["least_wall_mm"],
                  r["z17"]["least_wall_mm"], [o["wall_mm"] for o in r["z17"]["other_loops_within_3mm"]], flush=True)
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
