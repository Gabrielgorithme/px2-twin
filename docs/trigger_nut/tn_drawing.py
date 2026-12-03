"""TRIG-NUT follow-up: CAD-D1 drawing table and corner list of the one-piece hardened-steel nut (no insert).

CAD-D format (docs/cad/CAD-D/trigfix_lines_arcs.json): frame B, rest pose, closed chain of lines and arcs, each row
start_B / end_B (+ centre_B, R, ccw, sweep_deg for arcs), same order and direction as CAD-D's nut table.
Rows:
  * exact design primitives where the steel nut differs from CAD-D's fit or from the insert: end-back chamfer, outboard
    nose end, catch edge R0.1, catch face (TRIG-MFG insert rows, docs/trigger_mfg/drawing_table.json, unchanged lines),
    riser fillet R1.0, riser line, blend R1.0, tip-end fillet R0.15 (tn_geom.SteelNutT);
  * CAD-D's fitted rows 9 (trimmed at the blend), 10-58, 59 (trimmed at the tip fillet) everywhere else (fit within
    0.005 mm of the TRIG-FIX spec polygon; snap rules of docs/cad/CAD-D.md section 3.1 apply).
CAD-D rows 1-8 are replaced (old chamfer/nose fit, catch face, 0.40 riser, short line and the R1.05 boss-flank scallop).
Checks: closure, G1 at every new joint, Hausdorff and area against the FE outline (tn_geom.SteelNutT).
Corner list: every joint whose tangent turns by more than 2 deg, and every concave arc, classified (convex edge / internal
corner), with the wire-EDM rule (internal radius >= wire radius + spark gap; the R0.15 needs a wire <= Ø0.25).

    python docs/trigger_nut/tn_drawing.py      -> docs/trigger_nut/tn_drawing_table.json
Geometry: design values (assumed); nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (HERE, ROOT / "docs" / "trigger_mfg"):
    sys.path.insert(0, str(q))

import nut_geom as NG  # noqa: E402
import tn_geom as TG  # noqa: E402

CADD = ROOT / "docs" / "cad" / "CAD-D" / "trigfix_lines_arcs.json"
OUT = HERE / "tn_drawing_table.json"
PIV_B = (-185.9867, 16.0)


def B(p):
    return [round(float(x), 4) for x in NG.to_B(*p)]


def line(p0, p1, feat):
    return {"type": "line", "start_B": B(p0), "end_B": B(p1), "feature": feat}


def arc(p0, p1, c, r, feat, ccw=None):
    s, e, cc = np.array(B(p0)), np.array(B(p1)), np.array(NG.to_B(*c))
    a0 = math.atan2(*(s - cc)[::-1])
    a1 = math.atan2(*(e - cc)[::-1])
    sw = math.degrees(a1 - a0)
    if ccw is None:
        sw = (sw + 180) % 360 - 180
    elif ccw:
        sw = sw % 360
    else:
        sw = -((-sw) % 360)
    return {"type": "arc", "start_B": B(p0), "end_B": B(p1), "centre_B": [round(float(x), 4) for x in cc],
            "R": round(float(r), 4), "ccw": bool(sw > 0), "sweep_deg": round(sw, 2), "feature": feat}


def rows():
    cadd = json.loads(CADD.read_text(encoding="utf-8"))["parts"]["nut"]["segments"]
    cb, b1, b2 = TG.blend_points()
    ct, t1, t2 = TG.tip_points()
    a, nb = TG.CHAMFER                                      # a: nose end of the chamfer, nb: tip corner
    S_OUT, R_E = NG.S_OUT, NG.R_EDGE
    rc = np.array([TG.S_RISER + TG.R_RISER, -TG.R_RISER])  # riser fillet centre
    out = [
        line(t1, a, "end-back chamfer 0.25 x 45 deg (from the tip fillet tangent)"),
        line(a, (S_OUT, R_E), "outboard nose end"),
        arc((S_OUT, R_E), (S_OUT - R_E, 0.0), (S_OUT - R_E, R_E), R_E, "catch edge R0.1 (convex)"),
        line((S_OUT - R_E, 0.0), (TG.S_RISER + TG.R_RISER, 0.0), "catch face (flat, ground/skimmed)"),
        arc((TG.S_RISER + TG.R_RISER, 0.0), (TG.S_RISER, -TG.R_RISER), rc, TG.R_RISER, "riser fillet R1.0 (concave)"),
        line((TG.S_RISER, -TG.R_RISER), b1, "riser line (fills the old R1.05 scallop flush)"),
        arc(b1, b2, cb, TG.R_BLEND, "blend R1.0, riser line to boss arc (concave)"),
    ]
    r9 = cadd[8]
    c9 = NG.to_loc(r9["centre_B"])
    out.append(arc(b2, NG.to_loc(r9["end_B"]), c9, r9["R"], "boss-flank arc (CAD-D row 9, trimmed at the blend)",
                   ccw=r9["ccw"]))
    for i in range(9, 58):
        g = dict(cadd[i])
        g["feature"] = f"CAD-D row {i + 1} unchanged"
        out.append(g)
    r59 = cadd[58]
    out.append(arc(NG.to_loc(r59["start_B"]), t2, NG.to_loc(r59["centre_B"]), r59["R"],
                   "tip-floor corner R0.1 (CAD-D row 59, trimmed at the tip fillet)", ccw=r59["ccw"]))
    out.append(arc(t2, t1, ct, TG.R_TIP, "tip-end fillet R0.15 (concave)"))
    for k, g in enumerate(out):
        g["#"] = k + 1
    return out


def tangent(g, at_end):
    p = np.array(g["end_B"] if at_end else g["start_B"])
    if g["type"] == "line":
        d = np.array(g["end_B"]) - np.array(g["start_B"])
        return d / np.linalg.norm(d)
    r = p - np.array(g["centre_B"])
    t = np.array([-r[1], r[0]]) if g["sweep_deg"] > 0 else np.array([r[1], -r[0]])
    return t / np.linalg.norm(t)


def densify(rs, step=0.01):
    pts = []
    for g in rs:
        if g["type"] == "line":
            p0, p1 = np.array(g["start_B"]), np.array(g["end_B"])
            n = max(2, int(np.linalg.norm(p1 - p0) / step))
            pts += [p0 + (p1 - p0) * k / n for k in range(n)]
        else:
            c, R = np.array(g["centre_B"]), g["R"]
            a0 = math.atan2(*(np.array(g["start_B"]) - c)[::-1])
            sw = math.radians(g["sweep_deg"])
            n = max(2, int(abs(sw) * R / step))
            pts += [c + R * np.array([math.cos(a0 + sw * k / n), math.sin(a0 + sw * k / n)]) for k in range(n)]
    return pts


def checks(rs):
    from shapely.geometry import Polygon
    gaps = [round(float(np.linalg.norm(np.array(rs[k]["end_B"]) - np.array(rs[(k + 1) % len(rs)]["start_B"]))), 5)
            for k in range(len(rs))]
    poly = Polygon(densify(rs)).buffer(0)
    fe = Polygon([NG.to_B(*p) for p in TG.SteelNutT().outline.exterior.coords]).buffer(0)
    corners = []
    for k in range(len(rs)):
        g0, g1 = rs[k], rs[(k + 1) % len(rs)]
        t0, t1 = tangent(g0, True), tangent(g1, False)
        turn = math.degrees(math.atan2(t0[0] * t1[1] - t0[1] * t1[0], t0 @ t1))
        if abs(turn) > 2.0:
            corners.append({"between_rows": [g0["#"], g1["#"]], "at_B": g0["end_B"], "turn_deg": round(turn, 1)})
    orient = 1 if Polygon(densify(rs)).exterior.is_ccw else -1
    for c in corners:   # chain CCW: a left turn is convex
        c["kind"] = "convex edge (sharp: break 0.05-0.1 unless a latch face)" if orient * c["turn_deg"] > 0 else \
            "INTERNAL sharp corner"
    conc = [{"row": g["#"], "R": g["R"], "feature": g.get("feature")} for g in rs
            if g["type"] == "arc" and orient * g["sweep_deg"] < 0]
    return {"closure_gap_max_mm": max(gaps), "area_drawing_mm2": round(poly.area, 4), "area_fe_mm2": round(fe.area, 4),
            "hausdorff_vs_fe_mm": round(poly.hausdorff_distance(fe), 4), "joints_turning_over_2deg": corners,
            "concave_arcs": conc, "chain_ccw": orient == 1}


def main():
    rs = rows()
    ck = checks(rs)
    res = {"doc": __doc__.split("\n\n")[0], "pivot_bore": {"centre_B": list(PIV_B), "D": "3.000 H7 (+0.010/0)"},
           "rows": rs, "checks": ck}
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(ck, indent=1))
    for g in rs[:9] + rs[-2:]:
        print(g)


if __name__ == "__main__":
    main()
