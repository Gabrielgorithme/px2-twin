"""SEAR-EDGE s2: ledge width at each of the 28 concave centre/cheek step edges, measured against the other layer's
outline taken from a section through the middle of that layer (y_B +-1.75 centre, +-4.4 cheek; sect.py), not the
outer-face edges session 1 used (those include the pivot-boss circle and gave false 0.05 mm ledges).
    python docs/cad/SEAR-EDGE/s2/ledge_poly.py   -> docs/cad/SEAR-EDGE/s2/ledges_s2.json
Labels: measured (CAD STEP docs/fe/inputs/Sear_2026-12-20.step)."""
import gmsh, json, math
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import polygonize, unary_union
S = json.load(open("scratch/se/sect2.json"))
def poly(segs):
    res = None
    for p in sorted(polygonize(unary_union([LineString(s) for s in segs])), key=lambda p: -p.area):
        res = p if res is None else res.symmetric_difference(p)
    return res.buffer(0)
P = {("+", "centre"): poly(S["1.75"]), ("+", "cheek"): poly(S["4.4"]), ("-", "centre"): poly(S["-1.75"]), ("-", "cheek"): poly(S["-4.4"])}
c0 = math.cos(math.radians(2.7907889)); s0 = math.sin(math.radians(2.7907889)); T = (-195.432737, 5.249998, 9.590099)
E = [e for e in json.load(open("docs/cad/SEAR-EDGE/layer_edges.json")) if e["kind"] == "concave"]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes("docs/fe/inputs/Sear_2026-12-20.step"); gmsh.model.occ.synchronize()
# holes through the cheek layer (centres measured on the twin, FE-SEAR-1219 latched.py; radii from the CAD sketches)
HOLES = [((-191.8661, 15.0235), 1.5), ((-202.2730, 0.9687), 1.0), ((-195.4327, 9.5901), 1.5), ((-198.0849, 6.7358), 0.75)]
rows = []
for i, e in enumerate(E):
    h = "+" if e["B"][1] > 0 else "-"
    lo, hi = gmsh.model.getParametrizationBounds(1, e["curve"])
    Q = np.array(gmsh.model.getValue(1, e["curve"], list(np.linspace(lo[0], hi[0], 41)[1:-1]))).reshape(-1, 3)
    B = np.c_[-c0 * Q[:, 0] - s0 * Q[:, 1] + T[0], s0 * Q[:, 0] - c0 * Q[:, 1] + T[2]]
    dc = [P[(h, "centre")].exterior.distance(Point(b)) if False else P[(h, "centre")].boundary.distance(Point(b)) for b in B]
    dk = [min(P[(h, "cheek")].boundary.distance(Point(b)), *[abs(Point(b).distance(Point(c)) - r) for c, r in HOLES]) for b in B]
    wall = "centre" if np.median(dc) < np.median(dk) else "cheek"
    led = np.array(dk if wall == "centre" else dc)
    rows.append(dict(i=i, half=h + "y", B=[e["B"][0], e["B"][2]], L=e["L"], wall=wall,
                     ledge_min=round(float(led.min()), 3), ledge_med=round(float(np.median(led)), 3), ledge_max=round(float(led.max()), 3)))
    print(rows[-1])
gmsh.finalize()
json.dump(rows, open("docs/cad/SEAR-EDGE/s2/ledges_s2.json", "w", newline="\n"), indent=1)
