"""HOLDER-THREAD: hand checks. Prints and writes hand.json. Forces simulated (holder_cad/results.json), formulas and friction assumed.

1. The rear M4 at the hole's mouth; the thread's shear if every ring shared, and if the first carried a third.
2. Torque to preload: T = K F d, K 0.16-0.20 with wet medium threadlocker (BOW-PAPER's band), wrench +-10 %.
3. Settling after tightening: VDI 2230 table for rough surfaces (thread 3 um, head 3 um, joint 2 um), against the stiffness the full model itself shows."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE.parent / "holder_cad/results.json").read_text(encoding="utf-8"))
D, P = 4.0, 0.7
L = 4.15                                                             # threads in the riser (HOLDER-CAD)
out = {}
for case, key in (("dry fire", "dry:stock_h7:60LR20"), ("shot", "shot:stock:100LR30")):
    for st in ("preload", "fire"):
        s = R[key]["steps"][st]["screws"]["rear"]
        N, V, m = s["tension_N"], abs(s["shear_N"]), s["bend_Nmm"]
        ring = math.pi * D * 0.875 * P                               # shear area of one ring of the riser's thread
        full = N / (math.pi * D * 0.875 * (L - P))                   # one pitch lost to the screw's end chamfer
        first = N / 3 / ring
        out[f"{case}, {st}"] = dict(pull_N=N, side_N=V, moment_Nmm=m, shear_all_MPa=full, u_all=full * 3**0.5 / 460, shear_first_third_MPa=first, u_first=first * 3**0.5 / 460)
alpha = 0.004 * (2.18e-6 + (7.5 - 3.65) / 2.64e6) / (2.18e-6 + (6.5 - 3.65) / 2.64e6) * (6.5 - 3.65) / (7.5 - 3.65)
stiff = R["dry:stock_h7:60LR20"]["steps"]["preload"]["screws"]["rear"]["tension_N"] / (alpha * (7.5 - 3.65))
out["joint stiffness N/mm (full model)"] = stiff
out["settling loss N (8 um)"] = 0.008 * stiff
out["torque"] = {}
for T in (2.2, 2.4, 2.5, 2.6, 2.8):
    F = {k: 1000 * T / (k * D) for k in (0.16, 0.18, 0.20)}
    out["torque"][T] = dict(F_K018=F[0.18], F_low=0.9 * F[0.20], F_high=1.1 * F[0.16], F_low_after_settling=0.9 * F[0.20] - 0.008 * stiff,
                            screw_u_high=1.1 * F[0.16] / 8.78 / 1100)
(HERE / "hand.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
