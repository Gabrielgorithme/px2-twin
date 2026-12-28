"""HANDLE-MILL-PLAN: one picture per part, today against final, changed surfaces in orange -> pic_<part>.png. Run: python picture.py [--again] [part ...]
Same solids as the checks (halves.py, fold.py). links: outlines with the set-screw holes as if one could see through (places from rest/cross.py). A surface counts as changed where it moved more than 0.1 mm as seen."""
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
CACHE = HERE.parents[4] / "scratch/mill_plan/pic.pkl"
U3 = lambda a: np.asarray(a, float) / np.linalg.norm(a)


def meshes():
    if CACHE.exists() and "--again" not in sys.argv:
        return pickle.loads(CACHE.read_bytes())
    import fold as F
    Q = F.Q
    old = F.C.parts(False)
    new = F.parts()[0]
    g = lambda m: (lambda q: (np.asarray(q.vert_properties[:, :3], float), np.asarray(q.tri_verts)))(m.to_mesh())
    o = {}
    for s in ("left", "right"):
        n = "HandleBone" + s.capitalize()
        o["half " + s] = g(Q.solid(n)), g(Q.bone(s))
    for n in ("key", "bow piece", "body middle", "lever"):
        o[n] = g(old[n]), g(new[n])
    CACHE.write_bytes(pickle.dumps(o))
    return o


def depth(m, r, u, d, box, n):
    """height towards the eye and normal, seen along -d"""
    v, f = m
    a, b, z = (v @ r - box[0]) * n, (v @ u - box[1]) * n, v @ d
    w, h = int((box[2] - box[0]) * n) + 1, int((box[3] - box[1]) * n) + 1
    Z, N = np.full((h, w), -1e9), np.zeros((h, w, 3))
    t = v[f]
    nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(nn, axis=1)
    nn /= ln[:, None] + 1e-15
    for k in np.nonzero((nn @ d > 1e-6) & (ln > 1e-9))[0]:
        i = f[k]
        x, y, q = a[i], b[i], z[i]
        x0, x1, y0, y1 = max(int(np.ceil(x.min())), 0), min(int(x.max()), w - 1), max(int(np.ceil(y.min())), 0), min(int(y.max()), h - 1)
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-9:
            continue
        l0 = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / den
        l1 = ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / den
        l2 = 1 - l0 - l1
        s = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        h_ = l0 * q[0] + l1 * q[1] + l2 * q[2]
        W = Z[y0:y1 + 1, x0:x1 + 1]
        s &= h_ > W
        W[s] = h_[s]
        N[y0:y1 + 1, x0:x1 + 1][s] = nn[k]
    return Z, N


def shot(old, new, look, up, n, tol=0.1):
    d = U3(look)
    r = U3(np.cross(up, d))
    u = np.cross(d, r)
    q = np.r_[old[0], new[0]]
    box = (q @ r).min() - 1.5, (q @ u).min() - 1.5, (q @ r).max() + 1.5, (q @ u).max() + 1.5
    a, b = depth(old, r, u, d, box, n), depth(new, r, u, d, box, n)
    from scipy import ndimage
    li, out = U3(d + 0.55 * u - 0.6 * r), []
    for (Z, N), (Zo, _) in ((a, b), (b, a)):
        on = Z > -1e8
        g = 0.38 + 0.62 * np.clip(N @ li, 0, 1)
        e = np.zeros_like(on)
        for s in ((1, 0), (0, 1)):
            e |= np.abs(Z - np.roll(Z, s, (0, 1))) > 0.6
        near = np.minimum(np.abs(Z - ndimage.maximum_filter(Zo, 5)), np.abs(Z - ndimage.minimum_filter(Zo, 5)))
        ch = on & (np.abs(Z - Zo) > tol) & (near > tol)
        ch = ndimage.binary_opening(ch, np.ones((3, 3)))
        c = np.where(ch[..., None], [0.98, 0.62, 0.22], [0.80, 0.85, 0.91]) * g[..., None] * 1.08
        c[e & on] *= 0.45
        c[~on] = 1.0
        out.append(np.clip(c, 0, 1)[::-1])
    return out


LONG = "seen from "
SHOTS = {  # part: title, [(mesh, look, up, under the row)], pixels per mm
    "half_right": ("Right grip half", [("half right", (0, 0, -1), (0, 1, 0), "inner face"), ("half right", (0, 0, 1), (0, 1, 0), "outside, under the walnut")], 9),
    "half_left": ("Left grip half", [("half left", (0, 0, -1), (0, 1, 0), "inner face"), ("half left", (0, 0, 1), (0, 1, 0), "outside, under the walnut")], 9),
    "key": ("Key", [("key", (-0.45, -0.8, 0.55), (0, 0, 1), "from behind and above"), ("key", (0.5, -0.8, -0.45), (0, 0, 1), "from in front and below")], 14),
    "bow_piece": ("Piece behind the bow", [("bow piece", (-0.75, -0.6, 0.35), (0, 0, 1), "from behind"), ("bow piece", (0.75, -0.6, -0.35), (0, 0, 1), "from the front and below")], 12),
    "body": ("Bow body, middle part", [("body middle", (0, -1, 0), (0, 0, 1), "from the side")], 10),
}


def links(plt):
    sys.path.insert(0, str(HERE.parent / "rest"))
    import cross as X
    from shapely.geometry import LineString, Point
    L = X.S.G.L if hasattr(X.S, "G") else __import__("fold").L
    fig, ax = plt.subplots(2, 2, figsize=(12, 9.5), facecolor="white")
    for i, (k, g, title) in enumerate((("long", L.long_link(), "long link"), ("short", L.short_link(), "short link"))):
        for j, how in enumerate(("drawn", "side30")):
            x = ax[i, j]
            hs = X.holes(k, how)
            for r in (g.exterior, *g.interiors):
                x.fill(*np.array(r.coords).T, color="#c9d4e0" if r is g.exterior else "white", ec="#444", lw=1)
            for p, a in hs:
                b = Point(p).buffer(4.0, 64)
                x.fill(*np.array(b.exterior.coords).T, color="white", ec="#444", lw=1)
            for p, a in hs:
                t = X.d2(a)
                c = LineString([p, np.asarray(p) + 25 * t]).buffer(1.5, cap_style=2).intersection(g).difference(Point(p).buffer(4.0, 64))
                c = min(getattr(c, "geoms", [c]), key=lambda q: q.distance(Point(p)))
                x.fill(*np.array(c.exterior.coords).T, color="#f09a35")
            x.set_aspect("equal")
            x.axis("off")
            x.set_title(("today", "new")[j] + ", " + title, fontsize=14, color=("#8a3b2a", "#1f6b3a")[j])
    fig.suptitle("The links, seen through  (orange: screw holes that hold the pins)", fontsize=18)
    fig.tight_layout()
    fig.savefig(HERE / "pic_links.png", dpi=100)
    print("links ok", flush=True)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or [*SHOTS, "links"]
    if "links" in names:
        links(plt)
        names.remove("links")
    M = meshes() if names else {}
    for k in names:
        title, rows, n = SHOTS[k]
        pics = [shot(*M[m], look, up, n) for m, look, up, _ in rows]
        turn = [p[0].shape[0] > 1.25 * p[0].shape[1] for p in pics]
        pics = [[np.rot90(q) if t and k.startswith("links") else q for q in p] for p, t in zip(pics, turn)]
        side = all(p[0].shape[0] > p[0].shape[1] for p in pics)       # tall ones: all in one row
        r, c = (1, 2 * len(rows)) if side else (len(rows), 2)
        fig, ax = plt.subplots(r, c, figsize=(12, 12 * sum(p[0].shape[0] / p[0].shape[1] for p in pics) / (2 if not side else 2 * len(rows) ** 2) + 1.2 + 0.35 * r), facecolor="white", squeeze=False)
        for i, (p, row) in enumerate(zip(pics, rows)):
            for j in (0, 1):
                x = ax[0, 2 * i + j] if side else ax[i, j]
                x.imshow(p[j], interpolation="antialiased")
                x.axis("off")
                x.set_title(("today", "new")[j] + ", " + row[3], fontsize=13, color=("#8a3b2a", "#1f6b3a")[j])
        fig.suptitle(title + "  (orange: changed)", fontsize=19)
        fig.tight_layout()
        fig.savefig(HERE / f"pic_{k}.png", dpi=100)
        plt.close(fig)
        print(k, "ok", flush=True)


if __name__ == "__main__":
    main()
