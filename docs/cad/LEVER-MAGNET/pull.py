"""LEVER-MAGNET: pull between the two 6 x 2 magnets (hand calculation: two coaxial current sheets, magnetostatics).  -> pull.json
Low = no help from the strip; high = the strip works as a perfect iron plate (doubles the upper magnet). It agrees with the shop's figure for one 6 x 2
on steel at 0.1 mm within 1 % (7.28 against 7.26 N, N45). Opening force at the hand bar: 0.54 N per g (scratch/mill_all/magnet/mass.py, weights of the lever's parts)."""
import json
from pathlib import Path

import numpy as np
from scipy.special import ellipe, ellipk

MU0, R, T, PER_G = 4e-7 * np.pi, 3e-3, 2e-3, 0.54


def pull(l1, l2, gap, br, n=60):
    x, w = np.polynomial.legendre.leggauss(n)
    z = (x[:, None] + 1) / 2 * l1 + gap + (x[None, :] + 1) / 2 * l2
    r, a = R * (1 - 1e-9), R
    k2 = 4 * a * r / ((a + r) ** 2 + z * z)
    b = MU0 * z / (2 * np.pi * r * np.sqrt((a + r) ** 2 + z * z)) * (-ellipk(k2) + ellipe(k2) * (a * a + r * r + z * z) / ((a - r) ** 2 + z * z))
    return abs((b * 2 * np.pi * R * (br / MU0) ** 2 * w[:, None] * w[None, :] * l1 * l2 / 4).sum())


out = dict(label="hand calculation", opening_N_per_g=PER_G, check_one_6x2_N45_on_steel_at_0p1=round(pull(T, T, 0.2e-3, 1.33), 2), rows={})
for name, br in (("N52", 1.43), ("N45", 1.33), ("sold as N52, really N35", 1.19)):
    for what, g in (("folded, 2.34", 2.34), ("play, 1.6", 1.6), ("play, 2.9", 2.9), ("at the stop, 0.6", 0.6)):
        lo, hi = pull(T, T, g * 1e-3, br), pull(T, 2 * T, g * 1e-3, br)
        out["rows"][f"{name}; {what}"] = dict(N=[round(lo, 1), round(hi, 1)], holds_g=[round(lo / PER_G, 1), round(hi / PER_G, 1)])
Path(__file__).with_name("pull.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=0))
