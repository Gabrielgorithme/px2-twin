"""LEVER-LAND: does the body swing back, and what does that do to fatigue? 12 ms instead of 4.   -> swing.json   (simulated, flat model of land.py)

338 MPa is the 25 000-cycle limit for a stress that goes 0 -> peak -> 0. A body that swings back also sees the opposite sign, which is harder on the metal.
Smith-Watson-Topper turns a swing (min, max) into the 0 -> peak stress that does the same harm: sqrt(2 x max x half swing). Both signs are tried."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import land as A  # noqa: E402

SPOTS = {"mid": (-15.51, 8.85), "out": (-165.77, 15.06)}


def history(B, o, k, Sm):
    """signed principal stress of the largest size, over time, at the worst node within 1.5 mm of the spot"""
    X = B["M_"][k][0]
    i = np.flatnonzero(np.hypot(*(X - SPOTS[k]).T) < 1.5)
    s = np.einsum("tm,ncm->tnc", o["q"], Sm[k][i])
    m, r = (s[..., 0] + s[..., 1]) / 2, np.hypot((s[..., 0] - s[..., 1]) / 2, s[..., 2])
    p = np.where(m >= 0, m + r, m - r)
    j = np.abs(p).max(0).argmax()
    return p[:, j]


def main():
    res = dict(label="simulated, plane-stress transient model, 12 ms, MPa, flat (3D: x 0.94 middle, x 0.99 outer)", rows=[])
    for fine in (0.35, 0.25):
        B = A.body(fine=fine)
        Sm = {k: A.stress_modes(B, k) for k in SPOTS}
        for e, z in (((1.25, 0.0), (1.25, 0.02), (0.25, 0.0), (0.25, 0.02), (0.1, 0.0)) if fine == 0.35 else ((1.25, 0.0), (0.25, 0.0))):
            o = A.land(B, energy=e, zeta=z, T=12e-3)
            row = dict(mesh_mm=fine, energy_J=e, damping=z)
            for k in SPOTS:
                p = history(B, o, k, Sm)
                hi, lo = float(p.max()), float(p.min())
                a = (hi - lo) / 2
                eq = max(np.sqrt(2 * max(hi, 0) * a), np.sqrt(2 * max(-lo, 0) * a))
                early = p[o["t"] <= 4e-3]
                row[k] = dict(max=round(hi), min=round(lo), size_first_4ms=round(float(np.abs(early).max())), equivalent_0_to_peak=round(float(eq)), u_yield=round(max(hi, -lo) / A.YIELD, 2), u_fatigue=round(float(eq) / A.FATIGUE, 2))
            res["rows"].append(row)
            print(row, flush=True)
            (HERE / "swing.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
