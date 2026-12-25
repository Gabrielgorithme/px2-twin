"""SAFE-POCKET-CAD picture: the safety pocket before and after, from the two CAD exports.
    python docs/cad/SAFE-POCKET-CAD/card.py -> docs/cards/SAFE-POCKET-CAD_done.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import margins as M  # noqa: E402


def outline(step, tag):
    _, m = M.load(step, tag)
    s = m.section(plane_origin=[0, 0, -2.625], plane_normal=[0, 0, 1])
    return max((np.asarray(d)[:, :2] for d in s.discrete), key=lambda d: np.ptp(d, axis=0).max())


old, new = outline(M.OLD_STEP, "old"), outline(M.HERE / "TriggerLeft_saved.step", "new")
fig, a = plt.subplots(figsize=(12, 8), dpi=100)
a.fill(*new.T, color="#d5dae1", ec="#1f6fb2", lw=3)
a.plot(*np.vstack([old, old[:1]]).T, color="#d9534a", lw=2.5, ls=(0, (4, 2)))
a.text(6.31, 1.81, "round\npocket", ha="center", va="center", fontsize=19, color="#1f6fb2")
a.annotate("old pocket (red dashes)", (5.0, 3.42), (0.7, 5.0), fontsize=18, color="#b3261e", va="center",
           arrowprops={"arrowstyle": "->", "color": "#b3261e", "lw": 2})
a.annotate("new pocket (blue)", (8.42, 1.5), (11.2, 1.6), fontsize=18, color="#1f6fb2", va="center",
           arrowprops={"arrowstyle": "->", "color": "#1f6fb2", "lw": 2})
a.text(12.6, 4.6, "Trigger stops\nbefore firing by\n1.5° → 2.1°", fontsize=25, weight="bold", color="#222", ha="center", va="center",
       bbox={"boxstyle": "round,pad=0.4", "fc": "white", "ec": "#9aa3af"})
a.set_xlim(0, 15.6), a.set_ylim(-2.6, 7.6), a.set_aspect("equal"), a.axis("off")
a.set_title("Safe now stops the trigger earlier, and goes in more easily", fontsize=22)
fig.tight_layout()
fig.savefig(M.ROOT / "docs/cards/SAFE-POCKET-CAD_done.png")
