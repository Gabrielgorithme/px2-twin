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


def dowel(D, L_hold, L_riser, n, screws, gap):
    """One dowel of n sharing evenly: what is left after friction at the joint and under the heads (mu 0.1, about 3300 N a screw). Riser side:
    stiff pin in a soft hole, largest line load V/L + 6 (V gap + V L/2)/L^2 over the diameter, as in docs/dryfire/holder/hand.py."""
    V = (3920 - 0.1 * 3300 * screws * 2 + (60 if screws == 3 else 0)) / n
    side = (V / L_riser + 6 * (V * gap + V * L_riser / 2) / L_riser**2) / D
    return {"N": V, "bearing in the holder MPa": V / (D * L_hold), "u of 386 (1.4 x 276, assumed)": V / (D * L_hold) / 386, "riser hole edge MPa": side, "u of 690 (assumed)": side / 690,
            "pin shear MPa": V / (np.pi * D**2 / 4), "pin bending MPa": V * (gap + 1.0) / (np.pi * D**3 / 32)}


# length in the holder, in the riser; bending arm = mouth chamfers + 1 mm (reasoned)
dowels = {"two O4 between the screws": dowel(4, 3.2, 6.6, 2, 3, 0.2), "two O4, one alone": dowel(4, 3.2, 6.6, 1, 3, 0.2), "two O3": dowel(3, 3.2, 6.6, 2, 3, 0.2),
          "one O5 instead of the middle screw": dowel(5, 3.9, 6.9, 1, 2, 0.2), "one O6 instead of the middle screw": dowel(6, 3.9, 6.9, 1, 2, 0.2),
          "one O8 instead of the middle screw": dowel(8, 3.9, 6.9, 1, 2, 0.2)}
# O8 dowel, and a screw's hole so far off that its shank already touches: springs side by side, dowel 2650 N at 0.042 - 0.004 mm (simulated, results.json)
KD, WD = 2650 / 0.038, 2650
early = {n: WD * k / (KD + k) for n, k in (("front screw touching too, N", K[0]), ("rear screw touching too, N", K[2]), ("front one at the 35 kN/mm of a screw alone, N", 35000.0))}
# O4.3 screw holes, holder pushed forward on its lip while the dowel's hole is drilled: what is left ahead of each shank on the loaded side,
# against the 0.042 mm the holder moves in a dry fire (simulated). One hole against its thread: position errors of `sep` once, not twice.
left = {f"O{2 * r:.1f}": dict(typical=float(r - 2.0 - np.linalg.norm(sep)), worst=float(r - 2.0 - sum(sep)), holder_moves=0.042) for r in (2.05, 2.15)}
out = dict(play_mm=play, left_ahead_of_a_screw_mm=left, walls_N_front_middle_rear=cases, dowels=dowels, O8_with_a_screw_touching_early=early)
(HERE / "hand.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1, default=float))
