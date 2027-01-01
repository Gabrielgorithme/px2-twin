"""CAD-RESYNC-TRIM: the sear stop block's squeeze with Gabriel's 0.2 mm rounds on both long edges of its landing face -> block_strain.json.

SEAR-CAD session 18's law (docs/sear_cad/flatface_s18.py block_rows: the face in radial columns, force = E x strain) on its own block "real_b2.5". Two ways:
  rounds    a column under a round is hit late by the round's depth there
  strips    the two 0.2 mm strips carry nothing at all (upper bound; the Effort rows stand on this one)
Same shots, moduli and caps. Labels: simulated (law estimate), moduli as in SEAR-CAD.
    python docs/cad/CAD-RESYNC-TRIM/block_strain.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
S18, R, W = "docs/sear_cad/flatface_s18.json", 0.2, 8.1

sys.path[:0] = [str(REPO / p) for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw")]
import flatface_s17 as F  # noqa: E402


def strain(E, U, r, t, gap):
    """Largest strain once the columns have taken the shot's energy U (N mm)."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        s = (lo + hi) / 2
        e = np.clip(r * s - gap, 0, None) / (t - gap)
        lo, hi = (s, hi) if np.trapezoid(0.5 * E * W * e * e * (t - gap), r) < U else (lo, s)
    return float((np.clip(r * s - gap, 0, None) / (t - gap)).max())


def main():
    b = json.loads((REPO / S18).read_text(encoding="utf-8"))["blocks"]["real_b2.5"]
    r0, t0 = np.array(b["r"]), np.array(b["t"])
    r = np.linspace(r0[0], r0[-1], 3001)
    t = np.interp(r, r0, t0)
    d = np.minimum(r - r[0], r[-1] - r)                                              # from the nearer edge
    gap = np.where(d < R, R - np.sqrt(np.clip(R * R - (R - d) ** 2, 0, None)), 0.0)
    k = d >= R
    out = {"label": "simulated (law estimate)", "source": S18 + " blocks.real_b2.5", "round_mm": R, "face_mm": [round(float(r[-1] - r[0]), 3), W],
           "blocks": {n: {m: {} for m in F.E98} for n in ("sharp", "rounds", "strips")}}
    worst = 0.0
    for m, E in F.E98.items():
        for lab, U in (("408", F.U408), ("600", F.U600)):
            v = {"sharp": strain(E, U, r, t, 0 * r), "rounds": strain(E, U, r, t, gap), "strips": strain(E, U, r[k], t[k], 0 * r[k])}
            worst = max(worst, abs(v["sharp"] / b[m][lab]["strain_max"] - 1))
            for n, x in v.items():
                out["blocks"][n][m][lab] = {"strain_max": round(x, 3)}
    out["method_check_sharp_vs_s18_pct"] = round(100 * worst, 2)
    (HERE / "block_strain.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))


main()
