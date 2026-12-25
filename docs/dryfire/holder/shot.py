"""HOLDER-SLIP: the normal shot at 25 000 cycles, from results.json (simulated forces and stresses, assumed allowables). Writes shot.json.

- M4: the shot adds bending and pull on the thread section: amplitude = half the range between the start of the shot (preload or unloaded, the
  further one) and full load. Allowed amplitude, 12.9 rolled thread: 0.85 (150/d + 45) MPa endless, x (2e6 / 25 000)^(1/3) (VDI 2230 form, assumed)
- edge behind the rear screw (compression, 0 to peak) and front wall (tension, 0 to peak): judged on yield, and the peak against
  6061-T6 at 25 000 cycles, 311 MPa at R 0 (MIL-HDBK-5 smooth curve quoted from memory, assumed) x 0.85 machined = 264 MPa peak, tension or not
"""
import json

import numpy as np

from docs.dryfire.holder import model as M
from docs.dryfire.holder.run import AS, DS

R = json.loads((M.HERE / "results.json").read_text(encoding="utf-8"))
W = np.pi * DS**3 / 32
A_M4 = 0.85 * (150 / 4 + 45) * (2e6 / 25000) ** (1 / 3)
out = {}
for k, r in R.items():
    if not k.startswith("shot"):
        continue
    st, row = r["steps"], {}
    for n, f in st["fire"]["screws"].items():
        amp = max(0.5 * (abs(f["tension_N"] - s["tension_N"]) / AS + abs(f["bend_Nmm"] - s["bend_Nmm"]) / W)
                  for s in (st[p]["screws"][n] for p in ("preload", "after") if p in st))
        row[n] = {"amplitude MPa": amp, "allowed MPa": A_M4, "u fatigue": amp / A_M4, "u 12.9 static": f["u_129"], "shear N": f["shear_N"]}
    for n in ("slot corner", "behind the rear screw", "front wall, free face"):
        s = st["fire"]["spots"].get(n)
        if s:
            row[n] = {"MPa": s["vm"], "strain %": s["peeq_pct"], "u yield": s["vm"] / 276, "u fatigue": s["vm"] / 264}
    row["move mm"] = st["fire"]["move_mm"]["along"]
    out[k] = row
    print(k, json.dumps(row, default=lambda v: round(float(v), 3)))
(M.HERE / "shot.json").write_text(json.dumps(out, indent=1, default=lambda v: round(float(v), 3)) + "\n", encoding="utf-8", newline="\n")
