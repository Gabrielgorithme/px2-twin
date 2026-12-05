"""MID-BR: drawable outlines for CAD-STOW (frame B, x-z), with Gabriel's flat-milling check (tool axis along y).

    python docs/carriage/MID-BR/groove_outline.py      # -> groove_outline.json

1. MidPlateV2 groove (inner face, |y| 3.50-6.20, floor at |y| 6.20): the as-drawn tooth's stow sweep + 0.3 (geom.py,
   = CAD-CARW's 66.1 mm2), merged with the air it opens into (slot, MidPocket, above the body top z 23.0), then
   with the knife-edge fin trimmed (fin_trim.py: full-depth material left between groove and slot narrower than
   1.0 mm is removed), then rounded so a Ø2 end mill (r 1.0, corners drawn R1.1) reaches every point: the pocket outline is the opening of
   (sweep U air) by r 1.1 plus r-1.1 discs over what that misses. Reported: outline vertices simplified to 0.05 mm
   (kept outside the sweep), the extra material it removes beyond the sweep, and the part of the outline that runs
   in material (the only part that matters for drawing).
2. Outer-layer through-cut (|y| 6.20-7.50 and the IgliCoating on it): the head's outer sweep + 0.3 (2.31 mm2), drawn
   as a local enlargement of the through MidPocket, same Ø2 rule.
3. FrontSpacer tuck-in notch (frontspacer_pocket.py): through its thickness, same Ø2 rule, air behind x 6.40.
Labels: CAD geometry (mesh), CAD stow kinematics, clearances assumed (CAR-W / CAD-CARW).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from shapely.geometry import box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "carriage" / "CAR-W"))

import car_w_study as S  # noqa: E402
import geom  # noqa: E402

R_TOOL = 1.1


def machinable(cut, material, r=R_TOOL, step=0.04):
    """Smallest simple superset of `cut` a radius-r tool reaches, the tool free to run in the air (not material).
    Each piece of `cut` the tool misses gets one radius-r disc (a tool position) that covers it, placed where it
    removes the least extra material (grid search of the centre)."""
    import numpy as np
    from shapely.geometry import Point
    air = box(-60, -20, 30, 40).difference(material)
    U = cut.union(air)
    reach = U.buffer(-r).buffer(r)
    miss = cut.difference(reach)
    discs = []
    pieces = []
    for q in [q for q in getattr(miss, "geoms", [miss]) if q.area > 1e-6]:
        if q.minimum_rotated_rectangle.length / 2 < 1.6 * r:        # small: one disc
            pieces.append(q)
            continue
        bx0, bz0, bx1, bz1 = q.bounds                              # large: split into 0.6 mm cells
        for gx in np.arange(bx0, bx1, 0.6):
            for gz in np.arange(bz0, bz1, 0.6):
                c = q.intersection(box(gx, gz, gx + 0.6, gz + 0.6))
                pieces += [w for w in getattr(c, "geoms", [c]) if w.area > 1e-6]
    for piece in pieces:
        x0, z0, x1, z1 = piece.buffer(r).bounds
        best = None
        for cx_ in np.arange(x0, x1, step):
            for cz_ in np.arange(z0, z1, step):
                d = Point(cx_, cz_).buffer(r, 64)
                if not d.buffer(1e-6).contains(piece):
                    continue
                cost = d.difference(U).area
                if best is None or cost < best[0]:
                    best = (cost, d)
        discs.append(best[1])
    P = unary_union([U] + discs)
    reach2 = P.buffer(-r * 0.999).buffer(r * 0.999)
    left = cut.difference(reach2).area
    assert left < 2e-3, f"still unreachable {left}"
    pocket = reach2.intersection(material).union(cut).buffer(0)
    return pocket, round(miss.area, 3), round(pocket.difference(cut).area, 3)


def summary(p, ref):
    pieces = [g for g in getattr(p, "geoms", [p]) if g.area > 0.01]
    out = []
    for g in pieces:
        s = g.buffer(0.05, join_style=2).simplify(0.05)
        assert s.contains(g.buffer(-1e-6)), "simplified outline cuts into the sweep"
        out.append(dict(area_mm2=round(g.area, 2), bounds_B=[round(v, 2) for v in g.bounds],
                        outline_B=[[round(a, 2), round(b, 2)] for a, b in s.exterior.coords]))
    return out


def main():
    geo, plate, cx = geom.load_all()
    g = geom.groove_polys(geo, plate, cx)
    mat_in = unary_union([geom.front_section(geo, y, -60) for y in (3.95, 5.0, 5.85)])
    mat_out = unary_union([geom.front_section(geo, y, -60) for y in (6.6, 7.0, 7.45)])
    import fin_trim
    fin = fin_trim.fin_region(geo, g["inner"])
    gi, miss_i, extra_i = machinable(g["inner"].union(fin).buffer(0), mat_in)
    go, miss_o, extra_o = machinable(g["outer"], mat_out)
    fs_sec = S.xz_section(geo["FrontSpacer#1"], 9.05)
    fsj = json.loads((HERE / "frontspacer_pocket.json").read_text(encoding="utf-8"))
    from shapely.geometry import Polygon
    fsp = unary_union([Polygon(p["outline_B"]) for p in fsj["pieces"]]).intersection(fs_sec)
    gf, miss_f, extra_f = machinable(fsp, fs_sec)
    out = dict(task="MID-BR", tool_corner_radius_mm=R_TOOL,
               groove_inner=dict(sweep_mm2=round(g["inner"].area, 2), fin_trim_mm2=round(fin.area, 2),
                                 pocket_mm2=round(gi.area, 2),
                                 unreachable_before_rounding_mm2=miss_i, extra_beyond_sweep_mm2=extra_i,
                                 y_band=[3.5, 6.2], pieces=summary(gi, g["inner"])),
               outer_through=dict(sweep_mm2=round(g["outer"].area, 3), pocket_mm2=round(go.area, 2),
                                  unreachable_before_rounding_mm2=miss_o, extra_beyond_sweep_mm2=extra_o,
                                  y_band=[6.2, 7.5], pieces=summary(go, g["outer"])),
               frontspacer_notch=dict(pocket_mm2=round(gf.area, 2), unreachable_before_rounding_mm2=miss_f,
                                      extra_beyond_sweep_mm2=extra_f, pieces=summary(gf, fsp),
                                      wall_to_screw_holes_mm=[round(gf.distance(
                                          Polygon(i)), 2) for i in fs_sec.interiors]))
    (HERE / "groove_outline.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    for k in ("groove_inner", "outer_through", "frontspacer_notch"):
        v = out[k]
        print(k, {kk: vv for kk, vv in v.items() if kk != "pieces"},
              [(p["area_mm2"], p["bounds_B"], len(p["outline_B"])) for p in v["pieces"]])


if __name__ == "__main__":
    main()
