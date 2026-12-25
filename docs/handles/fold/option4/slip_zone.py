"""HANDLE-DESIGN-4: half-locked test of option 4's own bolt and hub with the catalogue's engine (check/halflock/engine.py, read only,
in C:/PX2work/scratch, not in the repo) -> slip_zone.json. Friction 0.08 to 0.3, edges broken 0.1 and 0.2 mm, both positions."""
import contextlib
import io
import json
import math
import os
import sys
import tempfile

import numpy as np

import shapes as S
from shapes import I, P

sys.path.insert(1, "C:/PX2work/scratch/handle_catalogue/check/halflock")
os.chdir(tempfile.mkdtemp())
import engine as E  # noqa: E402

ARM = float(np.linalg.norm(np.array(I.g(S.U_END, 20)) - P))
XS = tuple(round(.05 * i, 2) for i in range(1, 91)) + tuple(4.5 + .25 * i for i in range(1, 19))
out = {"labels": "geometry simulated on the drawn outlines; torques hand calc.; friction and 15/27 N springs assumed",
       "unit": f"mm short of home at the grip end, {ARM:.1f} mm from the folding pin"}
b, h = S.bolt().intersection(S.Point(P).buffer(30)), S.hub()
dg = math.degrees(1 / ARM)
for edge in (.2, .1):
    ends = {}
    for pos, d0, s in (("folded", I.FOLD, -1), ("down", 0.0, 1)):
        Mv, G = E.slider(S.D)
        ends[pos] = E.Lock([(E.brk(b, edge), E.brk(h, edge))], lambda x, d0=d0, s=s: E.Ro(-(d0 + s * x * dg), P), Mv, S.TRAVEL,
                           lambda v: S.SPRING[0] + (S.SPRING[1] - S.SPRING[0]) * v / S.TRAVEL, G, b=12, lever=1 / ARM)
    with contextlib.redirect_stdout(io.StringIO()):
        r = E.run("x", ends, xs=XS)
    for pos, q in r.items():
        z = q["sum"]
        out[f"{pos}, edges {edge}"] = {"bad_band_mm": z["C"], "lets_go_from_Nm": z["C_from_Nm"], "closes_with_Nm": {m: z[f"close{m}"] for m in ("0.08", "0.15", "0.3")},
                                       "bolt_still_out_mm": [c["v"] for c in q["rows"] if c["k"] == "C"][::60]}
(S.HERE / "slip_zone.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1, default=float))
