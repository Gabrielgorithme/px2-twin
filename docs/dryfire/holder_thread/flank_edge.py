"""HOLDER-THREAD: how deep the fatigue peak on the riser's first contact flank goes.

    python -m docs.dryfire.holder_thread.flank_edge <case> ...                  -> flank_edge.json
Where the screw's flank presses and rubs, and most of all under its perfectly sharp crest corner, the node values are contact skin values: they jump from
node to node and do not settle with the mesh. A crack must grow into the metal, so this gives the worst fatigue u (same rule as read.py) under that flank
at least d mm deep. The groove bottom (within 1.6 rho of its centre) is left out: read.py judges it."""
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder_thread import read as RD
from docs.dryfire.holder_thread import thread as T
from tools.fe.case import settings

OUT = Path(__file__).resolve().parent / "flank_edge.json"
DEPTHS = (0, 0.01, 0.02, 0.03, 0.05)
out = {}
for name in sys.argv[1:]:
    row = json.loads(RD.OUT.read_text(encoding="utf-8"))[name]
    d = settings()["cache"] / row["folder"]
    z = np.load(d / "info.npz")
    S = frd_steps(next(d.glob("HTH_*.frd")), len(z["X"]))
    r, y, y0, ris, rho = z["r"], z["y"], z["ys"][0], z["riser"], row["case"]["rho"]
    deep = (y - y0 - (T.AN - r) * T.T30) * np.cos(np.pi / 6)
    n = ris[(deep[ris] > -1e-4) & (deep[ris] < 0.15) & (r[ris] < 2.0) & (np.hypot(r[ris] - (T.AN - 2 * rho), y[ris] - y0) > 1.6 * rho)]
    pe = np.maximum(S[3]["PE" if "PE" in S[3] else "PEEQ"][n, 0], 0)
    cap = 2 / np.sqrt(3) * (RD.SY + 69.0 / 0.05 * pe)
    v = np.max([RD.swt(a["STRESS"][n], b["STRESS"][n], cap)[0] for a, b in ((S[1], S[2]), (S[2], S[3]))], axis=0) / RD.SAR
    out[name] = {f"{q:.2f}": round(float(v[deep[n] >= q - 1e-4].max()), 3) for q in DEPTHS} | {"nodes 0.02-0.05 mm deep": int(((deep[n] > 0.02) & (deep[n] < 0.05)).sum())}
    print(name, out[name])
OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
