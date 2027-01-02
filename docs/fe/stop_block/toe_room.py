"""STOP-98A-CAP: room for the lip ("toe") on the stop block, and where the lug and the Tensioner stand beside it -> room.json "toe".
The sear turns from rest past the block (-5 to 48.5 deg); every part of the twin's current meshes near the lip is cut at seven heights.
    python -m docs.fe.stop_block.toe_room        Labels: simulated, from the CAD's meshes."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.affinity import rotate
from shapely.geometry import MultiLineString, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad/STOP-BLOCK-KEEP"))
import shape as s  # noqa: E402
from tools.fe import twin  # noqa: E402

MESH, PIVOT, A = "px2_2027-01-01_trim", (-195.433, 9.590), math.radians(130)
DEEP, IN = 1.2, 0.2                                   # mm down the flat's end; the lip starts this far from the block's inner side
end = s.off(s.F, -4, 0)[0] - 0.03
back = lambda r: s.F0[1] + (r - 6.0) * (s.F1[1] - s.F0[1]) / 3.75
p, q = np.array([6.0 + IN, back(6.0 + IN)]), np.array([end, back(end)])
toe = Polygon([p, q, q + DEEP * np.array(s.N), p + DEEP * np.array(s.N)])
res, longer, struck = {}, {}, {}
for n in [v["node"] for v in json.load(open(f"data/meshes/{MESH}/parts.json"))["parts"]]:
    if n.startswith(("StopBlock", "BackerFlat")):
        continue
    m = twin.part_mesh(n, MESH)
    lo, hi = m.bounds
    if lo[0] > -189 or hi[0] < -212 or hi[2] < 5 or lo[2] > 24 or hi[1] < -5.5 or lo[1] > 3.4:
        continue
    for y0 in (-5.4, -4.4, -3, -1, 1, 2.5, 3.3):
        cut = m.section([0, 1, 0], [0, y0, 0]) if lo[1] < y0 < hi[1] else None
        if cut is None:
            continue
        L = [np.c_[(d[:, 0] - PIVOT[0]) * math.cos(A) + (d[:, 2] - PIVOT[1]) * math.sin(A), (d[:, 2] - PIVOT[1]) * math.cos(A) - (d[:, 0] - PIVOT[0]) * math.sin(A)]
             for d in map(np.asarray, cut.discrete)]
        G = MultiLineString(L)
        g = min((toe.distance(rotate(G, float(t), origin=(0, 0))), float(t)) for t in (np.arange(-5, 48.6, 0.5) if n.startswith("Sear") else [0]))
        if n.startswith("Sear#") and y0 < 2.6:                 # with the lug on the block
            struck[n] = min(struck.get(n, 9), *(round(toe.distance(rotate(G, float(v), origin=(0, 0))), 2) for v in np.arange(33.5, 48.6, 1.0)))
        if g[0] < 4:
            d = longer if y0 > 2.6 else res                 # 3.3: only if the block is made 0.8 longer
            d[n] = min(d.get(n, (9, 0)), (round(g[0], 2), g[1]))
out = json.loads((HERE / "room.json").read_text())
out["toe"] = {"_label": "simulated, CAD meshes " + MESH, "thick_mm": round(toe.area / DEEP, 2), "deep_mm": DEEP,
              "corners_block_frame": [[round(float(v), 3) for v in c] for c in list(toe.exterior.coords)[:4]],
              "least_gap_mm_at_sear_deg": {k: list(v) for k, v in sorted(res.items(), key=lambda v: v[1])},
              "least_gap_mm_while_the_lug_is_on_the_block": struck,
              "and_over_the_0.8_mm_longer_end": {k: list(v) for k, v in longer.items()}}
(HERE / "room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(out["toe"])
