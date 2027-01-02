"""TENS-BAR-CAD: the bar as SolidWorks exports it against the approved solid, both ways, in his part's axes, mm (simulated geometry). About 40 s.
python docs/cad/TENS-BAR-CAD/against.py <drawn.step> [out.json]      Both files meshed by gmsh, 0.08 to 0.5 mm: build123d's own mesher gives up on the large underside face without leaving an error."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
TARGET = REPO / "docs/tens_topo/result/Tensioner_final.step"


def mesh(f, out):
    import gmsh
    gmsh.initialize()
    for n, v in {"General.Terminal": 0, "General.NumThreads": 4, "Mesh.MeshSizeMax": .5, "Mesh.MeshSizeMin": .08, "Mesh.MeshSizeFromCurvature": 40, "Mesh.Algorithm": 6}.items():
        gmsh.option.setNumber(n, v)
    gmsh.model.occ.importShapes(f)
    gmsh.model.occ.synchronize()
    gmsh.model.mesh.generate(2)
    i, x, _ = gmsh.model.mesh.getNodes()
    m = np.zeros(int(i.max()) + 1, int)
    m[i.astype(int)] = np.arange(len(i))
    bare = [t for _, t in gmsh.model.getEntities(2) if not len(gmsh.model.mesh.getElements(2, t)[0])]
    t, _, e = gmsh.model.mesh.getElements(2)
    np.savez(out, X=x.reshape(-1, 3), T=np.concatenate([m[b.astype(int)].reshape(-1, 3) for a, b in zip(t, e) if a == 2]), bare=bare)
    gmsh.finalize()


def far(a, c, lim=.05):
    import pyvista as pv
    import trimesh
    p = np.r_[a["X"], trimesh.sample.sample_surface(trimesh.Trimesh(a["X"], a["T"], process=False), 60000, seed=1)[0]]
    d = np.abs(pv.PolyData(p).compute_implicit_distance(pv.make_tri_mesh(c["X"], c["T"]))["implicit_distance"])
    o = {"spots": len(p), "max": round(float(d.max()), 3), "over limit": int((d > lim).sum()), "worst": []}
    got = []
    for i in np.argsort(-d):
        if d[i] < lim or len(got) >= 12:
            break
        if all(np.linalg.norm(p[i] - g) > 2 for g in got):
            got.append(p[i])
            o["worst"].append([*[round(float(x), 2) for x in p[i]], round(float(d[i]), 3)])
    knob = np.hypot(p[:, 0] - 57, np.abs(p[:, 2]) - 38.55) < 6.6
    corner = knob & (p[:, 1] < -9.0) & (p[:, 1] > -9.65) & (np.hypot(p[:, 0] - 57, np.abs(p[:, 2]) - 38.55) > 5.9)
    o["without the knob hole's floor corner (his R0.5)"] = {"max": round(float(d[~corner].max()), 3), "over limit": int((d[~corner] > lim).sum())}
    return o


if __name__ == "__main__":
    if sys.argv[1] == "mesh":
        mesh(*sys.argv[2:4])
        sys.exit()
    with tempfile.TemporaryDirectory() as tmp:
        f = [str(Path(tmp) / n) for n in ("d.npz", "t.npz")]
        for p in [subprocess.Popen([sys.executable, __file__, "mesh", str(s), o]) for s, o in zip((sys.argv[1], TARGET), f)]:
            assert p.wait() == 0
        D, T = ({k: v for k, v in np.load(x).items()} for x in f)
    vol = [round(float(np.einsum("ij,ij->i", m["X"][m["T"][:, 0]], np.cross(m["X"][m["T"][:, 1]], m["X"][m["T"][:, 2]])).sum() / 6), 1) for m in (D, T)]
    r = {"label": "simulated geometry, mm", "limit": .05, "volume drawn, target (mesh)": vol, "off %": round(100 * (vol[0] / vol[1] - 1), 3), "faces not meshed": [len(D["bare"]), len(T["bare"])],
         "drawn to target": far(D, T), "target to drawn": far(T, D)}
    print(json.dumps(r, indent=1))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
