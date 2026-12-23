"""CUSHION-ONE-OP picture: the rear-pin cushion before and after, from the two CAD tessellations (scratch/cu/cards.npz).
    python docs/cad/CUSHION-ONE-OP/card.py scratch/cu/cards.npz -> docs/cards/CUSHION-ONE-OP_done.png"""
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

Z = np.load(sys.argv[1])
pl = pv.Plotter(off_screen=True, window_size=(1300, 780))
pl.set_background("white")
LOOK = np.array([30.0, -17.0, -17.0])
RIGHT = np.cross([0, 0, 1.0], LOOK) / np.linalg.norm(LOOK[:2])
for tag, dx in (("old", -6.0), ("new", 6.0)):
    t = Z[f"{tag}|2x2 Oblong Slider|RearPin_D5"].astype(float)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None]
    red = (n[:, 2] < -0.99) & (t[..., 2].min(1) > -1.99)             # looks down, and is not the bottom
    t = t + RIGHT * dx
    for m, c in ((red, "#d9342b"), (~red, "#c9d3df")):
        if m.any():
            k = int(m.sum())
            pl.add_mesh(pv.PolyData(t[m].reshape(-1, 3), np.c_[np.full(k, 3), np.arange(3 * k).reshape(-1, 3)]), color=c, ambient=0.5, diffuse=0.7)
    mesh = pv.PolyData(t.reshape(-1, 3), np.c_[np.full(len(t), 3), np.arange(3 * len(t)).reshape(-1, 3)]).clean(tolerance=1e-6)
    pl.add_mesh(mesh.extract_feature_edges(25, boundary_edges=False), color="#2b3440", line_width=3)
c = np.array([0, -0.8, 0.2])
pl.camera_position = [tuple(c + LOOK), tuple(c), (0, 0, 1)]
pl.enable_parallel_projection()
pl.camera.parallel_scale = 7.2
pl.add_text("The plastic slider can now be milled from one side", position=(130, 700), font_size=20, color="#222222")
pl.add_text("Old: the tool can't reach\nthe red step from above", position=(110, 40), font_size=17, color="#b3261e")
pl.add_text("New: the wide base goes\nunder the whole slider", position=(760, 40), font_size=17, color="#1f6fb2")
pl.screenshot(str(Path(__file__).resolve().parents[2] / "cards" / "CUSHION-ONE-OP_done.png"))
pl.close()
