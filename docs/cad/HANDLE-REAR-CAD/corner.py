"""close-up of the bow piece's low corner from the STEP exports: corner.py <old.step> -> scratch/cad/pic/{old,new}_corner_close.png"""
import sys
sys.path.insert(0, "docs/cad/HANDLE-REAR-CAD")
import build123d as b
import numpy as np
import pyvista as pv
from against import surf

for t, f in (("old", sys.argv[1]), ("new", "docs/cad/HANDLE-REAR-CAD/step/HandleBowPiece.step")):
    m, _ = surf(f)
    p = pv.Plotter(off_screen=True, window_size=(1000, 545))
    try:
        p.set_background("#2b2f34")
        p.add_mesh(pv.make_tri_mesh(m.vertices, m.faces), color="#aab2c8", specular=.25, smooth_shading=False)
        for e in b.import_step(f).edges():
            q = np.array([(v.X, v.Y, v.Z) for v in e.positions(np.linspace(0, 1, 40))])
            p.add_mesh(pv.lines_from_points(q), color="black", line_width=2)
        p.camera_position = [(40, 62, -52), (7, 13, -12), (0, 0, 1)]
        p.camera.view_angle = 16
        p.enable_anti_aliasing("ssaa")
        p.screenshot(f"scratch/cad/pic/{t}_corner_close.png")
    finally:
        p.close()
