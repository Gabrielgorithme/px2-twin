"""BAR-NECK: the new neck beside the approved bar, read on the two STEP files -> check.json. Computed, mm, frame B. About a minute.

    python docs/cad/BAR-NECK/check.py
cuts     lengthwise every 1.5 mm and across every 1 mm through the neck: the underside's largest change of direction between two points 0.1 mm apart along the cut, in degrees; a ledge shows as a jump
moved    farthest point of each bar from the other: mount, neck, everything ahead
volume   of the closed meshes"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO)]
OLD, NEW = "flare_frame_B.step", "neck_frame_B.step"
NECK = (-224.5, -212.5)


def mesh(n):
    from docs.tens_topo.flarecheck import volume
    from tools.seam_check import triangles
    X, T, _ = triangles(REPO / "docs/tens_topo/result" / n)
    return X, T, volume(X, T)


def under(X, T, axis, at, a, b):
    """The underside along one cut: 0.1 mm apart from a to b; holes and window left open."""
    from tools.seam_check import cuts
    x, lo = np.arange(a, b, 0.1), np.full(int(np.ceil((b - a) / 0.1 - 1e-9)), np.inf)
    lo = np.full(len(x), np.inf)
    for P in cuts(X, T, axis, at):
        P = np.vstack([P, P[:1]])
        for p, q in zip(P[:-1], P[1:]):
            i = np.flatnonzero((x - p[0]) * (x - q[0]) <= 0)
            if len(i) and abs(q[0] - p[0]) > 1e-9:
                lo[i] = np.minimum(lo[i], p[1] + (x[i] - p[0]) * (q[1] - p[1]) / (q[0] - p[0]))
    return x, lo


def turn(x, z):
    t = np.degrees(np.arctan(np.diff(z) / 0.1))
    d = abs(np.diff(t))
    d = np.where(np.isfinite(d), d, 0)
    i = int(d.argmax())
    return round(float(d[i]), 1), round(float(x[i + 1]), 2)


if __name__ == "__main__":
    import pyvista as pv
    with Pool(2) as p:
        (A, ta, va), (B, tb, vb) = p.map(mesh, [OLD, NEW])
    poly = lambda X, T: pv.PolyData(X, np.c_[np.full(len(T), 3), T].ravel())  # noqa: E731
    o = {"_label": "computed from the STEP files, mm, degrees, frame B", "old": OLD, "new": NEW, "volume": {"old": va, "new": vb}, "moved": {}}
    for what, X, to in (("new to old", B, poly(A, ta)), ("old to new", A, poly(B, tb))):
        d = abs(np.array(pv.PolyData(X).compute_implicit_distance(to)["implicit_distance"]))
        for r, k in (("mount", X[:, 0] < NECK[0] - 0.01), ("neck", (X[:, 0] > NECK[0]) & (X[:, 0] < NECK[1])), ("ahead of it", X[:, 0] > NECK[1])):
            o["moved"][f"{what}, {r}"] = {"most": round(float(d[k].max()), 3), "at": X[k][d[k].argmax()].round(1).tolist()}
    o["cuts"] = {}
    for name, axis, where, a, b in (("lengthwise, y", 1, [-8.05, -6.55, -5.05, -3.55, 3.45, 4.95, 6.45, 7.95], -230.0, -211.0), ("across, x", 0, np.arange(-224.2, -212, 1.0).round(2).tolist(), -8.6, 8.5)):
        for v in where:
            r = {}
            for n, X, T in (("old", A, ta), ("new", B, tb)):
                x, z = under(X, T, axis, v + 1e-4, a, b)
                z[(z > 22) | ~np.isfinite(z)] = np.nan
                z[np.r_[False, abs(np.diff(z)) > 1.5] | np.r_[abs(np.diff(z)) > 1.5, False]] = np.nan      # a hole's wall
                r[n] = dict(zip(("turns at most, deg per 0.1 mm", "at"), turn(x, z)))
            o["cuts"][f"{name} {v}"] = r
    (HERE / "check.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in o.items() if k != "cuts"}, indent=0))
    for k, v in o["cuts"].items():
        print(k, {n: tuple(q.values()) for n, q in v.items()})
