"""HANDLE-MILL-REST: which surface of each part a real cutter reaches, set-up by set-up -> reach.json.
Input: triangles of the CAD parts as exported on 12-27 (scratch/mill, volumes checked against the CAD snapshots; EXPECT below).
Method: height map of the part seen along the cutter (0.08 mm grid); lowest place the cutter's tip can go everywhere (cutter shape included: flat, ball); what it leaves standing.
A spot counts as reached when metal thinner than 0.15 mm stays on it. Depth = how far the tip goes below the top of the raw plate, so the holder is never below it.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/reach.py [part ...]"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[4] / "scratch/mill"
PX, LEFT = 0.08, 0.15                                            # drills are run 0.3 under their size: a drill as wide as its hole never fits a grid
Y, Z = (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
REAR = (-math.sin(math.radians(66.776)), 0, math.cos(math.radians(66.776)))      # out of the rear face the bow piece sits on
EXPECT = {"HandleLeft": 15521.1, "HandleRight": 14623.5, "HandleMiddle": 18234.0, "HandleLinkLong_Left": 3373, "HandleLinkLong_Right": 3373, "HandleLinkShort": 2483, "HandleLever": 919,
          "HandleWoodMiddle": 32468, "HandleCheekLeft": 1809, "HandleCheekRight": 1839, "HandleSpacer": 481}
# part: [(set-up, direction the cutter comes from, top of the raw plate above the part, cutters (shape, diameter))]
F4, F3, F2, B4, B2 = ("flat", 4), ("flat", 3), ("flat", 2), ("ball", 4), ("ball", 2)
PLAN = {
    "HandleLeft": [("metal plate, first side", neg(Y), 0.5, [F4, B4]), ("metal plate, turned over", Y, 2.5, [F4, F3, B4]), ("three together, top up", Z, 0.2, [("flat", 3.0)]), ("drill guide", REAR, 0, [("flat", 4.8)])],
    "HandleRight": [("metal plate, first side", Y, 0.5, [F4, B4]), ("metal plate, turned over", neg(Y), 2.5, [F4, F3, F2, B4]), ("three together, top up", Z, 0.2, [("flat", 3.0)]), ("drill guide", REAR, 0, [("flat", 4.8)])],
    "HandleMiddle": [("metal plate, first side", neg(Y), 0.5, [F4, F2]), ("metal plate, turned over", Y, 0.6, [F4, F2]), ("three together, top up", Z, 0.2, [("flat", 3.0), B4]), ("drill guide", REAR, 0, [("flat", 4.8)])],
    "HandleLinkLong_Left": [("metal plate, first side", neg(Y), 0.5, [F3, B4]), ("metal plate, turned over", Y, 10.5, [F3, B4]), ("pins on the vice", (-math.sqrt(.5), 0, math.sqrt(.5)), 0, [("flat", 2.2)]), ("pins on the vice, turned", (math.sqrt(.5), 0, math.sqrt(.5)), 0, [("flat", 2.2)])],
    "HandleLinkLong_Right": [("metal plate, first side", neg(Y), 0.5, [F3, B4]), ("metal plate, turned over", Y, 10.5, [F3, B4]), ("pins on the vice", (-math.sqrt(.5), 0, math.sqrt(.5)), 0, [("flat", 2.2)]), ("pins on the vice, turned", (math.sqrt(.5), 0, math.sqrt(.5)), 0, [("flat", 2.2)])],
    "HandleLinkShort": [("metal plate, first side", neg(Y), 0.5, [F3, B4]), ("metal plate, turned over", Y, 7.5, [F3, B4]), ("pins on the vice", (-1, 0, 0), 0, [("flat", 2.2)]), ("pins on the vice, turned", (1, 0, 0), 0, [("flat", 2.2)])],
    "HandleLever": [("metal plate, first side", neg(Y), 0.5, [F3]), ("metal plate, turned over", Y, 9.7, [F3, B4, B2])],
    "HandleSpacer": [("metal plate, first side", neg(Y), 0.5, [F3]), ("metal plate, turned over", Y, 7.1, [F3])],
    "HandleWoodMiddle": [("the board's planed underside", neg(Y), 0, [F4]), ("walnut board", Y, 1.7, [F4, F2])],
    "HandleCheekLeft": [("walnut board", neg(Y), 0.2, [F4, F2]), ("metal plate, turned over", Y, 0.5, [B4])],
    "HandleCheekRight": [("walnut board", Y, 0.2, [F4, F2]), ("metal plate, turned over", neg(Y), 0.5, [B4])],
}


def raster(T, nx, ny):
    """highest z over every grid place; T: triangles in grid units (x, y), z in mm"""
    H = np.full(nx * ny, -1e9)
    d = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    T, d = T[np.abs(d) > 1e-9], d[np.abs(d) > 1e-9]
    lo, hi = np.maximum(np.ceil(T[:, :, :2].min(1)), 0).astype(int), np.floor(T[:, :, :2].max(1)).astype(int)
    w = np.maximum(hi - lo + 1, 0)
    n = w[:, 0] * w[:, 1]
    k0 = np.flatnonzero(n > 0)
    for part in np.array_split(k0, max(1, int(n.sum() // 4_000_000) + 1)):
        k = np.repeat(part, n[part])
        r = np.arange(len(k)) - np.repeat(np.cumsum(n[part]) - n[part], n[part])
        i, j = lo[k, 0] + r // w[k, 1], lo[k, 1] + r % w[k, 1]
        a, b, c, e = T[k, 0], T[k, 1], T[k, 2], d[k]
        u = ((i - a[:, 0]) * (c[:, 1] - a[:, 1]) - (j - a[:, 1]) * (c[:, 0] - a[:, 0])) / e
        v = ((b[:, 0] - a[:, 0]) * (j - a[:, 1]) - (b[:, 1] - a[:, 1]) * (i - a[:, 0])) / e
        g = (u > -1e-9) & (v > -1e-9) & (u + v < 1 + 1e-9) & (i < nx) & (j < ny)
        np.maximum.at(H, i[g] * ny + j[g], (a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[g])
    return H.reshape(nx, ny)


def closing(H, di, dj, f):
    """lowest place of the cutter's tip at every spot (T), then what stays standing: the lowest any place of the cutter passes over a spot"""
    def sweep(A, sign, best):
        n = int(max(np.abs(di).max(), np.abs(dj).max()))
        B = np.pad(A, n, constant_values=-1e9)
        out = np.full(A.shape, -1e9 if best is np.maximum else 1e9)
        for p, q, z in zip(di, dj, f):
            best(out, B[n + p:n + p + A.shape[0], n + q:n + q + A.shape[1]] + sign * z, out=out)
        return out
    return sweep(sweep(H, -1, np.maximum), 1, np.minimum)


def cutter(shape, d):
    r = d / 2
    n = int(r / PX)
    i, j = np.mgrid[-n:n + 1, -n:n + 1]
    q = np.hypot(i, j) * PX
    k = q <= r - 0.3 * PX
    return i[k], j[k], (r - np.sqrt(np.maximum(r * r - q[k] ** 2, 0)) if shape == "ball" else np.zeros(k.sum()))


def frame(d):
    d = np.asarray(d, float) / np.linalg.norm(d)
    u = np.cross((0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0), d)
    u /= np.linalg.norm(u)
    return np.stack([u, np.cross(d, u), d])


def load(n):
    f = next(p for p in SRC.iterdir() if p.name.lower() == f"{n.lower()}.stl")
    m = trimesh.load(f)
    m.merge_vertices()
    assert abs(m.volume / EXPECT[n] - 1) < 0.002, (n, m.volume)
    return m


def samples(m, n=60000):
    P, k = trimesh.sample.sample_surface(m, n, seed=1)
    return np.asarray(P), m.face_normals[k]


def run(n, plan=None):
    m = load(n)
    P, N = samples(m)
    done, rows = np.zeros(len(P), bool), []
    share = m.area / len(P)
    for name, d, over, cutters in plan or PLAN[n]:
        R = frame(d)
        V = m.vertices @ R.T
        lo = V[:, :2].min(0) - 3
        nx, ny = (np.ceil((V[:, :2].max(0) + 3 - lo) / PX)).astype(int)
        G = V.copy()
        G[:, :2] = (V[:, :2] - lo) / PX
        H = raster(G[m.faces], nx, ny)
        top = V[:, 2].max()
        pr, nr = P @ R.T, N @ R.T
        for c in cutters:
            C = closing(H, *cutter(*c))
            hit = np.zeros(len(P), bool)
            for e in (0.06, 0.1, LEFT):
                q = pr + e * nr
                i, j = (np.rint((q[:, :2] - lo) / PX)).astype(int).T
                hit |= (nr[:, 2] > -0.02) & (C[np.clip(i, 0, nx - 1), np.clip(j, 0, ny - 1)] <= q[:, 2] + 0.02)
            new = hit & ~done
            rows.append(dict(setup=name, cutter=f"{c[1]} mm {c[0]}", reaches_mm2=round(hit.sum() * share), new_mm2=round(new.sum() * share), deepest_new_below_raw_top_mm=round(float(top - pr[new, 2].min() + over), 1) if new.any() else None))
            done |= hit
    left = P[~done]
    o = dict(area_mm2=round(m.area), setups=rows, not_reached_mm2=round((~done).sum() * share, 1))
    if len(left):
        import scipy.cluster.hierarchy as h
        s = left[:: max(1, len(left) // 3000)]
        g = h.fcluster(h.linkage(s), 1.5, "distance")
        o["where"] = sorted(([round(float((g == k).sum() * share * len(left) / len(s)), 1), s[g == k].min(0).round(1).tolist(), s[g == k].max(0).round(1).tolist()] for k in set(g)), key=lambda t: -t[0])[:12]
    return o


if __name__ == "__main__":
    f = HERE / "reach.json"
    out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for n in sys.argv[1:] or PLAN:
        out[n] = run(n)
        print(n, json.dumps(out[n]).replace('{"setup"', '\n   {"setup"').replace('"not_', '\n   "not_'), flush=True)
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
