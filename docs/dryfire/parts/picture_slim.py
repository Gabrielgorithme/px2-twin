"""DRYFIRE-PARTS-SLIM: the picture for Gabriel. Today, the first proposal and the slim one on the bow, same camera, and the cut through the safety button.
Meshes: twin set px2_2026-12-22 and the STEP exports.

    python -m docs.dryfire.parts.picture_slim <slim case>      -> docs/cards/DRYFIRE-PARTS-SLIM_look.png"""
from __future__ import annotations

import json
import sys

import matplotlib
import numpy as np
import pyvista as pv

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from docs.dryfire.parts import geom as G  # noqa: E402
from docs.dryfire.parts.tens import CASES, D, M8  # noqa: E402
from docs.tens_resolve.slot_nose.clearance import surface  # noqa: E402

BG, NEW, INK, WARM = "#eceef2", "#f3bd80", "#1d232b", "#c2410c"
OWN = ("Tensioner#", "CableKnob#", "M6x20", "M6 Washer#", "M6 Nut#", "LoadCable")
CAM_END = np.array([-51.0, 96.0, 21.2])      # the cable's far end in the twin's mesh set
X_CUT = -209.5                               # the safety button's axis


def twin():
    from tools.fe.twin import part_mesh
    names = [p.get("node") or p.get("name") for p in json.loads((G.REPO / "data/meshes/px2_2026-12-22/parts.json").read_text(encoding="utf-8"))["parts"]]
    return {n: part_mesh(n) for n in names}


def tint(n):
    if n.startswith(("LoadCable", "LoadPrimary", "25mm Limb")):
        return "#2b2b2d"
    if n.startswith(("M2", "M3", "M4", "M5", "M6", "Safety")):
        return "#3a3f46"
    return "#c3c9d1"


def cylinder(c, r, z0, z1):
    return pv.Cylinder(center=(c[0], c[1], 0.5 * (z0 + z1)), direction=(0, 0, 1), radius=r, height=z1 - z0, resolution=72)


def joint(kw, side):
    """Knob, screw with its socket, nut, washer and the cable with its eye, on one side."""
    c = G.F * [1, side]
    zs, zt, zg, rk = G.Z_TOP + kw["shape"].get("rise", 0.0), kw["zt"], kw["zg"], kw["knob_r"]
    zb = G.Z_BOT - kw["shape"]["drop"]
    _, _, dk, hk = M8.values()
    rw, tw = kw.get("wash") or (8.0, 1.6)
    t = np.linspace(0, np.pi, 24)
    prof = [(rk, zg - 1.5), *[(rk - 1.5 * np.sin(a), zg - 1.5 * np.cos(a)) for a in t], (rk, zg + 1.5), (rk, zt), (5.0, zt)]
    foot = kw.get("foot_r", rk)
    if foot < rk:
        prof = [q for q in prof if q[1] > zg - np.sqrt(1.5**2 - (rk - foot) ** 2) and q[0] <= rk]
        prof = [q for q in prof if q[1] > zg or q[0] <= foot + 1e-6]
    prof = [(5.0, zs), (foot, zs)] + prof
    line = pv.lines_from_points(np.array([[r, 0, z] for r, z in prof]))
    knob = line.extrude_rotate(resolution=90, capping=False).translate([*c, 0])
    out = [(knob, NEW), (cylinder(c, dk, zt, zt + hk), "#6d747e"), (pv.Cylinder(center=(c[0], c[1], zt + hk + 0.02), direction=(0, 0, 1), radius=3.45, height=0.06, resolution=6), "#15181c"),
           (cylinder(c, rw, zb - tw, zb), "#3a3f46"), (pv.Cylinder(center=(c[0], c[1], zb - tw - 3.25), direction=(0, 0, 1), radius=7.5, height=6.5, resolution=6), "#3a3f46")]
    d = D * [1, side]
    n = np.array([-d[1], d[0]])
    th = np.linspace(-0.62 * np.pi, 0.62 * np.pi, 60)
    eye = [np.r_[c + rk * (-np.cos(a) * d + np.sin(a) * n), zg] for a in th]
    throat = np.r_[c + 24.0 * d, zg]
    out.append((pv.Spline(np.array([throat, *eye, throat]), 400).tube(radius=1.25, n_sides=20), "#2b2b2d"))
    out.append((pv.Line(throat, CAM_END * [1, side, 1]).tube(radius=1.4, n_sides=20), "#2b2b2d"))
    return out


def shot(meshes, extra, cam, size, zoom):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
    p.set_background(BG)
    for m, c in meshes + extra:
        m = pv.wrap(m) if not isinstance(m, pv.DataSet) else m
        p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, ambient=0.25, diffuse=0.75, specular=0.15)
        e = m.extract_feature_edges(32, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
        if e.n_points:
            p.add_mesh(e, color="#20252c", line_width=1.6)
    p.camera_position = cam
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    im = p.screenshot(return_img=True)
    p.close()
    return im


def cut(ax, m, color, z=2, lw=1.2):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    s = m.section([1, 0, 0], [X_CUT, 0, 0])
    if s is None:
        return
    polys = [Polygon(np.asarray(q)[:, 1:]).buffer(0) for q in s.discrete if len(q) > 3]
    a = unary_union(polys)
    for i, q in enumerate(polys):                                # holes
        if any(o.contains(q) and o.area > q.area for j, o in enumerate(polys) if j != i) and q.area > 0.5:
            a = a.difference(q)
    for q in getattr(a, "geoms", [a]):
        ax.fill(*q.exterior.xy, color=color, zorder=z, lw=0)
        ax.plot(*q.exterior.xy, color=INK, lw=lw, zorder=z + 0.1)
        for h in q.interiors:
            ax.fill(*h.xy, color=BG, zorder=z)
            ax.plot(*h.xy, color=INK, lw=lw, zorder=z + 0.1)


def main(name):
    M = twin()
    rest = {n: m for n, m in M.items() if not n.startswith(OWN)}
    old, first, slim = M["Tensioner#1"], surface(G.REPO / "docs/dryfire/parts/Tensioner_dp.step"), surface(G.REPO / "docs/dryfire/parts/Tensioner_slim.step")
    sets = [("Today", [(m, "#8d96a1" if n.startswith("Tensioner") else tint(n)) for n, m in M.items() if n.startswith(OWN)], old, "#a3abb5"),
            ("First idea", [(first, NEW)] + [q for s in (1, -1) for q in joint(CASES["s9"], s)], first, NEW),
            ("Slimmer", [(slim, NEW)] + [q for s in (1, -1) for q in joint(CASES[name], s)], slim, NEW)]
    base = [(m, tint(n)) for n, m in rest.items()]
    cam = [(-95.0, 175.0, 260.0), (-196.0, 13.0, 14.0), (0, 0, 1)]
    fig = plt.figure(figsize=(18, 11), facecolor=BG)
    fig.text(0.5, 0.96, "The cable mount that survives a dry fire, made slimmer", ha="center", va="center", fontsize=30, weight="bold", color=INK)
    y = old.bounds[1]
    for i, (title, extra, m, col) in enumerate(sets):
        x0 = 0.01 + i * 0.33
        new = i > 0
        fig.text(x0 + 0.16, 0.9, title, ha="center", va="center", fontsize=27, weight="bold", color=WARM if new else INK)
        ax = fig.add_axes([x0, 0.335, 0.32, 0.535])
        ax.imshow(shot(base, extra, cam, (1150, 1170), 1.75))
        ax.set_axis_off()
        ax = fig.add_axes([x0, 0.02, 0.32, 0.30])
        for n, q in rest.items():
            lo, hi = q.bounds
            if lo[0] < X_CUT < hi[0] and hi[1] > 0 and lo[1] < 50 and hi[2] > -4 and lo[2] < 30:
                cut(ax, q, "#2a2e34" if n.startswith("SafetyBolt") else "#cfd5dd", 1)
        cut(ax, m, col, 3)
        zb = float(m.bounds[0][2])
        ax.plot([2, 2, 57, 57, 2], [23.25 - 15, 23.25, 23.25, 23.25 - 15, 23.25 - 15], ls="--", color="#2563eb", lw=2, zorder=5)
        gap = {0: 3.9, 1: 0.5, 2: None}[i]
        gap = gap if gap is not None else round(zb - 6.5, 1)
        over = 23.0 - zb > 14.5
        ax.text(29.5, 25.3, "15 mm stock", color="#2563eb", fontsize=16, ha="center", va="bottom")
        ax.annotate("", (54.5, 23.0), (54.5, zb), arrowprops=dict(arrowstyle="<->", color=WARM if over else INK, lw=2.2), zorder=6)
        ax.text(53.6, 20.3, f"{23.0 - zb:.1f} mm" + (" : too tall" if over else ""), ha="right", va="center", fontsize=20, weight="bold", color=WARM if over else INK, zorder=6)
        ax.annotate("", (14.6, 6.5 + gap), (14.6, 6.5), arrowprops=dict(arrowstyle="<->" if gap > 1 else "-", color=WARM, lw=2.4, shrinkA=0, shrinkB=0), zorder=7)
        ax.text(19.5, 3.6, f"{gap:.1f} mm above the\nsafety button", fontsize=18, va="top", color=WARM, weight="bold", zorder=7)
        ax.set(xlim=(0, 58), ylim=(-3, 29), aspect="equal")
        ax.set_axis_off()
    out = G.REPO / "docs/cards/DRYFIRE-PARTS-SLIM_look.png"
    fig.savefig(out, dpi=90, facecolor=BG)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
