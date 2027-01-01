"""HANDLE-REAR-LOOK: what of the bow piece a 3-axis mill leaves standing, in its three set-ups (rear, +y side, -y side) -> reach_<name>.json. simulated, geometry.
Voxels of 0.2 mm in the part's own axes. In each set-up a flat cutter of radius r goes straight down; at every depth it covers the open area it fits in (opening by a disc), where "open" means nothing of the part above. Left over = air no set-up reaches.
The bow face (x 0) is the stock's own squared face. Left-over thinner than a voxel does not show; slopes and bevels are counted as steps, so a skin of one voxel is ignored.
Run: python docs/handles/rear/reach.py now|flow|wedge|slim [radius ...]"""
import json
import sys
from pathlib import Path
sys.path.insert(0, "docs/handles/rear")
import numpy as np
from scipy import ndimage as nd
from solid_mesh import mesh

name, R, H = sys.argv[1], [float(r) for r in sys.argv[2:]] or [1.0, 2.0], 0.2
import os
PART = os.environ.get("PART", "HandleBowPiece")                      # another part: in frame B, two set-ups (+y, -y), behind x -284 only
BOW = PART == "HandleBowPiece"
PL = json.load(open("data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json", encoding="utf-8"))["load_B"]["places"][PART + "-1"]
f = Path(f"scratch/rear/step/{PART}.step") if name == "now" else Path(f"scratch/rear/{name}/{PART}.step")
m = mesh(f, 2.0, 24)
M, o = np.array(PL[:9]).reshape(3, 3).T, np.array(PL[9:12]) * 1e3
if name != "now" and BOW:                                            # frame B -> the part's own axes
    m.vertices = (m.vertices - o) @ M
if name == "now" and not BOW:
    m.vertices = m.vertices @ M.T + o
lo, hi = m.bounds
if not BOW:                                                          # the region that changes; the rest of the part stays as it is
    lo, hi = np.array([-322.0, lo[1], -30.0]), np.array([-250.0, hi[1], 24.0])
lo, n = lo - 2 * H, np.ceil((hi - lo + 4 * H) / H).astype(int)
import manifold3d as mf  # noqa: E402
q = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
from matplotlib.path import Path as MP  # noqa: E402
X, Y = np.meshgrid(lo[0] + (np.arange(n[0]) + .5) * H, lo[1] + (np.arange(n[1]) + .5) * H, indexing="ij")
P = np.c_[X.ravel(), Y.ravel()]
S = np.zeros(n, bool)
for k in range(n[2]):
    for c in q.slice(float(lo[2] + (k + .5) * H)).to_polygons():
        S[:, :, k] ^= MP(np.asarray(c)).contains_points(P).reshape(n[0], n[1])
out = {"label": "simulated, geometry, 0.2 mm voxels", "part mm3": round(float(S.sum() * H ** 3), 1)}
for r in R:
    left = ~S
    for ax, sg in ((0, 1), (1, 1), (1, -1))[0 if BOW else 1:]:
        A = np.moveaxis(S, ax, 0)
        A = A[::-1] if sg > 0 else A                                 # first layer = nearest the spindle
        shade = np.logical_or.accumulate(A, axis=0)
        reach = np.zeros_like(A)
        for i in range(A.shape[0]):
            free = np.pad(~shade[i], int(r / H) + 3, constant_values=True)
            d = nd.distance_transform_edt(free) * H
            core = d >= r
            reach[i] = (nd.distance_transform_edt(~core) * H <= r)[tuple(slice(int(r / H) + 3, -int(r / H) - 3) for _ in range(2))]
        reach = reach[::-1] if sg > 0 else reach
        left &= ~np.moveaxis(reach, 0, ax)
    left = nd.binary_opening(left, np.ones((2, 2, 2)))               # the voxel skin
    L, c = nd.label(left, np.ones((3, 3, 3)))
    w = nd.find_objects(L)
    s = sorted(((round(float((L[b] == i + 1).sum() * H ** 3), 2), [[round(float(lo[a] + b[a].start * H), 1), round(float(lo[a] + b[a].stop * H), 1)] for a in range(3)]) for i, b in enumerate(w)), key=lambda t: -t[0])
    out[f"cutter radius {r}: left standing mm3"] = round(sum(t[0] for t in s), 2)
    out[f"cutter radius {r}: where (mm3, x y z ranges, part axes)"] = [t for t in s if t[0] > 0.05][:12]
json.dump(out, open(f"docs/handles/rear/reach_{name}{"" if BOW else "_" + PART}.json", "w", encoding="utf-8", newline="\n"), indent=1)
print(name, PART, json.dumps(out, indent=0))
