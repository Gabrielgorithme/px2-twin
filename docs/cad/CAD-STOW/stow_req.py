"""CAD-STOW: the regions the stow cut-outs must contain (frame B, x-z), from MID-BR's sweep, at the acceptance clearance.

    python docs/cad/CAD-STOW/stow_req.py      # -> scratch/cad_stow/req.json (WKT, not committed)

Same sweep as MID-BR (`docs/carriage/MID-BR/geom.py`: as-drawn PlateSliderV3 STL, CAD stow kinematics) at 0.30 mm,
plus MID-BR's fin trim, plus the FrontSpacer sweep at 0.30 mm (MID-BR drew it at CAR-W's 0.50).
Labels: CAD geometry (mesh), CAD stow kinematics; clearance 0.30 from the acceptance.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MB = ROOT / "docs" / "carriage" / "MID-BR"
sys.path.insert(0, str(MB))
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "CAR-W"))

import car_w_study as S  # noqa: E402
import fin_trim  # noqa: E402
import geom  # noqa: E402

OUT = ROOT / "scratch" / "cad_stow" / "req.json"
YS_FS = (7.6, 7.8, 8.1, 8.5, 9.05, 9.6, 9.95, 10.3)


def main():
    geo, plate, cx = geom.load_all()
    g = geom.groove_polys(geo, plate, cx, clr=0.3)
    fin = fin_trim.fin_region(geo, g["inner"])
    mat_in = unary_union([geom.front_section(geo, y, -60) for y in (3.95, 5.0, 5.85)])
    mat_out = unary_union([geom.front_section(geo, y, -60) for y in (6.6, 7.0, 7.45)])
    poses = S.stow_poses(cx)
    fs = {y: S.xz_section(geo["FrontSpacer#1"], y) for y in YS_FS}
    parts = []
    for y in YS_FS:
        pc = geom.plate_section_C(plate, y)
        if pc.is_empty:
            continue
        sw = unary_union([S.c_to_b(pc, q[0], q[1], q[2]) for q in poses]).buffer(0)
        parts.append(sw.buffer(0.3).intersection(fs[y]))
    fsreq = unary_union(parts).buffer(0)
    parts05 = []
    for y in YS_FS:
        pc = geom.plate_section_C(plate, y)
        if pc.is_empty:
            continue
        sw = unary_union([S.c_to_b(pc, q[0], q[1], q[2]) for q in poses]).buffer(0)
        parts05.append(sw.buffer(0.5).intersection(fs[y]))
    fsreq05 = unary_union(parts05).buffer(0)
    last = poses[-1]
    res = dict(arc_centre_x=cx, stow_end_pose=[last[0], last[1], last[2]],
               inner=g["inner"].wkt, outer=g["outer"].wkt, fin=fin.wkt, mat_in=mat_in.wkt, mat_out=mat_out.wkt,
               fs_req=fsreq.wkt, fs_req05=fsreq05.wkt, fs_sec=fs[9.05].wkt)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res), encoding="utf-8", newline="\n")
    print({k: round(v, 3) for k, v in dict(inner=g["inner"].area, outer=g["outer"].area, fin=fin.area,
                                            fs=fsreq.area).items()}, "cx", cx, "end", last[:3])


if __name__ == "__main__":
    main()
