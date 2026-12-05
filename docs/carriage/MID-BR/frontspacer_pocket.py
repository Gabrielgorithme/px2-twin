"""MID-BR: the FrontSpacer tuck-in pocket for the as-drawn carriage plate (CAD-CARW STL), CAR-W's method.

    python docs/carriage/MID-BR/frontspacer_pocket.py      # -> frontspacer_pocket.json

CAR-W (car_w_study.py) swept its design outline of the lane's new front corner, +0.5 mm, against the FrontSpacer
section at |y| 9.05. Here the as-drawn PlateSliderV3 (inputs/PlateSliderV3_CAD-CARW.STL, part frame converted as in
geom.py) is swept with the same CAD stow poses at several |y| across the FrontSpacer (7.5-10.5), so the pocket is the
union over its thickness. Labels: CAD geometry (mesh), CAD stow kinematics, clearance 0.5 assumed (CAR-W).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "carriage" / "CAR-W"))

import car_w_study as S  # noqa: E402
import geom  # noqa: E402

CLR = 0.5
YS = (7.6, 7.8, 8.1, 8.5, 9.05, 9.6, 9.95, 10.3)


def main():
    geo, plate, cx = geom.load_all()
    poses = S.stow_poses(cx)
    fs = {y: S.xz_section(geo["FrontSpacer#1"], y) for y in YS}
    per_y, parts = {}, []
    for y in YS:
        pc = geom.plate_section_C(plate, y)
        if pc.is_empty:
            per_y[str(y)] = 0.0
            continue
        sw = unary_union([S.c_to_b(pc, q[0], q[1], q[2]) for q in poses]).buffer(0)
        p = sw.buffer(CLR).intersection(fs[y])
        per_y[str(y)] = round(p.area, 2)
        parts.append(p)
    pocket = unary_union(parts).buffer(0)
    sec = fs[9.05]
    holes = [(Polygon(i).centroid, (Polygon(i).area / 3.14159) ** 0.5) for i in getattr(sec, "interiors", [])]
    pieces = [g for g in getattr(pocket, "geoms", [pocket]) if g.area > 0.01]
    rest = sec.difference(pocket)
    out = dict(task="MID-BR", clearance_mm=CLR, area_mm2_by_y=per_y, pocket_mm2=round(pocket.area, 2),
               pocket_bounds_B=[round(v, 2) for v in pocket.bounds],
               pieces=[dict(area=round(g.area, 2), bounds=[round(v, 2) for v in g.bounds],
                            outline_B=[[round(a, 2), round(b, 2)] for a, b in g.simplify(0.05).exterior.coords])
                       for g in pieces],
               depth_x_from_rear_face_mm=round(pocket.bounds[2] - sec.bounds[0], 2),
               wall_to_screw_holes_mm=[round(pocket.distance(c.buffer(r)), 2) for c, r in holes],
               screw_holes_B=[[round(c.x, 2), round(c.y, 2), round(2 * r, 2)] for c, r in holes],
               frontspacer_area_before_after_mm2=[round(sec.area, 1), round(rest.area, 1)],
               car_w_value="34.1 mm2, B x 6.40-10.85, z 1.51-17.23, walls 1.15 / 1.33 to the screw holes")
    (HERE / "frontspacer_pocket.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "pieces"}, indent=1))
    for g in out["pieces"]:
        print(g["area"], g["bounds"], len(g["outline_B"]))


if __name__ == "__main__":
    main()
