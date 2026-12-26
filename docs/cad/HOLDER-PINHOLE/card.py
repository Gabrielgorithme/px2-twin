"""HOLDER-PINHOLE: old against new, the rear limb holder cut along its middle (sizes from the saved CAD, mm).   python docs/cad/HOLDER-PINHOLE/card.py -> old_new.png"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

fig, ax = plt.subplots(2, 1, figsize=(12, 7.6), dpi=100, facecolor="white")
for a, x, r, tip, c, R, title, col in ((ax[0], -43.0, 4, 8.3, 1.6, 2.0, "Old: 8 mm pin", "#b5483a"), (ax[1], -44.5, 5, 9.0, 2.0, 1.0, "New: 10 mm pin, a little further back", "#2f7d4f")):
    t = np.linspace(np.pi, np.pi / 2, 30)
    a.add_patch(Rectangle((-58, -3.5), 39, 7.5, color="#d3d7de"))
    a.add_patch(Polygon(np.r_[np.c_[-61 + R + R * np.cos(t), 8.5 - R + R * np.sin(t)], [[-27, 8.5], [-27, 4], [-58, 4], [-58, -1.85], [-61, -1.85]]], color="#6d9eeb"))
    for s, ahead in ((-54.5, 0), (-31.5, 3)):
        a.add_patch(Rectangle((s - 3.75, 7.5), 7.5 + ahead, 3, color="white"))
        a.add_patch(Rectangle((s - 2, -0.5), 4, 8, color="#8a8f98"))
        a.add_patch(Rectangle((s - 3.5, 7.5), 7, 4, color="#8a8f98"))
    e = c * np.tan(np.radians(15))
    a.add_patch(Polygon([[x - r, tip - c], [x - r + e, tip], [x + r - e, tip], [x + r, tip - c], [x + r, tip - 12 + c], [x + r - e, tip - 12], [x - r + e, tip - 12], [x - r, tip - 12 + c]], fc="#f3c14b", ec="#6b4e00", lw=1.5))
    a.text(x, 2, "steel\npin", ha="center", va="center", fontsize=14)
    a.set(xlim=(-64, -17), ylim=(-4.6, 14.5), aspect="equal")
    a.axis("off")
    a.text(-64, 14, title, fontsize=20, va="top", weight="bold", color=col)
fig.suptitle("Rear limb holder: a thicker pin spreads the pull", fontsize=21)
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.93, hspace=0.02)
fig.savefig(__file__.replace("card.py", "old_new.png"), facecolor="white")
