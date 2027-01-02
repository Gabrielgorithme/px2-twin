"""PLATE-BAR-FIT: the moving parts over the twin's firing cycle against the plates' upper edge, old and new -> cycle.json. python docs/cad/PLATE-BAR-FIT/cycle.py from the repo root, after slice.py.
Plate = its cut at |y| 6.5 (slice.py), 2 mm thick, |y| 5.5 to 7.5. Simulated motion, twin meshes, mm; points about 0.6 mm apart."""
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from docs.tens_topo import build as B  # noqa: E402
from docs.tens_topo import check as C  # noqa: E402
from docs.tens_topo import room as R  # noqa: E402

t0 = time.time()
R.SET = "px2_2027-01-01_rear"
src = (HERE / "card.py").read_text(encoding="utf-8")
ns = {"np": np, "LineString": shapely.LineString, "polygonize": shapely.ops.polygonize, "unary_union": shapely.ops.unary_union}
exec(re.search(r"def area.*?\n\n\n", src, re.S).group(0), ns)
pl = {n: ns["area"](np.load(HERE.parents[2] / f"scratch/pbf/plate_{n}_+6.50.npy")) for n in ("before", "after")}
new = pl["after"].difference(pl["before"]).intersection(shapely.box(-249, 12.5, -210, 18)).buffer(-0.005).buffer(0.005)
out = {"label": "simulated motion, twin meshes " + R.SET + "; mm", "metal added by the redraw": {"area_mm2": round(new.area, 2), "x": [round(v, 1) for v in new.bounds[::2]], "z": [round(v, 1) for v in new.bounds[1::2]]}, "least distance of each moving part to": {}}
B.X0, B.X1, B.ZB, B.ZT, B.YB = -250, -210, 11, 19, 8.5                     # only the neighbourhood of this edge (parts_near adds 2 mm)
box = shapely.box(-250, 12.0, -210, 19)
bodies = {"old edge": pl["before"].intersection(box), "new edge": pl["after"].intersection(box), "added metal": new}
for g in bodies.values():
    shapely.prepare(g)
for n, moves, x in C.parts_near():
    if moves:
        dy = np.maximum(0, np.maximum(5.5 - abs(x[:, 1]), abs(x[:, 1]) - 7.5))
        p = shapely.points(x[:, 0], x[:, 2])
        out["least distance of each moving part to"][n] = {k: round(float(np.hypot(shapely.distance(p, g), dy).min()), 2) for k, g in bodies.items()}
print(json.dumps(out, indent=1), round(time.time() - t0), "s")
(HERE / "cycle.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
