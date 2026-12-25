"""HOLDER-SLIP: hand checks on the contact forces of results.json (assumed formulas, simulated forces). Prints, and writes hand.json.

- bearing of the shank on the holder's hole: wall force / (4.0 x 2.5 mm), against 1.4 x yield (6061-T6, edge distance 1.5 d; assumed)
- riser threads, pull: tension / (0.875 pi d L), L = 5.15 mm engaged (4.15 for the rear screw of variant r2f and all three of t1, t1r2, t1r2e), against shear 265 MPa (7075)
- riser threads, sideways: a stiff pin in a soft hole, shear V and moment M at the first thread: largest line load V/L + 6 (M + V L/2)/L^2
  over the diameter, against 1.5 x yield 460 (assumed)
- riser end behind the rear screw: two shear planes 3.5 - 1.65 mm long, L deep, against 265 MPa
"""
import json

import numpy as np

from docs.dryfire.holder import model as M

R = json.loads((M.HERE / "results.json").read_text(encoding="utf-8"))
L0, D = M.THREAD0 - M.TIP, 4.0
out = {}
for k, r in R.items():
    row = {}
    for n, s in r["steps"]["fire"]["screws"].items():
        L = L0 - (1.0 if k.endswith((":t1", ":t1r2", ":t1r2e")) or k.endswith(":r2f") and n == "rear" else 0.0)
        V, T, W, m = abs(s["shear_N"]), s["tension_N"], abs(s["wall_N"]), abs(s["bend_Nmm"])
        side = (V / L + 6 * (m + V * L / 2) / L**2) / D
        row[n] = {"hole bearing MPa": W / (D * 2.5), "u hole": W / (D * 2.5) / (1.4 * 276), "thread pull MPa": T / (0.875 * np.pi * D * L),
                  "u pull": T / (0.875 * np.pi * D * L) / 265.4, "thread side MPa": side, "u side": side / 690, "screw u 12.9": s["u_129"], "screw u 8.8": s["u_88"]}
        if n == "rear":
            row[n]["riser end shear MPa"] = V / (2 * 1.85 * L)
    out[k] = row
    print(k, {n: {a: round(b, 2) for a, b in q.items()} for n, q in row.items()})
(M.HERE / "hand.json").write_text(json.dumps(out, indent=1, default=lambda v: round(float(v), 3)) + "\n", encoding="utf-8", newline="\n")
