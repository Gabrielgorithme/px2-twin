"""CAM-FLOOR: the card picture docs/cards/CAM-FLOOR_steps.png.

Left: the floor end seen from the window side, today (Gabriel's LeftCam, FE-1212 trial 18) against the ramped floor end
(CAD trial), as the top of the material along the lobe wall, read from the two STEPs (gmsh isInside, 0.02 mm along, 0.005 mm in height).
Right: the fatigue factor u at the 190 gr design shot and the string clearance, old -> new, from factors.json.

  python docs/cam_floor/steps_picture.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import gmsh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
O_W = np.array([-1.60292, 16.07035])
T_W = np.array([0.371270, 0.928526]) / np.linalg.norm([0.371270, 0.928526])
S_W = np.array([T_W[1], -T_W[0]])
STEPS = {"today": "docs/fe/inputs/LeftCam_2026-12-12_trial18.step", "ramp": "docs/fe/inputs/LeftCam_FLOOR_rampdown.step"}


def top_profile(step: str, s: float, ts: np.ndarray) -> np.ndarray:
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(REPO / step))
        gmsh.model.occ.synchronize()
        out = []
        for t in ts:
            xy = O_W + t * T_W + s * S_W
            def inside(z: float) -> bool:
                return bool(gmsh.model.isInside(3, 1, [float(xy[0]), float(xy[1]), float(z)]))
            top = np.nan
            for z in np.arange(1.3, 0.0, -0.05):   # coarse scan down, then bisect to 0.005 mm
                if inside(z):
                    lo, hi = z, z + 0.05
                    while hi - lo > 0.005:
                        mid = 0.5 * (lo + hi)
                        lo, hi = (mid, hi) if inside(mid) else (lo, mid)
                    top = lo
                    break
            out.append(top)
        return np.array(out)
    finally:
        gmsh.finalize()


def main() -> None:
    fac = json.loads((HERE / "factors.json").read_text(encoding="utf-8"))
    ts = np.arange(-1.4, 0.81, 0.02)
    fig, (a0, a1) = plt.subplots(1, 2, figsize=(12.0, 5.0), gridspec_kw=dict(width_ratios=[1.35, 1.0]))
    fig.patch.set_facecolor("white")
    for name, col, lab in (("today", "#1f5fa8", "today (R0.2 step foot)"), ("ramp", "#d9661f", "re-shaped (R0.5 foot + 30° ramp)")):
        for s, ls in ((0.25, "-"), (0.05, ":")):
            z = top_profile(STEPS[name], s, ts)
            a0.plot(ts, z, ls, color=col, lw=2.2 if ls == "-" else 1.4,
                    label=f"{lab}, {('0.25 mm from the wall (on the R0.5 floor round)' if s > 0.1 else '0.05 mm from the wall')}")
    a0.axhline(0.6, color="#888", lw=0.8, ls="--")
    a0.text(-1.38, 0.615, "floor z 0.6 (nothing above it may come nearer the string)", fontsize=8, color="#555")
    a0.annotate("R0.5 foot, then 30° ramp\n(r0.5 cutter, from the string side)", xy=(0.15, 0.52), xytext=(-1.3, 0.2),
                arrowprops=dict(arrowstyle="->", color="#d9661f"), fontsize=9, color="#d9661f")
    a0.annotate("today's 0.2 mm step\nwith an R0.2 foot", xy=(0.0, 0.5), xytext=(0.25, 0.85),
                arrowprops=dict(arrowstyle="->", color="#1f5fa8"), fontsize=9, color="#1f5fa8")
    a0.set_xlabel("along the lobe wall, mm (0 = today's step; + toward the string track)")
    a0.set_ylabel("height above the cam face z, mm")
    a0.set_ylim(0.0, 1.3)
    a0.set_title("Cam floor end, side view (CAD, both shapes)", fontsize=11)
    a0.legend(fontsize=7.5, loc="upper right")
    a0.grid(alpha=0.25)

    rows = fac["card_rows"]
    labels = [r["label"] for r in rows]
    y = np.arange(len(rows))[::-1]
    for yy, r in zip(y, rows):
        a1.barh(yy + 0.18, r["old"], height=0.34, color="#1f5fa8")
        a1.barh(yy - 0.18, r["new"], height=0.34, color="#d9661f")
        a1.text(r["old"] + 0.01, yy + 0.18, f"{r['old']:.2f}", va="center", fontsize=8.5)
        a1.text(r["new"] + 0.01, yy - 0.18, f"{r['new']:.2f}", va="center", fontsize=8.5)
    a1.axvline(1.0, color="#b00020", lw=1.5)
    a1.text(1.0, len(rows) - 0.45, " limit", color="#b00020", fontsize=9)
    a1.set_yticks(y)
    a1.set_yticklabels(labels, fontsize=8.5)
    a1.set_xlim(0, 1.25)
    a1.set_xlabel("share of the limit used (u), blue today, orange re-shaped")
    a1.set_title("190 gr shot (simulated): fatigue share, string gap", fontsize=10)
    a1.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    out = REPO / "docs" / "cards" / "CAM-FLOOR_steps.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=100)
    print("wrote", out)


if __name__ == "__main__":
    main()
