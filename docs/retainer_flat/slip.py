"""Hand calculation: does friction alone hold one limb post against its push? u = push / what friction holds; above 1 it moves.

Rigid flange, Coulomb friction, limit analysis: over every centre of turning, friction's work against the push's work (upper bound, exact for a
given pressure). With one pin the flange can only turn round the pin. The push acts d mm beside the axis and 20.35 mm above the web, so it
also tips the post and moves the clamp's pressure away from the limb. Written on its own to check the work-ahead's slip.py; loads from there.
python -m docs.retainer_flat.slip"""
import json
from pathlib import Path

import numpy as np

ARM = 20.35
LOADS = {"shot, cushion 26": (871, 8.0), "shot, cushion 50": (1015, 7.2), "shot, cushion 100 (guess)": (1308, 6.5),
         "dry fire, cushion 26": (1103, 9.0), "dry fire, cushion 50": (1250, 8.2), "dry fire, cushion 100 (guess)": (1540, 7.0)}
M3 = [(-8.5, 0.0), (8.5, 0.0), (0.0, -8.5)]


def ring(r0, r1, N, at=(0.0, 0.0)):
    r = np.sqrt((np.arange(40) + .5) / 40 * (r1**2 - r0**2) + r0**2)
    a = (np.arange(48) + .5) * 2 * np.pi / 48
    p = np.stack([np.outer(r, np.cos(a)).ravel() + at[0], np.outer(r, np.sin(a)).ravel() + at[1]], 1)
    return p, np.full(len(p), N / len(p))


def pressure(F, m5, m3, bore, spread):
    parts = [ring(bore, spread, m5)] + ([ring(1.6, 3.6, m3, q) for q in M3] if m3 else [])
    p, w = np.vstack([a for a, _ in parts]), np.hstack([b for _, b in parts])
    N, y, tilt = w.sum(), p[:, 1], 0.0
    lo, hi = 0.0, 10.0                               # pressure grows towards -n until it balances the tipping moment, never pulls
    for _ in range(60):
        tilt = (lo + hi) / 2
        q = w * np.maximum(1 - tilt * y, 0)
        q *= N / q.sum()
        lo, hi = (tilt, hi) if -(q * y).sum() + (w * y).sum() < F * ARM else (lo, tilt)
    return p, q


def u(F, d, mu, m5, m3, bore, pin=None):
    worst = 0.0
    for spread in (8.0, 12.35):
        p, q = pressure(F, m5, m3, bore, spread)
        C = [pin] if pin else [(x, y) for x in np.r_[-300, -100, -50, -30, np.arange(-22, 7, 1.0)] for y in np.arange(-8, 5, 1.0)]
        for c in C:
            hold = mu * (q * np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])).sum()
            worst = max(worst, F * abs(d - c[0]) / hold)
    return round(float(worst), 2)


if __name__ == "__main__":
    J = {"today: M5 6.5 kN + three M3 of 2 kN, 10 mm hole": (6500, 2000, 5.0, None), "flat, three M3, 6 mm hole": (6500, 2000, 3.0, None),
         "one pin, M5 6.5 kN": (6500, 0, 3.0, (0.0, -9.0)), "one pin, M5 9 kN": (9000, 0, 3.0, (0.0, -9.0))}
    out = {j: {k: {str(mu): u(F, d, mu, *v) for mu in (0.10, 0.15, 0.20)} for k, (F, d) in LOADS.items()} for j, v in J.items()}
    for j, r in out.items():
        print(j)
        for k, v in r.items():
            print("   ", k, v)
    Path(__file__).with_name("slip.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
