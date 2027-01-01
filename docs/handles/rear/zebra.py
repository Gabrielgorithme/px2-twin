"""reflection stripes across the seam: zebra.py OUT name[,name] view[,view]. A kink between two skins shows as a broken stripe"""
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
import pyvista as pv
from PIL import Image
from sheet import scene_of
from view import V

V.update(close=((-372, 128, -62), (-303, 15, -2), (0, 0, 1), 22), low=((-345, 105, -75), (-302, 12, -2), (0, 0, 1), 24))
SKIN = ("HandleBone", "HandleWood", "HandleCheek", "HandleLeft", "HandleRight", "HandleBowPiece", "HandleSeal")


def zebra(o, v, size=(800, 700)):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#e9ebef")
    c = V[v]
    for n, m in o.items():
        if not n.startswith(SKIN):
            p.add_mesh(m, color="#c9ccd2")
            continue
        m = m.clean().compute_normals(split_vertices=True, feature_angle=25, consistent_normals=False)
        nn, d = m.point_data["Normals"], m.points - np.array(c[0])
        d = d / np.linalg.norm(d, axis=1)[:, None]
        r = d - 2 * (d * nn).sum(1)[:, None] * nn
        m["s"] = np.arctan2(r[:, 2], np.hypot(r[:, 0], r[:, 1])) * 14
        m["k"] = (np.sin(m["s"]) > 0).astype(float) * 0 + np.clip(np.sin(m["s"]) * 4, -1, 1)
        p.add_mesh(m, scalars="k", cmap=["#20242c", "#f4f4f4"] if "Wood" not in n and "Cheek" not in n else ["#3a1f0c", "#e3b083"], n_colors=2, show_scalar_bar=False, lighting=False, interpolate_before_map=True)
    p.camera_position = [c[0], c[1], c[2]]
    p.camera.view_angle = c[3]
    p.enable_anti_aliasing("ssaa")
    im = p.screenshot(return_img=True)
    p.close()
    return im


if __name__ == "__main__":
    ns, vs = sys.argv[2].split(","), sys.argv[3].split(",")
    c = Image.new("RGB", (800 * len(vs), 700 * len(ns)))
    for j, n in enumerate(ns):
        o = scene_of(n)
        for i, v in enumerate(vs):
            c.paste(Image.fromarray(zebra(o, v)), (800 * i, 700 * j))
    c.save(sys.argv[1])
