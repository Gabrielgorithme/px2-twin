"""CAM-FEET: the picture for Gabriel. t5 beside a study shape, string side, changed surface orange.
  python -m docs.cam_feet.stills n1 docs/cards/CAM-FEET_need.png"""
import sys

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

from docs.cam_feet.shape import step_of
from docs.cam_flow import stills
from docs.cam_tracks.stills import GREY

ORANGE = (240, 120, 20)


def changed(m, ref, tol=0.05):
    X, T, _ = m
    s = pv.PolyData(ref[0], np.c_[np.full(len(ref[1]), 3), ref[1]].ravel())
    d = np.abs(pv.PolyData(X[T].mean(1)).compute_implicit_distance(s)["implicit_distance"])
    c = np.tile(np.array(GREY, np.uint8), (len(T), 1))
    c[d > tol] = ORANGE
    return c


def shot(m, col, size):
    """Almost square onto the string side. Edges drawn, or faces of the same grey run together."""
    s = pv.PolyData(m[0], np.c_[np.full(len(m[1]), 3), m[1]].ravel())
    s.cell_data["c"] = col
    p = pv.Plotter(off_screen=True, window_size=size)
    try:
        p.set_background("white")
        p.add_mesh(s, scalars="c", rgb=True, ambient=0.35, diffuse=0.65)
        p.add_mesh(s.extract_feature_edges(feature_angle=18, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color="#333333", line_width=2)
        d = np.array([-0.25, 0.3, 1.0])
        p.camera.focal_point = f = (3.0, 10.0, 0.0)
        p.camera.position = np.array(f) + 150 * d / np.linalg.norm(d)
        p.camera.up = (0, 1, 0)
        p.camera.parallel_projection = True
        p.camera.parallel_scale = 22
        return p.screenshot(return_img=True)
    finally:
        p.close()


if __name__ == "__main__":
    tag, out = sys.argv[1:3]
    F = lambda n: ImageFont.truetype("arial.ttf", n)  # noqa: E731
    import gmsh
    put = gmsh.option.setNumber
    gmsh.option.setNumber = lambda k, v: put(k, 40 if k == "Mesh.MeshSizeFromCurvature" else v)
    stills.step_of = step_of
    a, b = stills.mesh("t5"), stills.mesh(tag)
    size = (700, 780)
    im = np.hstack([shot(a, np.tile(np.array(GREY, np.uint8), (len(a[1]), 1)), size), shot(b, changed(b, a), size)])
    g = Image.new("RGB", (1400, 1010), "white")
    g.paste(Image.fromarray(im), (0, 150))
    d = ImageDraw.Draw(g)
    d.text((700, 16), "Even a bulkier cam misses the dry-fire target", font=F(44), fill="#111", anchor="ma")
    d.text((350, 92), "Kept: today's plan", font=F(38), fill="#111", anchor="ma")
    d.text((1050, 92), "Tried: orange changed", font=F(38), fill="#111", anchor="ma")
    d.line((700, 100, 700, 930), fill="#ccc", width=2)
    d.text((700, 945), sys.argv[3] if len(sys.argv) > 3 else "", font=F(32), fill="#111", anchor="ma")
    g.save(out)
