"""AXLE-BEND: what follows from the bending, by hand on results.json.     python -m docs.axle_bend.side   -> side.json"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.optimize import brentq

from docs.axle_bend import model as M

C0 = 1950.0                            # Koyo HK0608, shopping list P30
Z_N = 10                               # needles in the cup, assumed (9-11)


def set_after(Mm, sy, d=6.0):
    """Curvature left (1/mm) after a round bar of a non-hardening steel has carried Mm; surface strain at the peak."""
    y = np.linspace(0, d / 2, 4001)
    w = 2 * np.sqrt(np.maximum((d / 2) ** 2 - y**2, 0))
    mom = lambda k: 2 * np.trapezoid(np.minimum(M.E_AX * k * y, sy) * y * w, y)  # noqa: E731
    k = brentq(lambda q: mom(q) - Mm, 1e-6, 0.05)
    return k - Mm / (M.E_AX * math.pi * d**4 / 64), k * d / 2


def main():
    r = json.loads((M.HERE / "results.json").read_text(encoding="utf-8"))["chosen"]
    out = {"label": "assumed (hand) on simulated bending"}
    for c, q in r.items():
        F2 = q["F_then_N"] / 2
        a = M.axle(F2, F2 * (M.ZC - M.L_NEEDLE / 4) - q["M_peak_Nmm"], E_ax=230e3)
        sl = abs(a["slope_needle_end"])
        sag = sl * (M.L_NEEDLE / 2) / 2
        Q = 4.08 * q["F_peak_N"] / Z_N
        ap = 2 * 3.84e-5 * Q**0.9 / M.L_NEEDLE**0.8                     # Palmgren, needle between two raceways
        out[c] = dict(slope_at_needles_end_mrad=round(1e3 * sl, 2), against_NTN_1_2000=round(sl * 2000, 1), sag_over_half_needle_um=round(1e3 * sag, 1),
                      needle_squeeze_um=round(1e3 * ap, 1), load_at_needle_end_over_mean=round(1 + (2 / 3) * sag / ap, 2), u_C0_mean=round(q["F_peak_N"] / C0, 2))
    Mm = r["dry fire"]["M_peak_Nmm"]
    for sy in (1400.0, 1600.0, 2030.0):
        ks, e = set_after(Mm, sy)
        # moment falls from the middle to the bore's middle: a third of the length sees most of it
        out[f"dry fire, bent for good if yield is {sy:.0f} MPa"] = dict(surface_strain_pct=round(100 * e, 2), curvature_left_per_m=round(1e3 * ks, 3), bow_over_the_8_mm_cup_um=round(1e3 * ks * 8.0**2 / 8, 1),
                                                                         lean_left_each_side_mrad_upper=round(1e3 * ks * M.Z_BORE0, 2))
    # string and cable 4.2 mm apart: LOADPATH_2026-12-22 item 3
    couple = 4900.0
    df = couple / (2 * M.Z_LIMB)
    F2 = r["dry fire"]["F_peak_N"] / 2
    z = np.linspace(0, 3, 301)
    add = df * (M.Z_LIMB - z) * (z / 3)
    out["dry fire, string and cable couple"] = dict(extra_per_side_N=round(df), rise_of_peak_moment_Nmm=round(float((-F2 * z**2 / 6 + add).max())))
    (M.HERE / "side.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
