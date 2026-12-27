"""Straight-down view of a part as columns: for every spot of a grid in the side view (x, z) the heights where the solid starts and stops, measured from the inside face outwards (h = |y| - 4.2 for a bone).
The meshes are the CAD's own exports (HANDLE-CAD-PARTS): scratch/cad/. A place with more than one stretch of metal has a face no cutter from above or below reaches."""
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[5]
CAD = ROOT / "scratch/cad"
FILES = {"bone right": "HandleBoneRight.STL", "bone left": "HandleBoneLeft.stl", "wood right": "HandleWoodRight.stl", "wood left": "HandleWoodLeft.stl"}
CAD_MM3 = {"bone right": 35526, "bone left": 28668, "wood right": 10401, "wood left": 9599}      # docs/handoffs/HANDLE-CAD-PARTS.md
BOX = (-66.0, 56.0, -130.0, 20.0)                                   # x0, x1, z0, z1
Y0 = 4.2


def mesh(name):
    if name.startswith("new"):                                      # newshape.py's
        return trimesh.load(ROOT / "scratch/mill_bones_2" / f"{name.split()[-1]}.stl")
    m = trimesh.load(CAD / FILES[name])
    assert m.is_watertight and abs(abs(m.volume) / CAD_MM3[name] - 1) < 0.002, (name, m.volume)
    return m


def grid(step):
    return np.arange(BOX[0] + step / 2, BOX[1], step), np.arange(BOX[2] + step / 2, BOX[3], step)


def crossings(m, step):
    """-> column index, height h, +1 where the metal ends going outwards and -1 where it starts"""
    X, Z = grid(step)
    t = np.stack([m.triangles[:, :, 0], m.triangles[:, :, 2], np.abs(m.triangles[:, :, 1]) - Y0], 2)
    e = 1.234e-5                                                    # keeps grid points off mesh edges
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    i0 = np.ceil((t[:, :, 0].min(1) - X[0] - e) / step).astype(int).clip(0)
    i1 = np.floor((t[:, :, 0].max(1) - X[0] - e) / step).astype(int).clip(None, len(X) - 1)
    j0 = np.ceil((t[:, :, 1].min(1) - Z[0] - 2 * e) / step).astype(int).clip(0)
    j1 = np.floor((t[:, :, 1].max(1) - Z[0] - 2 * e) / step).astype(int).clip(None, len(Z) - 1)
    ok = (i1 >= i0) & (j1 >= j0) & (np.abs(area) > 1e-12)
    ni, nj = (i1 - i0 + 1)[ok], (j1 - j0 + 1)[ok]
    tri, n = np.nonzero(ok)[0], ni * nj
    out = []
    for s in np.array_split(np.arange(len(tri)), max(1, int(n.sum() // 4_000_000))):
        k = np.repeat(s, n[s])
        q = np.arange(len(k)) - np.repeat(np.cumsum(n[s]) - n[s], n[s])
        T, i, j = tri[k], i0[tri[k]] + q % ni[k], j0[tri[k]] + q // ni[k]
        px, pz = X[i] + e, Z[j] + 2 * e
        A = area[T]
        u = ((b[T, 0] - px) * (c[T, 1] - pz) - (b[T, 1] - pz) * (c[T, 0] - px)) / A
        v = ((c[T, 0] - px) * (a[T, 1] - pz) - (c[T, 1] - pz) * (a[T, 0] - px)) / A
        w = 1 - u - v
        g = (u >= 0) & (v >= 0) & (w >= 0)
        out.append((i[g] * len(Z) + j[g], (u * a[T, 2] + v * b[T, 2] + w * c[T, 2])[g], np.sign(A[g])))
    col, h, s = (np.concatenate(x) for x in zip(*out))
    o = np.lexsort((h, col))
    return col[o], h[o], s[o]


def columns(name, step=0.2, tiny=0.02):
    """-> dict: low, high (first start and last end of metal, nan where none), n (stretches), gaps list (col, from, to), shape"""
    X, Z = grid(step)
    col, h, s = crossings(mesh(name), step)
    N = len(X) * len(Z)
    cnt = np.bincount(col, minlength=N)
    first = np.r_[0, np.cumsum(cnt)[:-1]]
    low, high, n = np.full(N, np.nan), np.full(N, np.nan), np.zeros(N, int)
    has = cnt > 0
    low[has], high[has] = h[first[has]], h[first[has] + cnt[has] - 1]
    bad = int((cnt % 2 != 0).sum())
    good = (cnt >= 2) & (cnt % 2 == 0)
    n[good] = 1
    gaps, vol = [], np.zeros(N)
    for c in range(2, cnt.max() + 1, 2):
        r = np.nonzero(cnt == c)[0]
        H = h[first[r][:, None] + np.arange(c)]
        vol[r] = (H[:, 1::2] - H[:, ::2]).sum(1)
        for k in range(1, c - 1, 2):
            g = H[:, k + 1] - H[:, k] > tiny
            n[r[g]] += 1
            gaps.append(np.c_[r[g], H[g, k], H[g, k + 1]])
    sh = (len(X), len(Z))
    return {"X": X, "Z": Z, "low": low.reshape(sh), "high": high.reshape(sh), "n": n.reshape(sh), "gaps": np.concatenate(gaps) if gaps else np.zeros((0, 3)), "odd_columns": bad, "volume": float(vol.sum() * step * step)}


if __name__ == "__main__":
    for f in (*FILES, "new bone right", "new bone left"):
        c = columns(f)
        d = 0.04
        print(f, "volume %.0f" % c["volume"], "odd", c["odd_columns"], "side view mm2 %.0f" % (np.isfinite(c["high"]).sum() * d), "columns with a covered gap mm2 %.1f" % ((c["n"] > 1).sum() * d), "h max %.2f" % np.nanmax(c["high"]))
        g = c["gaps"]
        if len(g):
            i, j = np.divmod(g[:, 0].astype(int), len(c["Z"]))
            print("   gaps x %.1f..%.1f z %.1f..%.1f from h %.2f..%.2f to %.2f..%.2f" % (c["X"][i].min(), c["X"][i].max(), c["Z"][j].min(), c["Z"][j].max(), g[:, 1].min(), g[:, 1].max(), g[:, 2].min(), g[:, 2].max()))
        lo = c["low"]
        base = 0 if "bone" in f else 2.0
        up = (lo > base + .03)
        print("   underside above the inside face: %.0f mm2, volume %.0f" % (up.sum() * d, (lo - base)[up].sum() * d))
        np.savez_compressed(ROOT / "scratch" / ("dex_" + f.replace(" ", "_") + ".npz"), **c)
