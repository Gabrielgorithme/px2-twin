"""LIMB-TWIN card picture: where the twin's limb model holds the limb tip rigidly vs where the redrawn CAD limb does."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
res = json.loads((REPO / "docs/fe/limb/fe_limb_results.json").read_text(encoding="utf-8"))
cl = res["twin_pose_centreline"]
xy = np.array(cl["xy"])
s = cl["s0_mm"] + np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
axle = np.array(res["states"]["latched"]["axle"])
fig, ax = plt.subplots(figsize=(12, 5.2), dpi=100)
ax.plot(xy[:, 0], xy[:, 1], color="#4a4a4a", lw=6, solid_capstyle="butt", label="limb at full draw (new shape)")
for sv, col, txt in ((182.0, "#c0392b", "twin model today: limb held rigid from s 182\n(11-29 snapshot, axle 40 mm further)"),
                     (212.0, "#1f77b4", "redrawn CAD limb: straight part in the LimbClamp\nstarts at s 212 (axle 10 mm further)")):
    p = np.array([np.interp(sv, s, xy[:, 0]), np.interp(sv, s, xy[:, 1])])
    ax.plot(*p, "o", ms=12, color=col)
    ax.annotate(txt, p, xytext=(p[0] - 70, p[1] + (14 if sv < 200 else -16)), fontsize=11, color=col,
                arrowprops=dict(arrowstyle="->", color=col))
ax.plot(*axle, "k+", ms=16, mew=2)
ax.annotate("cam axle", axle, xytext=(axle[0] + 4, axle[1] + 4), fontsize=11)
ax.set_xlim(-200, -55)
ax.set_aspect("equal")
ax.set_xlabel("x, mm (frame B)")
ax.set_ylabel("y, mm")
ax.set_title("The twin's limb-tip model no longer matches the redrawn limb: 30 mm difference in where the grip starts",
             fontsize=12)
ax.legend(loc="lower left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(REPO / "docs/cards/LIMB-TWIN_tipgrip.png")
print("written")
