"""KNOB-LOOK: one picture for Gabriel: 24 December, today, A and B on the bow, from above, from the side and from below. Twin meshes of the two dates and the STEP drafts here.

    python -m docs.dryfire.knob_look.picture [draft]    -> docs/cards/KNOB-LOOK_shapes.png"""
import json
import sys

import matplotlib
import numpy as np
import pyvista as pv

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from docs.dryfire.knob_look import model as M  # noqa: E402
from tools.fe.twin import part_mesh  # noqa: E402

BG, INK, GOOD, BAD = "#eceef2", "#1d232b", "#1f6f3f", "#a3271f"
ALU, BAR, BLACK, ZINC, CORD = "#c3c9d1", "#959da8", "#33373d", "#b4bac1", "#2b2b2d"
OLD, NOW = "px2_2026-12-22", "px2_2026-12-30"
OWN = ("Tensioner#", "CableKnob#", "M6x20", "M6 Washer#", "M6 Nut#", "M8x12", "M8 Washer#", "M8 Nut#", "LoadCable")
CAM_END = np.array([-51.0, 96.0, 21.2])
DRAFT = "draft" in sys.argv


def step(name, aff):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    w = occ.importShapes(str(M.HERE / name))
    occ.affineTransform(w, aff)
    occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 3.0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
    gmsh.model.mesh.generate(2)
    tag, x, _ = gmsh.model.mesh.getNodes()
    at = np.zeros((int(tag.max()) + 1, 3))
    at[tag.astype(int)] = x.reshape(-1, 3)
    tri = gmsh.model.mesh.getElementsByType(2)[1].astype(int).reshape(-1, 3)
    gmsh.finalize()
    return pv.PolyData(at, np.c_[np.full(len(tri), 3), tri].ravel()).clean().compute_normals(auto_orient_normals=True, split_vertices=False)


def tint(n):
    if n.startswith(("LoadPrimary", "25mm Limb", "LimbC")):
        return CORD
    if "Dowel" in n:
        return ALU
    return BLACK if n.startswith(("M2", "M3", "M4", "M5", "M6", "MirrorM", "Safety")) else ALU


def cable(side, floor, zg, throat):
    """The eye in its groove and the two legs, drawn the same way for all."""
    s = np.array([1, side])
    c, d = M.S * s, M.D * s
    n = np.array([-d[1], d[0]])
    r = floor / 2 + 1.4785
    a = np.arccos(r / throat)
    th = np.linspace(a, 2 * np.pi - a, 90)
    eye = [np.r_[c + r * (np.cos(q) * d + np.sin(q) * n), zg] for q in th]
    end = np.r_[c + throat * d, zg]
    p = [end + k * (eye[0] - end) for k in np.linspace(0, 1, 12)[:-1]] + eye + [eye[-1] + k * (end - eye[-1]) for k in np.linspace(0, 1, 12)[1:]]
    out = [(pv.lines_from_points(np.array(p)).tube(radius=1.42, n_sides=20), CORD), (pv.Line(end - np.r_[1.5 * d, 0], CAM_END * [1, side, 1]).tube(radius=1.7, n_sides=20), CORD)]
    return out


def cyl(c, r, z0, z1, n=90):
    return pv.Cylinder(center=(c[0], c[1], (z0 + z1) / 2), direction=(0, 0, 1), radius=r, height=z1 - z0, resolution=n)


def twin(sets, floor, zg, throat):
    out = []
    for p in json.loads((M.G.REPO / f"data/meshes/{sets}/parts.json").read_text(encoding="utf-8"))["parts"]:
        n = p["node"]
        if n.startswith(OWN) and not n.startswith("LoadCable"):
            out.append((part_mesh(n, sets), BAR if n.startswith("Tens") else ALU if n.startswith("CableKnob") else BLACK if "x" in n else ZINC))
    return out + [q for s in (1, -1) for q in cable(s, floor, zg, throat)]


def shapes():
    a = M.G.AFFINE
    k = [1, 0, 0, M.S[0], 0, 1, 0, M.S[1], 0, 0, 1, M.Z1]
    b = [(step("Tensioner_B.step", a), BAR)]
    for s in (1, -1):
        b.append((step("CableKnob_B.step", [1, 0, 0, M.S[0], 0, 1, 0, s * M.S[1], 0, 0, 1, M.Z1]), ALU))
        c = M.S * [1, s]
        b += [(cyl(c, 6.0, 9.4, 10.4), BLACK), (pv.Cylinder(center=(c[0], c[1], 9.39), direction=(0, 0, 1), radius=2.3, height=0.06, resolution=6), "#0c0d0f")]
        b += cable(s, 16.6, 21.0, 23.5)
    del k
    one = [(step("Tensioner_A.step", a), BAR)] + [q for s in (1, -1) for q in cable(s, 16.6, 21.0, 23.5)]
    return one, b


def shot(meshes, cam, size, zoom, flat=False):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
    p.set_background(BG)
    for m, c in meshes:
        m = pv.wrap(m) if not isinstance(m, pv.DataSet) else m
        p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, ambient=0.25, diffuse=0.75, specular=0.2)
        if m.n_cells < 400000:
            e = m.extract_feature_edges(32, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
            if e.n_points:
                p.add_mesh(e, color="#20252c", line_width=1.4)
    p.camera_position = cam
    if flat:
        p.enable_parallel_projection()
        p.camera.parallel_scale = zoom
    else:
        p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    im = p.screenshot(return_img=True)
    p.close()
    return im


def main():
    base = [(part_mesh(q["node"], NOW), tint(q["node"])) for q in json.loads((M.G.REPO / f"data/meshes/{NOW}/parts.json").read_text(encoding="utf-8"))["parts"] if not q["node"].startswith(OWN)]
    a, b = shapes()
    g = json.loads((M.HERE / "export.json").read_text(encoding="utf-8"))
    was, now = 79.2, g["today"]["all_g"]
    cut = lambda k: f"{g[k]['all_g']:.0f} g, {now - g[k]['all_g']:.0f} g lighter"  # noqa: E731
    cols = [("24 December", "screw flush on top,\nscrew end and nut below", twin(OLD, 12.0, 20.0, 14.0), BAD, (1, 3), ["Above the arm: 4.5 mm", "Below the arm: 7.9 mm", f"{was:.0f} g", "Screw bends in a dry fire", "", ""]),
            ("Today", "big screw heads", twin(NOW, 15.0, 21.0, 22.0), BAD, (0, 1), ["Above the arm: 12 mm", "Below the arm: 10 mm", f"{now:.0f} g", "Holds a dry fire", "Bar: 2 set-ups. Each knob: 2", "Buy screws, washers, nuts", "Cable stretched: bigger knob"]),
            ("A: one piece", "post milled with the bar, like the cams", a, GOOD, (1, 3), ["Above the arm: 4.5 mm", "Below the arm: 0", cut("A"), "Holds a dry fire", "Bar: 2 set-ups. No knob", "Nothing to buy", "Cable stretched: make a new cable"]),
            ("B: separate knob", "one flush screw, from below", b, GOOD, (1, 3), ["Above the arm: 4.5 mm", "Below the arm: 0", cut("B"), "Holds a dry fire", "Bar: 2 set-ups. Each knob: 2", "Buy 2 small screws", "Cable stretched: bigger knob"])]
    f = 0.5 if DRAFT else 1.0
    size = (int(1000 * f), int(860 * f))
    side = (int(1000 * f), int(560 * f))
    c0 = np.array([-190.5, 38.5, 15.0])
    look = M.D[1] * np.array([1, 0, 0]) - M.D[0] * np.array([0, 1, 0])      # square to the cable, so it runs across the picture
    cams = [("From above", [(-95.0, 175.0, 260.0), (-196.0, 13.0, 14.0), (0, 0, 1)], size, 1.9, False),
            ("From the side\n(limbs left out)", [tuple(c0 + 200 * np.array([0, 1, 0.0]) + [0, 0, 0]), tuple(c0), (0, 0, 1)], side, 19.0, True),
            ("From below", [(-120.0, 190.0, -190.0), (-193.0, 20.0, 12.0), (0, 0, 1)], size, 1.9, False)]
    del look
    fig = plt.figure(figsize=(24, 21.5), facecolor=BG)
    fig.text(0.5, 0.978, "Cable knobs without the big screw heads", ha="center", va="center", fontsize=42, weight="bold", color=INK)
    tops, hs = [0.898, 0.622, 0.452], [0.27, 0.165, 0.27]
    for i, (title, sub, own, col, bold, lines) in enumerate(cols):
        x0 = 0.035 + i * 0.241
        fig.text(x0 + 0.118, 0.945, title, ha="center", va="center", fontsize=31, weight="bold", color=INK)
        fig.text(x0 + 0.118, 0.916, sub, ha="center", va="center", fontsize=20, color=INK, linespacing=1.0)
        for (name, cam, sz, zoom, flat), t, h in zip(cams, tops, hs):
            ax = fig.add_axes([x0, t - h, 0.236, h])
            rest = base if not flat else [q for q in base if q[0].bounds[1][1] < 30]      # from the side the limbs would hide the bar: left out
            ax.imshow(shot(rest + own, cam, sz, zoom, flat))
            ax.set_axis_off()
            if not i:
                fig.text(0.018, t - h / 2, name, rotation=90, ha="center", va="center", fontsize=24, weight="bold", color=INK)
        for j, q in enumerate(lines):
            strong = j in bold
            fig.text(x0 + 0.118, 0.168 - j * 0.0215, q, ha="center", va="center", fontsize=22, weight="bold" if strong else "normal", color=col if strong else INK)
    fig.text(0.5, 0.012, "Strength by calculation, nothing tested. In a dry fire one hidden rear edge of the bar comes close to its limit in A and B, as it does today.", ha="center", va="center", fontsize=18, color=INK)
    out = M.G.REPO / ("scratch/knob_look/draft.png" if DRAFT else "docs/cards/KNOB-LOOK_shapes.png")
    fig.savefig(out, dpi=60 if DRAFT else 85, facecolor=BG)
    print(out)


if __name__ == "__main__":
    main()
