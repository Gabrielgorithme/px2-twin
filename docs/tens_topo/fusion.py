"""TENS-TOPO: Fusion's shapes (fusion/*.stl, posts and filled seats in) in our own solver, held and pulled as simple.py does with today's bar: both hands, side faces of the mount fixed, linear.

    python -m docs.tens_topo.fusion <file name's start> [h] ...     -> fusion/judge.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import judge as J
from docs.tens_topo import simple as P

HERE = B.HERE / "fusion"
WORK = B.G.REPO / "scratch/tens_topo/fusion_fe"
CASES = (("dry fire, level", 5050, 0), ("arm swings up", 5050, 160), ("arm swings down", 5050, -60), ("shot", 1520, 140))


def mesh(stl, h):
    import gmsh
    gmsh.initialize()
    try:
        for k, v in {"General.Terminal": 0, "General.NumThreads": 2, "Mesh.MeshSizeMax": h, "Mesh.MeshSizeMin": h * 0.6, "Mesh.MeshSizeFromCurvature": 0, "Mesh.MeshSizeExtendFromBoundary": 1, "Mesh.Algorithm3D": 10, "Mesh.SecondOrderLinear": 1}.items():
            gmsh.option.setNumber(k, v)
        gmsh.merge(str(stl))
        gmsh.model.mesh.removeDuplicateNodes()
        gmsh.model.mesh.createTopology()                         # Fusion's own facets are the outer faces, nothing smoothed
        gmsh.model.geo.addVolume([gmsh.model.geo.addSurfaceLoop([t for _, t in gmsh.model.getEntities(2)])])
        gmsh.model.geo.synchronize()
        gmsh.model.mesh.generate(3)
        gmsh.model.mesh.optimize("Netgen")
        gmsh.model.mesh.setOrder(2)
        tag, X, _ = gmsh.model.mesh.getNodes()
        T = gmsh.model.mesh.getElementsByType(11)[1].reshape(-1, 10).astype(int)
    finally:
        gmsh.finalize()
    used, inv = np.unique(T, return_inverse=True)
    at = dict(zip(tag.astype(int), range(len(tag))))
    X = X.reshape(-1, 3)[[at[t] for t in used]]
    return X, inv.reshape(-1, 10)


def outer(T):
    """Outer faces, six nodes each."""
    f = np.concatenate([T[:, q] for q in ([0, 1, 2, 4, 5, 6], [0, 3, 1, 7, 9, 4], [1, 3, 2, 9, 8, 5], [0, 2, 3, 6, 8, 7])])
    _, i, n = np.unique(np.sort(f[:, :3], axis=1), axis=0, return_index=True, return_counts=True)
    return f[i[n == 1]]


def solve(stl, h):
    from tools.fe.ccx import run_ccx
    name = f"TTG_{stl.stem[:10]}_{int(h * 100)}"
    d = Path(J.ring_module().R.CACHE) / name
    d.mkdir(parents=True, exist_ok=True)
    frd = d / f"{name}.frd"
    if frd.exists() and b"9999" in frd.read_bytes()[-40:]:        # solved before: same nodes, read back from its deck
        X, T = back(d / f"{name}.inp")
        return read(name, frd, X, T, h)
    X, T = mesh(stl, h)
    f = outer(T)
    held = np.unique(f[[np.ptp(X[q][:, 1]) < 0.02 and (abs(X[q[0], 1] - 10.5) < 0.05 or abs(X[q[0], 1] + 10.6) < 0.05) and X[q][:, 0].max() < -224.4 and X[q][:, 2].min() > 12.9 for q in f]])
    hands = []
    for s in (1, -1):                                            # the force spread over the post's wall, z 20 to 22: a third of each face at its three middle nodes
        c = np.array([B.S[0], B.YM + s * (B.S[1] - B.YM)])
        q = f[np.all(abs(np.hypot(*(np.moveaxis(X[f[:, :3]][:, :, :2] - c, -1, 0))) - B.RP) < 0.4, axis=1)]
        z = X[q[:, :3]][:, :, 2].mean(1)
        q = q[(z > 20) & (z < 22)]
        a = np.linalg.norm(np.cross(X[q[:, 1]] - X[q[:, 0]], X[q[:, 2]] - X[q[:, 0]]), axis=1) / 2
        g = (X[q[:, 3:]].mean(1) - [*c, 21.0])     # Fusion's facets leave the post's wall uneven: weigh them so that the pull is on the knob's axis at z 21, as in simple.py
        k0 = np.linalg.solve((g * a[:, None]).T @ g, -(g * a[:, None]).sum(0))
        a = a * (1 + g @ k0)
        w = np.zeros(len(X))
        for k in (3, 4, 5):
            np.add.at(w, q[:, k], a / 3)
        print("pull's middle off by", ((X * w[:, None]).sum(0) / w.sum() - [*c, 21.0]).round(4), "weights", (1 + g @ k0).min().round(2), (1 + g @ k0).max().round(2), flush=True)
        hands.append((s, w / w.sum(), a.sum()))
    o = T[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]                     # gmsh's last two nodes are the other way round in CalculiX
    L = ["*NODE, NSET=NALL", *(f"{i + 1}, {x[0]:.6f}, {x[1]:.6f}, {x[2]:.6f}" for i, x in enumerate(X)), "*ELEMENT, TYPE=C3D10, ELSET=BAR", *(f"{i + 1}, " + ", ".join(map(str, e + 1)) for i, e in enumerate(o)),
         "*MATERIAL, NAME=AL", "*ELASTIC", "71700, 0.33", "*SOLID SECTION, ELSET=BAR, MATERIAL=AL", "*BOUNDARY", *(f"{i + 1}, 1, 3" for i in held)]
    for _, pull, up in CASES:
        L += ["*STEP", "*STATIC", "*CLOAD, OP=NEW"]
        for s, w, _a in hands:
            for k, v in enumerate((pull * P.D[0], s * pull * P.D[1], up)):
                if v:
                    L += [f"{i + 1}, {k + 1}, {v * w[i]:.8g}" for i in np.flatnonzero(w)]
        L += ["*NODE FILE", "U", "*EL FILE", "S", "*END STEP"]
    inp = d / f"{name}.inp"
    inp.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(name, "nodes", len(X), "held", len(held), "post wall mm2", [round(q[2], 1) for q in hands], flush=True)
    run_ccx(inp, where="winder", timeout_s=1200, hint=dict(n_nodes=len(X), nonlinear=False, expect_s=60, peak_gb=3.2))
    return read(name, frd, X, T, h)


def back(inp):
    X, T, at = [], [], None
    for ln in inp.read_text(encoding="utf-8").splitlines():
        if ln[0] == "*":
            if ln.startswith("*MATERIAL"):
                break
            at = X if ln.startswith("*NODE") else T
        else:
            at.append(ln.split(",")[1:])
    return np.array(X, float), np.array(T, int)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]] - 1


def read(name, frd, X, T, h):
    E = J.ring_module().R
    Path(str(frd) + ".npz").unlink(missing_ok=True)
    U, S = E.frd(str(frd), len(X))
    vol = (np.linalg.det(X[T[:, 1:4]] - X[T[:, :1]]) / 6).sum()
    row = dict(mm3=round(abs(float(vol))), nodes=len(X), h=h)
    m = np.array([1, -1, 1]) * (X - [0, B.YM, 0]) + [0, B.YM, 0]
    r = np.minimum(np.hypot(*(X[:, :2] - B.S).T), np.hypot(*(m[:, :2] - B.S).T))
    knob = (np.hypot(*(X[:, :2] - B.S).T) < 8.4) & (X[:, 2] > 19.5)
    ok = (X[:, 0] > -228) & ~(((abs(X[:, 1] - 10.5) < 0.6) | (abs(X[:, 1] + 10.6) < 0.6)) & (X[:, 0] < -224)) & ~((r < 9.6) & (X[:, 2] > 18.9))
    for i, (what, _p, _u) in enumerate(CASES):
        row[what] = dict(sink_mm=round(float(-U[i][knob][:, 2].mean()), 3), move_mm=U[i][knob].mean(0).round(3).tolist(), highest=J.peaks(X, E.mises(S[i]), ok, 5))
    return row


if __name__ == "__main__":
    v = [q for q in sys.argv[1:]]
    for q in v:
        n, _, h = q.partition(":")
        stl = WORK / f"{n}_post.stl" if n in ("today", "slim") else next(HERE.glob(n + "*.stl"))
        row = solve(stl, float(h or 1.0))
        part = WORK / f"row_{n}_{h or 1.0}.json"                 # several run side by side; `python -m docs.tens_topo.fusion` alone gathers them
        part.write_text(json.dumps(dict(name=stl.stem, **row)), encoding="utf-8", newline="\n")
        print(n, json.dumps(row), flush=True)
    if not v:
        rows = {p.stem[4:]: json.loads(p.read_text(encoding="utf-8")) for p in sorted(WORK.glob("row_*.json"))}
        (HERE / "judge.json").write_text(json.dumps({"label": "simulated on assumed loads, linear, posts and filled seats in; MPa away from the held faces and the post", **rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
