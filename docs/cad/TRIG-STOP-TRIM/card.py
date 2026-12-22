"""TRIG-STOP-TRIM picture: the wall beside the stop-bolt window, today against trimmed.
    python docs/cad/TRIG-STOP-TRIM/card.py -> docs/cards/TRIG-STOP-TRIM_wall.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import nearest_points  # noqa: E402

import measure as M  # noqa: E402

b = Point(M.cut(M.CC._mesh(M.SC, "SafetyStopBolt#1"), 3.0).centroid).buffer(2.0, 256)
h0, h1 = (M.cut(M.mesh_B("TriggerLeft", t), 3.0) for t in ("before", "edited"))
w0, w1 = M.window(h0, b), M.window(h1, b)
body = max(getattr(h0, "geoms", [h0]), key=lambda p: p.area)
fig, a = plt.subplots(figsize=(12, 8), dpi=100)
a.fill(*np.asarray(body.exterior.coords).T, color="#d5dae1", ec="#5b6470", lw=1.5)
a.fill(*np.asarray(w1.exterior.coords).T, color="#d9534a")
a.fill(*np.asarray(w0.exterior.coords).T, color="white", ec="#5b6470", lw=1.2)
a.fill(*np.asarray(b.exterior.coords).T, color="#8a94a3")
a.text(*b.centroid.coords[0], "stop bolt", ha="center", va="center", color="white", fontsize=15)
p, q = nearest_points(w1.exterior, body.exterior)
a.annotate("", (p.x, p.y), (q.x, q.y), arrowprops={"arrowstyle": "<->", "color": "#1f6fb2", "lw": 3, "shrinkA": 0, "shrinkB": 0})
a.annotate("this wall:\n1.50 mm today\n1.46 mm trimmed", ((p.x + q.x) / 2, (p.y + q.y) / 2), (-231.2, 3.0), fontsize=22,
           color="#1f6fb2", va="center", arrowprops={"arrowstyle": "-", "color": "#1f6fb2", "lw": 1.5})
i = np.argmin(np.asarray(w1.exterior.coords)[:, 1])
a.annotate("red: the 0.13 mm\nto take off", np.asarray(w1.exterior.coords)[i], (-220.3, 0.4), fontsize=17, color="#b3261e", va="center",
           arrowprops={"arrowstyle": "->", "color": "#b3261e", "lw": 1.5})
a.set_xlim(-231.6, -215.6), a.set_ylim(-0.9, 9.8), a.set_aspect("equal"), a.axis("off")
a.set_title("The trim that stops the jam makes one wall a hair thinner", fontsize=20)
fig.tight_layout()
fig.savefig(M.ROOT / "docs/cards/TRIG-STOP-TRIM_wall.png", facecolor="white")
