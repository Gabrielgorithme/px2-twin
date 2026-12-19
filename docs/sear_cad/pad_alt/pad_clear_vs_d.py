"""Re-run close_ear.trigger_pad's coupled clearance sweep (repo code imported read-only, nothing edited) for a few pad
thicknesses, to check that the pad-to-sear clearance changes 1:1 with the pad (offset growth). Same states, same 0.5 deg
grid as close_ear.py. Output: pad_clear_vs_d.json next to this file."""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path("C:/PX2work/main")
for p in (ROOT, ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw",
          ROOT / "docs" / "sear_7075d"):
    sys.path.insert(0, str(p))
from shapely import affinity  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union, nearest_points  # noqa: E402
import close_ear as CE  # noqa: E402
import hw_geom as H  # noqa: E402
import hook as HK  # noqa: E402

PS, PT = CE.PS, CE.PT
CEJ = json.loads((ROOT / "docs" / "sear_7075d" / "close_ear.json").read_text())
latch, rest = CEJ["latch_deg"], CEJ["trigger_pad"]["trigger_rest_deg"]

P = HK.sear_plates()
C = unary_union([P["cheek_m"], P["cheek_p"]])
S = unary_union(list(P.values()))
Tt = H.trigger_faces()["-5.25"]
Tt = max(getattr(Tt, "geoms", [Tt]), key=lambda g: g.area)
Tr = affinity.rotate(Tt, -rest, origin=PT)
a_bare = CE.first_contact(C, Tr, latch - 1.0, 14.0, 0.01)
a, b = nearest_points(affinity.rotate(C, -a_bare + 0.02, origin=PS), Tr)
cp = affinity.rotate(b, rest, origin=PT)
st = HK.states()
st = {k: [v[0], [latch if k == "S1" else max(v[1][0], CE.A_LEG), latch]] for k, v in st.items()}
st["S1"][0] = [rest, st["S1"][0][1]]
st["S2"][0] = [rest, st["S2"][0][1]]

out = {}
for d in (0.185, 0.25, 0.275, 0.30):
    pad = Tt.buffer(d, 32).intersection(Point(cp.x, cp.y).buffer(1.5, 64)).difference(Tt)
    close = CE.first_contact(C, affinity.rotate(unary_union([Tt, pad]), -rest, origin=PT), latch - 1.0, 14.0, 0.01)
    cl = {}
    for k, ((t0, t1), (a0, a1)) in st.items():
        best = 99.0
        for th in np.arange(t0, t1 + 0.01, 0.5):
            pr = affinity.rotate(pad, -th, origin=PT)
            for aa in np.arange(a0, a1 + 0.01, 0.5):
                best = min(best, float(pr.distance(affinity.rotate(S, -aa, origin=PS))))
        cl[k] = round(best, 3)
    out[str(d)] = {"close_deg": close, "close_minus_latch_deg": round(close - latch, 3), "clear_mm": cl}
    print(d, out[str(d)], flush=True)
Path(__file__).with_name("pad_clear_vs_d.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
