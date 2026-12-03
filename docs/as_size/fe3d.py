"""AS-SIZE: small helpers to run the repo's TET10 solver (px2_twin/sims/carriage_statics/fe_tet10.py) on a 3D gmsh
(OpenCASCADE) model. gmsh gives linear tetrahedra; the mid-edge nodes are added on the straight edges, as fe_tet10.extrude
does, so curved faces are faceted at the local mesh size. Units mm, N, MPa.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402

_EDGES = fe._EDGES


def tet10_from_gmsh(gmsh) -> fe.Mesh:
    """Read the 3D linear tetrahedra of the current gmsh model and build a TET10 Mesh."""
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz = xyz.reshape(-1, 3)
    pos = {int(t): i for i, t in enumerate(tags)}
    etypes, _, enodes = gmsh.model.mesh.getElements(3)
    C = None
    for et, en in zip(etypes, enodes):
        if et == 4:  # 4-node tetrahedron
            C = np.array([pos[int(t)] for t in en], dtype=np.int64).reshape(-1, 4)
    used = np.unique(C)
    remap = -np.ones(len(xyz), dtype=np.int64)
    remap[used] = np.arange(len(used))
    V = xyz[used]
    C = remap[C]
    x = V[C]
    vol = np.einsum("ij,ij->i", np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), x[:, 3] - x[:, 0])
    neg = vol < 0
    C[neg, 1], C[neg, 2] = C[neg, 2].copy(), C[neg, 1].copy()
    E = np.vstack([np.sort(C[:, list(e)], axis=1) for e in _EDGES])
    uniq, inv = np.unique(E, axis=0, return_inverse=True)
    inv = inv.reshape(6, -1).T
    mids = 0.5 * (V[uniq[:, 0]] + V[uniq[:, 1]])
    nodes = np.vstack([V, mids])
    return fe.Mesh(nodes=nodes, tets=np.hstack([C, inv + len(V)]), n_corner=len(V),
                   info=dict(n_tet=int(len(C)), n_node=int(len(nodes))))


def traction_load(mesh: fe.Mesh, faces: np.ndarray, traction_fn) -> np.ndarray:
    """Consistent nodal loads for a traction vector field t(x) (N/mm2), x (n,3) -> (n,3), over 6-node faces."""
    f = np.zeros(3 * len(mesh.nodes))
    X = mesh.nodes[faces]
    area2 = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1)
    for w, (xi, eta) in zip(fe._TQ_W, fe._TQ_P):
        N = fe._N6(xi, eta)
        xg = np.einsum("n,fnk->fk", N, X)
        t = traction_fn(xg) * (w * 0.5 * area2)[:, None]  # (F,3)
        for k in range(3):
            np.add.at(f, 3 * faces + k, t[:, k][:, None] * N[None, :])
    return f


def face_centroids(mesh: fe.Mesh, faces: np.ndarray) -> np.ndarray:
    return mesh.nodes[faces[:, :3]].mean(1)


def solve(mesh: fe.Mesh, E: float, nu: float, f: np.ndarray, fixed_nodes: np.ndarray):
    K = fe.assemble_K(mesh, E, nu)
    fixed = (3 * fixed_nodes[:, None] + np.arange(3)[None, :]).ravel()
    u, info, _ = fe.solve_identity(K, f, fixed, mesh.nodes, M="pardiso", direct_max_dofs=0)
    avg, elem = fe.nodal_stress(mesh, u, E, nu)
    return u, avg, elem, info
