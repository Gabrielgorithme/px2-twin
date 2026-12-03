"""TRIG-MFG: every internal (concave) corner of the nut, trigger halves and sear profiles, seen along the pivot axis.

Two independent passes per part:
  1. morphological closing of the 7075 (or 4140) region with a disc of R 0.59 and R 1.09: the area a Ø1 / Ø2 end mill
     cannot reach. Zero (above polygon-facet noise, depth < 0.002 mm) means no corner tighter than the rule anywhere,
     whatever the list below says;
  2. the explicit list: concave arcs and concave kinks of the drawn lines-and-arcs (docs/cad/CAD-D/trigfix_lines_arcs.json
     for the outer outlines, docs/trigger_mfg/nut_geom.py / block_geom.py for the new pockets), with radius and tool.
A concave kink (two drawn elements meeting at an angle) is cut by the tool as a blend: the deviation from the drawn kink
is R (1 / cos(theta / 2) - 1); kinks under 20 deg get a tangent R1.1 blend in the sketch (deviation <= 0.017 mm).

    python docs/trigger_mfg/corner_list.py   -> docs/trigger_mfg/corner_list.json
Geometry only (from the drawing tables); nothing simulated or measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import block_geom as BG  # noqa: E402
import corners_scan as CS  # noqa: E402
import nut_geom as NG  # noqa: E402

OUT = HERE / "corner_list.json"
SPEC = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_spec.json").read_text())


def closing(poly, r):
    D = poly.buffer(r, quad_segs=96).buffer(-r, quad_segs=96).difference(poly)
    rows = []
    for q in getattr(D, "geoms", [D]):
        if q.area < 2e-4:
            continue
        dep = max(Point(p).distance(poly.exterior) for p in q.exterior.coords)
        if dep < 0.002:
            continue
        rows.append({"area_mm2": round(q.area, 4), "depth_mm": round(dep, 3), "B_box": [round(x, 2) for x in q.bounds]})
    return rows


def tool_for(R):
    return "Ø2 end mill" if R >= 1.1 - 1e-6 else ("Ø1 end mill" if R >= 0.6 - 1e-6 else "below R0.6")


def fitted(part, skip=()):
    """Concave arcs and kinks of the fitted outer outline (segment numbers as in trigfix_lines_arcs.md)."""
    _, rows = CS.scan(part)
    out = []
    for r in rows:
        seg = r[0]
        if any(str(seg).split("/")[0] == str(s) for s in skip):
            continue
        if r[1] == "arc":
            out.append({"seg": seg, "kind": "concave arc", "R": round(r[2], 4), "sweep_deg": round(abs(r[6]), 1),
                        "start_B": r[3], "end_B": r[4], "tool": tool_for(r[2])})
        else:
            th = abs(r[6])
            out.append({"seg": seg, "kind": "concave kink", "angle_deg": th, "at_B": r[3],
                        "dev_R0.6_mm": round(0.6 * (1 / math.cos(math.radians(th / 2)) - 1), 4),
                        "dev_R1.1_mm": round(1.1 * (1 / math.cos(math.radians(th / 2)) - 1), 4)})
    return out


def main():
    res = {}
    # nut: 7075 region with the design-B pocket, frame B
    ins, nut = NG.bodies(NG.NEWB)
    nutB = Polygon([NG.to_B(*p) for p in nut.exterior.coords]).buffer(0)
    pocket = [{"feature": t, "type": k, "R": round(r, 4) if r else None,
               "start_B": [round(float(x), 4) for x in NG.to_B(*p0)], "end_B": [round(float(x), 4) for x in NG.to_B(*p1)]}
              for k, p0, p1, c, r, t in NG.pocket_outline_b(NG.NEWB).prims if t]
    res["nut"] = {"closing_R0.59": closing(nutB, 0.59), "closing_R1.09": closing(nutB, 1.09),
                  "outer_outline": fitted("nut"), "pocket": pocket}
    # trigger halves: 7075 body with the pin-variant block pocket
    blade, body = BG.geometry("pin")
    res["trigger"] = {"closing_R0.59": closing(body, 0.59), "closing_R1.09": closing(body, 1.09),
                      "outer_outline": fitted("trigger", skip=range(1, 9))}
    # sear (4140, outsourced): its own outline
    xy = np.asarray(SPEC["profiles_rel_B"]["sear"], float) + np.asarray(SPEC["pivots_B"]["sear"], float)
    sear = Polygon(xy).buffer(0)
    res["sear"] = {"closing_R0.59": closing(sear, 0.59), "closing_R0.49": closing(sear, 0.49),
                   "outer_outline": fitted("sear")}
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for part, r in res.items():
        print(part, {k: v for k, v in r.items() if k.startswith("closing")})


if __name__ == "__main__":
    main()
