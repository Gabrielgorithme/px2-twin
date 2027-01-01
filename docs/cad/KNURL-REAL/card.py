"""The close-up, old beside new, from SolidWorks' exports of the left side wood (scratch/cad/{old_,new_}Left.step) -> docs/cards/KNURL-REAL_old_new.png"""
import tempfile
from pathlib import Path

import cascadio
import numpy as np
import pyvista as pv
import trimesh
from PIL import Image, ImageDraw, ImageFont


def mesh(f):
    with tempfile.TemporaryDirectory() as t:
        g = Path(t) / "a.glb"
        cascadio.step_to_glb(f, str(g), 0.008, 0.15)
        s = trimesh.load(g, process=False)
        m = s.to_geometry() if hasattr(s, "to_geometry") else s.dump(concatenate=True)
    k = 1000 if np.ptp(m.vertices, axis=0).max() < 1 else 1
    return pv.PolyData.from_regular_faces(np.asarray(m.vertices) * k, np.asarray(m.faces))


def shot(m, aim, off, high, size):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    try:
        p.set_background("white")
        p.add_mesh(m.compute_normals(split_vertices=True, feature_angle=20), color=(.62, .40, .23), smooth_shading=True, specular=.25, specular_power=18, ambient=.22)
        e = m.clean(tolerance=1e-6).extract_feature_edges(feature_angle=28, boundary_edges=False, non_manifold_edges=False)
        p.add_mesh(e, color=(.16, .09, .04), line_width=2.5, lighting=False)
        for pos, i in (((60, 60, 90), .85), ((-90, 60, 10), .35)):
            p.add_light(pv.Light(position=tuple(np.add(aim, pos)), focal_point=aim, intensity=i, light_type="scene light"))
        p.camera_position = [tuple(np.add(aim, off)), aim, (0, 0, 1)]
        p.camera.parallel_projection = True
        p.camera.parallel_scale = high / 2
        p.enable_anti_aliasing("ssaa")
        return Image.fromarray(p.screenshot(return_img=True))
    finally:
        p.close()


F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/segoeui" + ("b" if b else "") + ".ttf", s)
W, H, P = 585, 860, 10
c = Image.new("RGB", (2 * W + 3 * P, H + 150), "white")
d = ImageDraw.Draw(c)
d.text((P + 4, 6), "Grip wood: grooves now round, as the ball cutter leaves them", fill="black", font=F(34, True))
for i, (t, n, col) in enumerate((("old_", "Before: flat bottom", "#555555"), ("new_", "Now: round, 0.8 deep", "#0a6b2d"))):
    x = P + i * (W + P)
    d.text((x + 4, 62), n, fill=col, font=F(34, True))
    c.paste(shot(mesh(f"scratch/cad/{t}Left.step"), (5.5, 13.5, -52), (-45, 60, 28), 24, (W, H)), (x, 130))
c.save("docs/cards/KNURL-REAL_old_new.png", optimize=True)
