"""TENS-TOPO: wholeopt.py's result as one closed smooth surface, no stair steps: its outline, top and underside are read between the cells, the room and the given bodies are the exact STEP files. Nothing is drawn or added here.

    python -m docs.tens_topo.whole.skin <name> [<file name>]      -> whole/local/<file name>.stl (frame B, both hands), for smooth.py and the pictures"""
from __future__ import annotations

import sys

import numpy as np
import pyvista as pv
from scipy.ndimage import distance_transform_edt, map_coordinates

from docs.tens_topo import build as B
from docs.tens_topo import check as C
from docs.tens_topo.whole import wholeopt as O

OUT, H = O.HERE / "local", 0.35


def far(name, X, reach=1.5):
    """Signed distance to a body, exact near it, its sign's worth of `reach` elsewhere."""
    old, B.STEP = B.STEP, O.HERE / "step"
    try:
        m = C.surface(name)
    finally:
        B.STEP = old
    d = np.full(len(X), reach)
    k = np.flatnonzero(((X > m.bounds[0] - reach) & (X < m.bounds[1] + reach)).all(1))
    d[k] = np.clip(C.signed(m, X[k]), -reach, reach)
    return d


def field(name):
    from scipy.signal import fftconvolve
    q = np.load(O.OUT / f"{name}.npz")
    hx, hz, N, a = O.axes(int(q["n"]))
    dc = q["dc"]
    keep = O.room(int(q["n"]))[0]
    K = O.cone(float(q["rp"]) if "rp" in q else O.SET["rp"], hx)
    f = fftconvolve(np.where(dc, q["d"][0], keep.sum(2) * hz > 3.0) * 1.0, K, "same") / K.sum()      # metal where over 0.5
    near = lambda v: v[tuple(distance_transform_edt(~dc, return_distances=False, return_indices=True))]  # noqa: E731
    x, y, z = np.arange(O.X0 - 1, O.B.X1 + 1, H), O.Y0 + H * (np.arange(int((O.B.YB + 1 - O.Y0) / H)) + 0.5), np.arange(O.Z0 - 1, O.Z1 + 1, H)
    G = np.stack(np.meshgrid(x, y, indexing="ij"), -1)
    at = np.stack([(G[..., 0] - a[0][0]) / hx, (abs(G[..., 1] - O.Y0) + O.Y0 - a[1][0]) / hx])
    lin = lambda v, k=3: map_coordinates(v, at, order=k, mode="nearest")  # noqa: E731
    p = lin(f) - 0.5
    p /= np.maximum(np.hypot(*np.gradient(p, H)), 0.06)           # about mm to the outline
    T, L = lin(near(q["T"])), lin(near(q["L"]))
    low, top = lin(near(q["low"]), 1), lin(near(q["top"]), 1)
    L, T = np.where(low > O.Z0 + 1, np.maximum(L, low - hz / 2), L), np.where(top < O.Z1 - 1, np.minimum(T, top + hz / 2), T)
    L, T = np.maximum(L, O.Z0), np.minimum(T, O.Z1)
    X = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1).reshape(-1, 3)
    new = np.minimum(np.minimum(p[..., None], T[..., None] - z), z - L[..., None])
    new = np.minimum(new, (x - B.CUT)[:, None, None] + 0.3)
    if "round" in q and q["round"]:
        new = np.minimum(new, O.behind(x[:, None], y[None], float(q["round"]))[:, :, None])
    for b in ("nogo_bow_body", "nogo_cable_left", "nogo_rear_left"):
        new = np.minimum(new, far(b, X).reshape(new.shape))
    v = np.maximum(new, np.maximum(-far("keep_mount", X), -far("keep_sleeve_left", X)).reshape(new.shape))
    for b in ("nogo_plug_left", "nogo_hole_m3_front", "nogo_hole_m3_rear"):
        v = np.minimum(v, far(b, X).reshape(v.shape))
    return np.concatenate([v[:, ::-1], v], 1), (x[0], 2 * O.Y0 - y[-1], z[0])


def main(name, out=None):
    import trimesh
    v, o = field(name)
    g = pv.ImageData(dimensions=v.shape, spacing=(H,) * 3, origin=o)
    g["v"] = v.ravel(order="F")
    m = g.contour([0.0]).triangulate()
    t = trimesh.Trimesh(np.array(m.points), m.regular_faces)
    t.merge_vertices(digits_vertex=5)
    parts = sorted(t.split(only_watertight=False), key=lambda q: -len(q.faces))
    t = parts[0]
    s = pv.wrap(t).smooth_taubin(n_iter=30, pass_band=0.08)
    for n in (60000, 90000, s.n_cells):                            # flat places need few triangles; kept only if still closed
        q = s.decimate(1 - n / s.n_cells) if n < s.n_cells else s
        t = trimesh.Trimesh(np.array(q.points), q.regular_faces)
        if t.is_watertight:
            break
    if t.volume < 0:
        t.invert()
    OUT.mkdir(exist_ok=True)
    f = OUT / f"{out or name}.stl"
    t.export(f)
    print(f.name, "closed", t.is_watertight, "other pieces", [len(q.faces) for q in parts[1:6]], "g", round(t.volume * O.RHO, 1), "optimiser's g", round(float(np.load(O.OUT / f"{name}.npz")["grams"]), 1), "box", t.bounds.round(1).tolist())


if __name__ == "__main__":
    main(*sys.argv[1:])
