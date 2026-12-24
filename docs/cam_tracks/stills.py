"""CAM-TRACKS: the picture for Gabriel. Left f4 with its grooves coloured (green stays, orange filled), right the new cam; both faces.
  python -m docs.cam_tracks.stills t5 out.png"""
import sys

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree

from docs.cam_flow import passes, stills
from docs.cam_flow.shape import SHAPES as FLOW, POST, cable_path
from docs.cam_tracks.run import step_of
from docs.cam_tracks.shape import SHAPES, paths

STAYS, GONE, GREY = (46, 155, 87), (240, 120, 20), (185, 192, 201)


def on_tool(C, P, side):
    """Triangle centres lying on the head's own surface along path P."""
    rho = cKDTree(P).query(C[:, :2])[0]
    d = 1.5 - np.hypot(np.maximum(rho - 1.5, 0), C[:, 2] - side * 2.1)
    return (np.abs(d) < 0.03) & (np.abs(np.abs(C[:, 2]) - 2.1) < 1.48)


def colours(m, tag):
    X, T, _ = m
    C = X[T].mean(1)
    pts = lambda p: passes.points(p)[0]  # noqa: E731
    old = [(pts(passes.string_path()), 1), (pts([("arc", POST, 5.5, 0, 360)]), 1), (pts(cable_path(FLOW["f4"])), -1)]
    new = [(pts(p), -1 if k == "cable" else 1) for k, p in paths(SHAPES[tag]).items()]
    was, stays = (np.any([on_tool(C, P, s) for P, s in q], axis=0) for q in (old, new))
    c = np.tile(np.array(GREY, np.uint8), (len(T), 1))
    c[was] = GONE
    c[was & stays] = STAYS
    return c


def shot(m, back, col=None, size=(700, 780)):
    X, T, _ = m
    s = pv.PolyData(X, np.c_[np.full(len(T), 3), T].ravel())
    if col is not None:
        s.cell_data["c"] = col
    s = s.compute_normals(split_vertices=True, feature_angle=25, auto_orient_normals=True)
    p = pv.Plotter(off_screen=True, window_size=size)
    try:
        p.set_background("white")
        p.add_mesh(s, smooth_shading=True, ambient=0.3, diffuse=0.7, specular=0.2, specular_power=20, **(dict(scalars="c", rgb=True) if col is not None else dict(color="#b9c0c9")))
        d = np.array([0.72, -0.42, -1.0 if back else 1.0])                 # tilted more than CAM-FLOW's card: the grooves are on the edge
        p.camera.focal_point = f = (-8.0, -1.5, 0.0)
        p.camera.position = np.array(f) + 150 * d / np.linalg.norm(d)
        p.camera.up = (0, 1, 0)
        p.camera.parallel_projection = True
        p.camera.parallel_scale = 36
        return p.screenshot(return_img=True)
    finally:
        p.close()


def card(tag, out):
    F = lambda n: ImageFont.truetype("arial.ttf", n)  # noqa: E731
    import gmsh
    put = gmsh.option.setNumber                                         # 36 facets a turn are enough at this size, and mesh in a fraction of the time
    gmsh.option.setNumber = lambda k, v: put(k, 36 if k == "Mesh.MeshSizeFromCurvature" else v)
    a, b = stills.mesh("f4"), stills.mesh(tag)
    print("meshed", len(a[1]), len(b[1]), flush=True)
    c = colours(a, tag)
    im = Image.fromarray(np.vstack([np.hstack([shot(a, k, c), shot(b, k)]) for k in (False, True)]))
    g = Image.new("RGB", (1400, 1560 + 230), "white")
    g.paste(im, (0, 230))
    d = ImageDraw.Draw(g)
    d.text((700, 18), "Grooves only where the string or cable goes", font=F(46), fill="#111", anchor="ma")
    d.text((350, 90), "Smooth cam you approved", font=F(38), fill="#111", anchor="ma")
    d.text((1050, 90), "New", font=F(38), fill="#111", anchor="ma")
    for x, q, t in ((90, STAYS, "groove stays"), (370, GONE, "groove filled")):
        d.rectangle((x, 158, x + 34, 192), fill=q)
        d.text((x + 46, 175), t, font=F(30), fill="#333", anchor="lm")
    for y, t in ((240, "string side"), (1020, "cable side")):
        d.text((20, y), t, font=F(26), fill="#666")
    d.line((700, 100, 700, 1780), fill="#ccc", width=2)
    g.save(out)


if __name__ == "__main__":
    stills.step_of = step_of
    card(*sys.argv[1:3])
