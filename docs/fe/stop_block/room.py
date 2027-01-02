"""STOP-98A-CAP: the least squash ANY block shape can reach in the room behind the sear's lug -> room.json.
SEAR-CAD session 18's room (every neighbour at 0.3 mm, coil and spring leg where they are) and its law: every face direction and span, the
rubber filling all the room in front of the 2 mm flat. Width 8.1 as drawn, 9.85 = the widest that session allowed (lug widened too).
    python docs/fe/stop_block/room.py
Labels: room simulated (2D, session 15's plates); squash by the law (estimate)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / p) for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw")]
import flatface_s18 as S18  # noqa: E402
import flatface_s17 as F  # noqa: E402

E_SOFT, BAR = 42.3, 2.0
SC, PS, base, sear0, pre = S18.setup()
obst = unary_union(list(base.values()) + [pre.buffer(-0.02).simplify(0.005)])
shapely.prepare(obst)
rs = np.arange(4.0, 12.01, 0.25)
rows = []
for th in np.arange(115.0, 175.01, 2.5):
    t0 = F.depth_profile(PS, obst, float(th), rs) - BAR
    for i in range(len(rs)):
        for j in range(i + 3, len(rs) + 1):
            t, r = t0[i:j], rs[i:j]
            if (t <= 0.3).any():
                break
            sn = math.sqrt(2 * F.U408 / (E_SOFT * 8.1 * np.trapezoid(r * r / t, r)))
            if sn < math.sin(F.ROOM):
                rows.append((float((r * sn / t).max()), float(th), float(r[0]), float(r[-1])))
b = min(rows)
k = math.sqrt(8.1 / 9.85)
out = {"_label": "simulated room, law estimate", "E_c_MPa": E_SOFT, "least_squash_408_W8.1": round(b[0], 3), "theta_deg": b[1], "r": b[2:], "least_squash_408_W9.85": round(b[0] * k, 3)}
(Path(__file__).parent / "room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(out)
