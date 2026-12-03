"""AS-SIZE rework: LimbClamp tension-side slot wall, clamped-edge bending stress that converges with the mesh.

Same plate model as hand_checks.plate_fe (17 x 21.6 wall, exit edge x=0 free, end wall x=17 and both side edges
y=0 (boss) / y=21.6 (spacer) fully fixed, 1 N on the inner face over the 1.5 mm exit band). A fully fixed solid edge
is singular at its surface line, so the surface von Mises there grows with refinement (0.60 -> 0.73 -> 0.80 MPa/N
for wall 2.0). The bending moment carried by the edge is not singular: it is taken here from the reaction forces of
the fixed nodes, m = |sum F_inplane (z - t/2)| / b over a window b along the edge, and turned into the plate-theory
clamped-edge stress sigma = 6 m / t^2. Window b = t and t/2 both reported; the larger is used.
Also reported: the largest von Mises 0.5 mm or more inside the free plate (no singularity there).
Graded meshes (h at the held side edges and the loaded band, growing 0.15 per mm to 0.6), three levels.
Output: clamp_plate_fe.json (MPa per N of exit force). Runs in about 10 min.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from shapely.geometry import box  # noqa: E402

from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402

W, L = 21.6, 17.0
E, NU = 68900.0, 0.33  # linear: the result per N does not depend on E (6061 / 7075 same)
MESHES = ((0.4, 4), (0.25, 6), (0.18, 8))  # (h at the edges and the band, layers through the wall)


def edge_moments(X, R, t):
    out = {}
    for b in (t, t / 2):
        res = {}
        for name, msk, comp, coord, span in (("boss edge y=0", X[:, 1] < 1e-6, 1, 0, L),
                                             ("spacer edge y=21.6", X[:, 1] > W - 1e-6, 1, 0, L),
                                             ("end wall x=-3", X[:, 0] > L - 1e-6, 0, 1, W)):
            idx = np.where(msk)[0]
            s, lever = X[idx, coord], X[idx, 2] - t / 2
            best = (0.0, 0.0)
            for c in np.arange(b / 2, span - b / 2 + 1e-9, 0.05):
                k = np.abs(s - c) <= b / 2 + 1e-9
                m = abs(float(np.sum(R[idx[k], comp] * lever[k]))) / b
                if m > best[0]:
                    best = (m, float(c))
            res[name] = dict(sigma_per_N=round(6 * best[0] / t**2, 4), at=round(best[1], 2))
        out[f"window {b:.2f}"] = res
    return out


def run(t, h, nl):
    def size(p):
        d = np.minimum.reduce([p[:, 1], W - p[:, 1], np.maximum(p[:, 0] - 1.5, 0.0)])
        return np.clip(h + 0.15 * d, h, 0.6)

    P2, T2 = fe.mesh2d(box(0, 0, L, W), size)
    mesh = fe.extrude(P2, T2, t, nl)
    X = mesh.nodes
    fixed_n = np.where((X[:, 0] > L - 1e-6) | (X[:, 1] < 1e-6) | (X[:, 1] > W - 1e-6))[0]
    fixed = (3 * fixed_n[:, None] + np.arange(3)).ravel()
    faces = fe.boundary_faces(mesh)
    Xf = X[faces[:, :3]].mean(1)
    sel = faces[(Xf[:, 2] < 1e-6) & (Xf[:, 0] < 1.5)]
    f = fe.face_load(mesh, sel, lambda x: np.ones(len(x)), np.array([0.0, 0.0, 1.0]))
    K = fe.assemble_K(mesh, E, NU)
    u, info, _ = fe.solve_identity(K, f, fixed, X, M="pardiso", direct_max_dofs=0)
    R = (K @ u - f).reshape(-1, 3)
    vm = fe.von_mises(fe.nodal_stress(mesh, u, E, NU)[0])
    corners = ((X[:, 1] < 0.5) | (X[:, 1] > W - 0.5)) & (X[:, 0] > L - 0.5)
    inside = (X[:, 1] > 0.5) & (X[:, 1] < W - 0.5) & (X[:, 0] < L - 0.5)
    return dict(h=h, layers=nl, dofs=int(X.size), surface_peak_vm_singular=round(float(vm[~corners].max()), 4),
                inside_0p5_vm=round(float(vm[inside].max()), 4), edges=edge_moments(X, R, t),
                reaction_z=round(float(R[fixed_n, 2].sum()), 5))


def governing(r):
    return max(e["sigma_per_N"] for w in r["edges"].values() for e in w.values())


def summarise(runs):
    g = [governing(r) for r in runs]
    return dict(runs=runs, edge_sigma_per_N=g, change_last_two=round(abs(g[-1] - g[-2]) / g[-1], 4),
                sigma_per_N=round(max(g[-1], runs[-1]["inside_0p5_vm"]), 4))


def main(walls=("2.0", "3.0", "3.5"), n_mesh=3):
    """python clamp_plate_fe.py [wall ...] [--meshes N]: runs the walls given and merges them into the json.
    Wall 3.5 (a rejected option) was run on the first two meshes only (the finest takes ~9 min per wall)."""
    p = Path(__file__).with_suffix(".json")
    out = json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(
        model=__doc__.strip().splitlines()[0], units="MPa per N of exit force", walls={})
    for w in walls:
        runs = []
        for h, nl in MESHES[:n_mesh]:
            t0 = time.time()
            r = run(float(w), h, nl)
            r["seconds"] = round(time.time() - t0, 1)
            print(w, r, flush=True)
            runs.append(r)
        out["walls"][w] = summarise(runs)
        p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    n = int(a[a.index("--meshes") + 1]) if "--meshes" in a else 3
    ws = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] != "--meshes")]
    main(tuple(ws) or ("2.0", "3.0", "3.5"), n)
