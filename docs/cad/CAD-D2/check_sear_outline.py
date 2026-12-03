"""CAD-D2: check the Sear plates as read back from SolidWorks against the CAD-D frame-B table.

Input: docs/cad/CAD-D2/sear_readback.json (sketch segments of Sketch1 = centre plate and CheekSketch = cheeks, part
sketch coordinates in mm, read through the MCP after saving). Sketch (u, v) -> frame B at the TRIG-FIX rest pose:
x = Sx + v, z = Sz - u (the part's assembly orientation with the rest-pose angle; S = sear pivot).
The table's sear outline (docs/cad/CAD-D/trigfix_lines_arcs.json) is the union of the centre plate, the cheeks, the
Ø6 roller and the Ø3 nose dowel, so the same union is built from the CAD and the two boundaries are compared.
Run: python docs/cad/CAD-D2/check_sear_outline.py
"""
import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STEP = 0.002  # mm


def _arc_pts(c, r, a, b, ccw):
    a0 = math.atan2(a[1] - c[1], a[0] - c[0])
    a1 = math.atan2(b[1] - c[1], b[0] - c[0])
    sw = (a1 - a0) % (2 * math.pi)
    if not ccw:
        sw = sw - 2 * math.pi
    n = max(4, int(abs(sw) * r / STEP))
    return [c + r * np.array([math.cos(a0 + sw * t), math.sin(a0 + sw * t)]) for t in np.linspace(0, 1, n, endpoint=False)]


def _chain(segs):
    """Order open segments (lines and arcs) into one closed loop, densified."""
    segs = [dict(s) for s in segs]
    loop = [segs.pop(0)]
    end = np.array(loop[0]["b"])
    while segs:
        for i, s in enumerate(segs):
            if np.allclose(s["a"], end, atol=1e-6):
                loop.append(segs.pop(i)); end = np.array(loop[-1]["b"]); break
            if np.allclose(s["b"], end, atol=1e-6):
                s = segs.pop(i); s["a"], s["b"] = s["b"], s["a"]; s["rev"] = not s.get("rev", False)
                loop.append(s); end = np.array(s["b"]); break
        else:
            raise ValueError("open contour")
    pts = []
    for s in loop:
        a, b = np.array(s["a"]), np.array(s["b"])
        if s["t"] == "line":
            n = max(2, int(np.linalg.norm(b - a) / STEP))
            pts += [a + (b - a) * t for t in np.linspace(0, 1, n, endpoint=False)]
        else:
            ccw = (s["dir"] == 1) != s.get("rev", False)   # ISketchArc.GetRotationDir: 1 = CCW
            pts += _arc_pts(np.array(s["c"]), s["r"], a, b, ccw)
    return Polygon(pts)


def _to_B(seg, S):
    f = lambda p: [S[0] + p[1], S[1] - p[0]]
    out = dict(seg, a=f(seg["a"]), b=f(seg["b"]))
    if "c" in seg:
        out["c"] = f(seg["c"])
    return out


def main():
    rb = json.loads((HERE / "sear_readback.json").read_text())
    tbl = json.loads((ROOT / "docs/cad/CAD-D/trigfix_lines_arcs.json").read_text())["parts"]["sear"]
    S = tbl["pivot_B"]
    plates = {}
    holes = {}
    for name, key in (("centre", "Sketch1"), ("cheek", "CheekSketch")):
        segs = [_to_B(s, S) for s in rb["sketches"][key]["segs"]]
        plates[name] = _chain([s for s in segs if s["t"] != "circle"])
        holes[name] = [(s["c"], s["r"]) for s in segs if s["t"] == "circle"]
    axle = [c for c, r in holes["centre"] if abs(r - 1.0) < 1e-9][0]
    nose = [c for c, r in holes["cheek"] if abs(r - 1.5) < 1e-9 and np.hypot(c[0] - S[0], c[1] - S[1]) > 1][0]
    U = unary_union([plates["centre"], plates["cheek"], Point(*axle).buffer(3.0, quad_segs=512), Point(*nose).buffer(1.5, quad_segs=512)])
    T = _chain([{"t": s["type"], "a": s["start_B"], "b": s["end_B"], "c": s.get("centre_B"), "r": s.get("R"),
                 "dir": 1 if s.get("ccw", True) else -1} for s in tbl["segments"]])
    res = {"hausdorff_union_vs_table_mm": round(U.exterior.hausdorff_distance(T.exterior), 4),
           "area_union_mm2": round(U.area, 3), "area_table_mm2": round(T.area, 3),
           "axle_B": [round(v, 4) for v in axle], "nose_dowel_B": [round(v, 4) for v in nose],
           "centre_plate_area_mm2": round(plates["centre"].area, 4), "cheek_area_mm2": round(plates["cheek"].area, 4)}
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
