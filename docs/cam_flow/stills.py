"""CAM-FLOW: 3D stills rendered from the STEP exports (pyvista), saved cam and new one, same view and light, both faces.
  python -m docs.cam_flow.stills out.png tag [tag ...]  |  card out.png  |  groove out.png"""
import sys

import numpy as np
import pyvista as pv
from PIL import Image

from docs.cam_flow.run import step_of
from docs.cam_flow.shape import REPO


def mesh(tag):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(REPO / step_of(tag)))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", 0.8)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 70)
        gmsh.model.mesh.generate(2)
        tag_, X, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(tag_.max()) + 1, int)
        ix[tag_.astype(int)] = np.arange(len(tag_))
        T = ix[np.concatenate(gmsh.model.mesh.getElements(2)[2]).astype(int)].reshape(-1, 3)
        E = [ix[gmsh.model.mesh.getElements(1, k)[2][0].astype(int)].reshape(-1, 2) for _, k in gmsh.model.getEntities(1) if gmsh.model.mesh.getElements(1, k)[2]]
        return X.reshape(-1, 3), T, np.vstack(E)
    finally:
        gmsh.finalize()


def shot(m, back, size=(900, 1000), zoom=1.0, focus=(-8.0, -1.5, 0.0)):
    X, T, _ = m
    s = pv.PolyData(X, np.c_[np.full(len(T), 3), T].ravel()).compute_normals(split_vertices=True, feature_angle=25, auto_orient_normals=True)
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    p.add_mesh(s, color="#b9c0c9", smooth_shading=True, ambient=0.25, diffuse=0.75, specular=0.25, specular_power=20)
    p.add_mesh(s.extract_feature_edges(20, boundary_edges=False, non_manifold_edges=False), color="#30343a", line_width=1.5)
    d = np.array([0.30, -0.28, -1.0 if back else 1.0])
    p.camera.focal_point = focus
    p.camera.position = np.array(focus) + 150 * d / np.linalg.norm(d)
    p.camera.up = (0, 1, 0)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 36 / zoom
    im = p.screenshot(return_img=True)
    p.close()
    return im


def card(out, tags=("cad", "f4")):
    """The picture for Gabriel: saved cam left, new one right, both faces."""
    from PIL import ImageDraw, ImageFont
    F = lambda n: ImageFont.truetype("arial.ttf", n)  # noqa: E731
    rows = [mesh(t) for t in tags]
    im = Image.fromarray(np.vstack([np.hstack([shot(m, b, (700, 780)) for m in rows]) for b in (False, True)]))
    c = Image.new("RGB", (1400, 1560 + 170), "white")
    c.paste(im, (0, 170))
    d = ImageDraw.Draw(c)
    d.text((700, 20), "The cam as one smooth shape you can mill", font=F(46), fill="#111", anchor="ma")
    for x, t in ((350, "Today"), (1050, "New")):
        d.text((x, 100), t, font=F(42), fill="#111", anchor="ma")
    for y, t in ((190, "string side"), (970, "cable side")):
        d.text((20, y), t, font=F(26), fill="#666")
    d.line((700, 110, 700, 1720), fill="#ccc", width=2)
    c.save(out)


def groove(out, tags=("f2", "f4")):
    """Close-up of the cable groove's end by the arm: as drawn, and as the cutter leaves it."""
    Image.fromarray(np.hstack([shot(mesh(t), True, (800, 800), 3.2, (10.0, -3.5, -2.0)) for t in tags])).save(out)


if __name__ == "__main__":
    if sys.argv[1] == "card":
        card(sys.argv[2])
    elif sys.argv[1] == "groove":
        groove(sys.argv[2])
    else:
        rows = [mesh(t) for t in sys.argv[2:]]
        Image.fromarray(np.vstack([np.hstack([shot(m, b) for m in rows]) for b in (False, True)])).save(sys.argv[1])
