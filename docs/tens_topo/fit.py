"""TENS-TOPO: does a new shape stay clear of every part over the twin's dry-fire cycle? Today's bar beside it, same points, same method (check.py's).

    python -m docs.tens_topo.fit <shape> ...      -> fit.json (run today and the new one side by side)"""
from __future__ import annotations

import json
import sys

import numpy as np
import trimesh

from docs.tens_topo import build as B
from docs.tens_topo import check as C
from docs.tens_topo import judge as J

OUT = B.HERE / "fit.json"


def surface(shape, h=1.0):
    """The STEP as one closed mesh, frame B."""
    import gmsh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        w = [e for e in gmsh.model.occ.importShapes(str(J.REPO / J.SHAPES[shape])) if e[0] == 3]
        gmsh.model.occ.affineTransform(w, B.AFFINE)
        gmsh.model.occ.synchronize()
        g = gmsh.model.occ.getMass(*w[0]) * 2.81e-3
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
        gmsh.option.setNumber("Mesh.MeshSizeMin", 0.1)                # a large spline surface with fine knots would take minutes otherwise
        gmsh.option.setNumber("Mesh.Algorithm", 5)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(t.max()) + 1, int)
        ix[t] = np.arange(len(t))
        m = trimesh.Trimesh(x.reshape(-1, 3), ix[gmsh.model.mesh.getElementsByType(2)[1]].reshape(-1, 3))
    finally:
        gmsh.finalize()
    m.merge_vertices(digits_vertex=5)
    if m.volume < 0:
        m.invert()
    if not m.is_volume:                                          # gmsh left a gap between two faces: OpenCascade's own triangles then
        from docs.tens_topo.stripes import load
        P, T, _ = load(J.REPO / J.SHAPES[shape])
        m = trimesh.Trimesh(P, T)
        m.merge_vertices(digits_vertex=3)
        m.apply_transform(np.array([*B.AFFINE, 0, 0, 0, 1][:16]).reshape(4, 4))
    assert len(w) == 1 and m.is_volume, shape
    return m, g


def main(shape):
    from scipy.spatial import cKDTree
    m, g = surface(shape)
    mount = C.surface("keep_mount")
    near = cKDTree(np.vstack([m.vertices, trimesh.sample.sample_surface(m, 60000, seed=0)[0]]))
    gaps = {}
    for n, mo, x in C.parts_near():
        x = x[near.query(x, distance_upper_bound=4.0)[0] < 4.0]
        if not len(x):
            continue
        x = x[np.argsort(near.query(x)[0])[:2500]]
        if not mo:                                               # the faces it is mounted on touch on purpose
            x = x[C.signed(mount, x) > 0.35]
        d = C.signed(m, x) if len(x) else np.array([9.0])
        if d.min() < 3:
            gaps[n] = dict(moves=mo, least=round(float(d.min()), 2), at=x[d.argmin()].round(1).tolist())
    vol = lambda a, b: float(abs(a.intersection(b, engine="manifold").volume))  # noqa: E731
    row = dict(g=round(g, 1), box=m.bounds.round(2).tolist(), nogo_mm3={p.stem: v for p in sorted(B.STEP.glob("nogo*.step")) if (v := round(vol(m, C.surface(p.stem)), 1)) > 0.05},
               gaps_mm=dict(sorted(gaps.items(), key=lambda t: t[1]["least"])))
    print(shape, json.dumps(row, indent=0))
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "computed: mesh distances, points about 0.6 mm apart, the twin's dry-fire cycle; negative = overlap"}
    d[shape] = row
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for q in sys.argv[1:]:
        main(q)
