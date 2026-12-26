"""HOLDER-SHARE step 1 and 2 by hand: what play the shop gives, and how three springs in a row share. Prints and writes hand.json.

Play that matters is the DIFFERENCE between screws along the limb: how much earlier one shank touches its hole than the others. The hole
size (O4.1, 0.05 mm a side) is the same for all three and drops out. Shop figures are assumed (small 3-axis, one set-up per part).
Springs: contact stiffness per screw fitted on HOLDER-SLIP's t1r2e solves (all touching: walls 697/1056/705 N; front alone 2044, rear alone 2035).
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WALL = 697 + 1056 + 705                          # N the hole walls carry together (simulated, HOLDER-SLIP)
K = np.array([697, 1056, 705]) / 0.030           # N/mm: 0.034 mm of movement less about 0.004 before the walls load (reasoned)


def share(play):
    play = np.asarray(play, float)
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if (K * np.maximum(m - play, 0)).sum() < WALL else (lo, m)
    return (K * np.maximum(hi - play, 0)).round(0).tolist()


# one hole against another, along the limb, mm (assumed): position in each part, drill wander, tapped thread against its drill, screw OD
sep = [0.02, 0.02, 0.02, 0.02, 0.03, 0.01]
tog = [0.0, 0.0, 0.0, 0.0, 0.015, 0.01]
play = {n: dict(typical=float(np.sqrt(2) * np.linalg.norm(v)), worst=float(2 * sum(v))) for n, v in (("each part drilled alone", sep), ("drilled together, then tapped", tog))}
play["reamed together, dowels (O difference only)"] = dict(typical=0.004, worst=0.01)
cases = {f"front first by {d}": share((0, d, d)) for d in (0, 0.02, 0.03, 0.05, 0.07, 0.1)}
cases |= {f"front O4.3, middle first by {d}": share((0.1, 0, d)) for d in (0, 0.02, 0.05)}
D, L = 4.0, 3.1                                   # dowel, its length in the holder (mm)
W2 = 3920 - 930 - 3 * 330                         # less the joint's friction and the three heads' (mu 0.1, 3300 N each)
dowels = {"two share, N each": W2 / 2, "one alone, N": W2, "bearing two, MPa": W2 / 2 / (D * L), "bearing one, MPa": W2 / (D * L), "bearing limit 1.4 x 276 (assumed)": 386,
          "dowel shear one alone, MPa": W2 / (np.pi * 4), "tear-out to the next hole, one alone, MPa": W2 / (2 * (5.75 - 2.15 - 1.0) * L), "shear limit 0.577 x 276": 159}
out = dict(play_mm=play, walls_N_front_middle_rear=cases, dowels=dowels)
(HERE / "hand.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1, default=float))
