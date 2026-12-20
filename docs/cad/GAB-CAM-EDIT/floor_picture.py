"""GAB-CAM-EDIT: the card picture docs/cards/GAB-CAM-EDIT_floor.png.

The cam floor end seen from the window side, as the top of the material along the lobe wall 0.12 mm from the wall
read from STEPs with CAM-FLOOR's top_profile (gmsh isInside, 0.02 mm along, 0.005 mm up):
- before: Gabriel's LeftCam before the edit = FE-1212 trial 18 (docs/fe/inputs/LeftCam_2026-12-12_trial18.step;
  same inventory as his backup file, CAM-FLOOR read-back);
- after: his LeftCam as saved by GAB-CAM-EDIT (STEP exported after the last save, scratch/gce/, not committed;
  it is face-for-face CAM-FLOOR's copy over the floor-end box);
- CAM-FLOOR's copy (docs/fe/inputs/LeftCam_FLOOR_rampdown.step), dotted, to show the two coincide.

  python -m docs.cad.GAB-CAM-EDIT.floor_picture   (or: python docs/cad/GAB-CAM-EDIT/floor_picture.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from docs.cam_floor.steps_picture import top_profile  # noqa: E402

S_OFF = 0.12
AFTER = "scratch/gce/LeftCam_GAB-CAM-EDIT.step"
CURVES = (
    ("docs/fe/inputs/LeftCam_2026-12-12_trial18.step", "#1f5fa8", "-", 2.4, "before: 0.2 mm step with an R0.2 foot"),
    (AFTER, "#d9661f", "-", 3.2, "after (his saved LeftCam): 30° ramp into an R0.5 foot"),
    ("docs/fe/inputs/LeftCam_FLOOR_rampdown.step", "#222222", ":", 1.6, "CAM-FLOOR's proved copy (same line)"),
)


def main() -> None:
    ts = np.arange(-0.6, 0.81, 0.02)
    fig, ax = plt.subplots(figsize=(12.0, 5.0))
    fig.patch.set_facecolor("white")
    for step, col, ls, lw, lab in CURVES:
        z = top_profile(step, S_OFF, ts)
        ax.plot(ts, z, ls, color=col, lw=lw, label=lab)
    ax.axhline(0.6, color="#888", lw=0.8, ls="--")
    ax.text(-0.58, 0.615, "raised floor z 0.6 (unchanged)", fontsize=9, color="#555")
    ax.axhline(0.4, color="#888", lw=0.8, ls="--")
    ax.text(-0.58, 0.415, "floor drop z 0.4 (unchanged)", fontsize=9, color="#555")
    ax.set_xlabel("along the lobe wall, mm (0 = the old step; + toward the string track)")
    ax.set_ylabel("height above the cam face, mm")
    ax.set_ylim(0.2, 1.0)
    ax.set_title("LeftCam floor end, side view, 0.12 mm from the lobe wall (CAD). "
                 "Fatigue share there 0.928 -> 0.810 (limit 1.0); string gap >= 1.032 mm (limit 1.0); simulated, CAM-FLOOR",
                 fontsize=9.5)
    ax.legend(fontsize=9, loc="upper right")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    out = REPO / "docs" / "cards" / "GAB-CAM-EDIT_floor.png"
    fig.savefig(out, dpi=100)
    print("wrote", out)


if __name__ == "__main__":
    main()
