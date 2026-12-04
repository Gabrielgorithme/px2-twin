"""AS-SIZE-FE: shared helpers for the 3D FE checks (TENS-ROOT's method: gmsh -> the repo's TET10 solver, pyamg CG).

Units mm, N, MPa. Labels: FE results `simulated`; models, supports and material data `assumed`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
for p in (ROOT, ROOT / "docs" / "as_size", ROOT / "docs" / "tens_root"):
    sys.path.insert(0, str(p))

from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402
import fe3d  # noqa: E402  (docs/as_size)
from root_fe import make_solver, peak_gb, top_peaks  # noqa: E402,F401  (docs/tens_root)

E40 = 40.0 / 35.0
SY = {"6061-T6": 276.0, "7075-T6": 503.0}
E_MOD = {"6061-T6": 68900.0, "7075-T6": 71700.0}
NU = 0.33


def face_normals(mesh, faces):
    P = mesh.nodes[faces[:, :3]]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    return n / np.linalg.norm(n, axis=1)[:, None]


def penalty_K(mesh, faces, dirs, alpha):
    """Distributed springs alpha (N/mm3) on the 6-node faces, acting along the unit direction(s) given per face:
    dirs (F,3) one direction per face (normal-only support) or None for all three directions. Consistent:
    alpha * integral N^T N dA (x) d d^T."""
    ndof = 3 * len(mesh.nodes)
    X = mesh.nodes[faces]
    area2 = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1)
    Me = np.zeros((len(faces), 6, 6))
    for w, (xi, eta) in zip(fe._TQ_W, fe._TQ_P):
        N = fe._N6(xi, eta)
        Me += (w * 0.5 * area2)[:, None, None] * np.outer(N, N)[None]
    if dirs is None:
        D = np.broadcast_to(np.eye(3), (len(faces), 3, 3))
    else:
        D = np.einsum("fi,fj->fij", dirs, dirs)
    Ke = alpha * np.einsum("fab,fij->faibj", Me, D).reshape(len(faces), 18, 18)
    dofs = (3 * faces[:, :, None] + np.arange(3)[None, None, :]).reshape(len(faces), 18)
    return sp.coo_matrix((Ke.ravel(), (np.repeat(dofs, 18, axis=1).ravel(), np.tile(dofs, (1, 18)).ravel())),
                         shape=(ndof, ndof)).tocsr()


def spring_traction(mesh, faces, dirs, alpha, u):
    """Spring traction (N/mm2) along dirs at each face centroid (mean of the corner displacements)."""
    U = u.reshape(-1, 3)[faces[:, :3]].mean(1)
    if dirs is None:
        return -alpha * U
    return -alpha * np.einsum("fi,fi->f", U, dirs)


def peaks(X, vm, mask, n=4, sep=1.0):
    return [dict(vm=round(float(vm[j]), 2), at=[round(float(v), 3) for v in X[j]]) for j in top_peaks(X, vm, mask, n, sep)]


def append_jsonl(path, rec):
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rec) + "\n")
