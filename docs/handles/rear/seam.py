"""The whole seam between the lower handle (grip) and the upper one, handle down: height of what stands above and below on a 0.25 grid in x and y -> scratch/rear/seam.npz and seam.png. Simulated geometry."""
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
import trimesh
from kin import kind
from sheet import scene_of
n = sys.argv[1] if len(sys.argv) > 1 else "keep_soft"
o = scene_of(n)
H = .25
X, Y = np.arange(-322, -222, H), np.arange(-26, 26.01, H)
up, lo = np.full((len(X), len(Y)), np.inf), np.full((len(X), len(Y)), -np.inf)
wu, wl = np.full(up.shape, -1), np.full(up.shape, -1)
names = list(o)
def heights(m):
    """all crossings of upright lines: rasterised triangles"""
    f = m.triangulate().faces.reshape(-1, 4)[:, 1:]
    T = np.asarray(m.points)[f]
    T = T[(T[:, :, 2].max(1) > -25) & (T[:, :, 2].min(1) < 25)]
    for t in T:
        a, b = np.searchsorted(X, t[:, 0].min()), np.searchsorted(X, t[:, 0].max(), "right")
        c, d = np.searchsorted(Y, t[:, 1].min()), np.searchsorted(Y, t[:, 1].max(), "right")
        if a >= b or c >= d:
            continue
        D = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(D) < 1e-9:
            continue
        gx, gy = np.meshgrid(X[a:b], Y[c:d], indexing="ij")
        u = ((gx - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (gy - t[0, 1])) / D
        v = ((t[1, 0] - t[0, 0]) * (gy - t[0, 1]) - (gx - t[0, 0]) * (t[1, 1] - t[0, 1])) / D
        i, j = np.nonzero((u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9))
        yield i + a, j + c, t[0, 2] + u[i, j] * (t[1, 2] - t[0, 2]) + v[i, j] * (t[2, 2] - t[0, 2])
LOW = ("HandleBone", "HandleWoodLeft", "HandleWoodRight", "HandleWoodMiddle")
UPP = ("HandleLeft", "HandleRight", "HandleCheek", "HandleMiddle", "SliderBody_MidPlate", "HandleBowPiece")
for k, nm in enumerate(names):
    if nm.startswith(LOW):
        for i, j, z in heights(o[nm]):
            g = z > lo[i, j]; g &= z < 6; i, j, z = i[g], j[g], z[g]; lo[i, j] = z; wl[i, j] = k
for k, nm in enumerate(names):
    if nm.startswith(UPP):
        for i, j, z in heights(o[nm]):
            g = (z < up[i, j]) & (z > -8); i, j, z = i[g], j[g], z[g]; up[i, j] = z; wu[i, j] = k
print("kinds", {q: kind(q) for q in names if q.startswith(LOW + UPP)})
np.savez("scratch/rear/seam.npz", X=X, Y=Y, up=up, lo=lo, wu=wu, wl=wl, names=names)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(5, 1, figsize=(15, 34))
E = [X[0], X[-1], Y[0], Y[-1]]
g = np.where(np.isfinite(up) & np.isfinite(lo), up - lo, np.nan)
for a, q, t, k in ((ax[0], np.where(np.isfinite(lo), lo, np.nan), "lower handle, top height", dict(vmin=-12, vmax=5)), (ax[1], np.where(np.isfinite(up), up, np.nan), "upper, underside height", dict(vmin=-6, vmax=10)), (ax[2], g, "gap", dict(vmin=-.5, vmax=4, cmap="turbo"))):
    plt.colorbar(a.imshow(q.T, origin="lower", extent=E, **k), ax=a); a.set_title(t); a.grid(alpha=.3)
for a, w in ((ax[3], wl), (ax[4], wu)):
    u = np.unique(w[w >= 0]); q = np.full(w.shape, np.nan)
    for m, v in enumerate(u):
        q[w == v] = m
    c = plt.colorbar(a.imshow(q.T, origin="lower", extent=E, cmap="tab10", vmin=-.5, vmax=9.5), ax=a, ticks=range(len(u))); c.ax.set_yticklabels([names[v] for v in u]); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig("scratch/rear/seam.png", dpi=62)
