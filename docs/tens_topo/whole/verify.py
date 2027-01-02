"""TENS-TOPO: the optimiser's cells against CalculiX: half a finished bar in curved-edge tetrahedra, held and pushed by wholeopt.py's own rule, work of the three load cases compared. Simulated, linear.

    python -m docs.tens_topo.whole.verify <STEP, frame B> [element size]      ; compare with `wholeopt weigh <n> <same STEP>`"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import fusion as FU
from docs.tens_topo.whole import wholeopt as O


def mesh(step, h):
    import gmsh
    gmsh.initialize()
    try:
        for k, v in {"General.Terminal": 0, "General.NumThreads": 3, "Mesh.MeshSizeMax": h, "Mesh.MeshSizeMin": h / 3, "Mesh.MeshSizeFromCurvature": 8, "Mesh.Algorithm3D": 1, "Mesh.Algorithm": 6}.items():
            gmsh.option.setNumber(k, v)
        occ = gmsh.model.occ
        w = [e for e in occ.importShapes(str(step)) if e[0] == 3]
        if "Tensioner_" in str(step):                            # his part's own frame
            occ.affineTransform(w, B.AFFINE)
        occ.intersect(w, [(3, occ.addBox(-260, B.YM, 0, 100, 65, 40))])
        occ.synchronize()
        for k in (1, 1.06, 0.94, 1.12):                          # now and then the cells of two thin faces cross at one size
            try:
                gmsh.option.setNumber("Mesh.MeshSizeMax", h * k)
                gmsh.model.mesh.clear()
                gmsh.model.mesh.generate(3)
                break
            except Exception as e:
                print("mesh size", round(h * k, 2), e, flush=True)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
        gmsh.model.mesh.setOrder(2)
        tag, X, _ = gmsh.model.mesh.getNodes()
        T = gmsh.model.mesh.getElementsByType(11)[1].reshape(-1, 10).astype(int)
    finally:
        gmsh.finalize()
    at = np.zeros(int(tag.max()) + 1, int)
    at[tag.astype(int)] = np.arange(len(tag))
    u, inv = np.unique(at[T], return_inverse=True)
    return X.reshape(-1, 3)[u], inv.reshape(-1, 10)


def main(step, h=2.0):
    from docs.tens_topo import judge as J
    from tools.fe.ccx import run_ccx
    h, n = float(h), Path(step).stem
    X, T = mesh(step, h)
    s = O.Body.__new__(O.Body)
    s.X, s.hx, s.hz = X, 0.56, 0.56
    X[abs(X[:, 2] - 19) < 1e-3, 2] = 19.0
    q = FU.outer(T)
    a = np.linalg.norm(np.cross(X[q[:, 1]] - X[q[:, 0]], X[q[:, 2]] - X[q[:, 0]]), axis=1) / 2
    area = np.zeros(len(X))
    for k in (3, 4, 5):                                          # an even push on a six-node face goes to its three middle nodes
        np.add.at(area, q[:, k], a / 3)
    F = s.loads(area)
    R = J.ring_module().R
    d = Path(R.CACHE) / f"TTV3_{n}_{int(h * 100)}"
    d.mkdir(parents=True, exist_ok=True)
    name = f"TTV3_{n}_{int(h * 100)}"
    held = np.flatnonzero((abs(X[:, 1] - 10.5) < 1e-3) & (X[:, 0] < -229.5) & (X[:, 2] > 13.4) & (X[:, 2] < 22.1))
    mid = np.flatnonzero(abs(X[:, 1] - B.YM) < 1e-4)
    L = ["*NODE, NSET=NALL", *(f"{i + 1}, {x[0]:.6f}, {x[1]:.6f}, {x[2]:.6f}" for i, x in enumerate(X)), "*ELEMENT, TYPE=C3D10, ELSET=BAR", *(f"{i + 1}, " + ", ".join(map(str, e + 1)) for i, e in enumerate(T[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]])),
         "*MATERIAL, NAME=AL", "*ELASTIC", "71700, 0.33", "*SOLID SECTION, ELSET=BAR, MATERIAL=AL", "*BOUNDARY", *(f"{i + 1}, 1, 3" for i in held), *(f"{i + 1}, 2, 2" for i in mid)]
    for k in range(F.shape[1]):
        L += ["*STEP", "*STATIC", "*CLOAD, OP=NEW", *(f"{i // 3 + 1}, {i % 3 + 1}, {F[i, k]:.8g}" for i in np.flatnonzero(abs(F[:, k]) > 1e-9)), "*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    inp = d / f"{name}.inp"
    inp.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    vol = abs((np.linalg.det(X[T[:, 1:4]] - X[T[:, :1]]) / 6).sum())
    print(name, "nodes", len(X), "held", len(held), "g", round(2 * vol * O.RHO, 1), flush=True)
    run_ccx(inp, where="winder", timeout_s=900, hint=dict(n_nodes=len(X), nonlinear=False, expect_s=60, peak_gb=3))
    Path(str(d / f"{name}.frd") + ".npz").unlink(missing_ok=True)
    U, S = R.frd(str(d / f"{name}.frd"), len(X))
    rim = (abs(X[:, 2] - 19) < 1e-6) & (abs(np.hypot(*(X[:, :2] - B.S).T) - 7.4) < 0.9)
    work = [float((F[:, k] * U[k].ravel()).sum()) for k in range(3)]
    r = np.hypot(*(X[:, :2] - B.S).T)
    ok = (X[:, 0] > -226) & (r > 9.5)
    print(n, "CalculiX work", np.round(work), "sum", round(sum(work)), "knob mm", [u[rim].mean(0).round(3).tolist() for u in U], "| highest MPa away from hold and hole", [J.peaks(X, R.mises(S[k]), ok, 2) for k in range(3)], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
