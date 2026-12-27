"""MID-WEB: room between the carriage and the web, as drawn and as proposed, over the carriage's whole folding path. -> room.json

    python -m docs.dryfire.mid_web.room <shape> ...

The carriage (his CAD's mesh, as one piece: front pin along z 17, then down the R17 arc; rear pin along z 6; as GUIDE-HOLD's room.py) passes points on the
plate's own surface every 0.12 mm (gmsh on the shape FE uses), x -14 to 6, z 8.4 to 23. The front pin's plastic slider touches the curved slot and is left out:
tools/pad_room.py checks the plastic sliders (GUIDE-PAD).
Steps of 0.17 mm at the pin; nearest of 1.1 million points on the carriage, so a gap reads at most 0.01 mm too large. Simulated on CAD geometry, nominal."""
from __future__ import annotations

import json
import math
import sys

import numpy as np

from docs.dryfire.mid_web import web as W

REAR, FRONT, ARC, R = np.array([-19.1777, 6.0]), np.array([1.2853, -4.1126]), np.array([-15.192, 0.0]), 17.0
PARTS = ("PlateSliderV3#1", "SliderSpacer#1", "M2.5x16#1", "3x7.5 Dowel#1", "PlateSliderV3_M#1", "3x7.5 Dowel#2")


def poses():
    d0 = FRONT - REAR
    L, a0 = float(np.hypot(*d0)), math.atan2(d0[1], d0[0])
    path = [ARC + R * np.array([math.cos(a), math.sin(a)]) for a in np.arange(math.atan2(*(FRONT - ARC)[::-1]), math.pi / 2, 0.01)] + [np.array([x, 17.0]) for x in np.arange(-15.2, -40, -0.4)]
    for f in path:
        r = np.array([f[0] - math.sqrt(L**2 - (f[1] - 6.0)**2), 6.0])
        d = f - r
        yield r, math.atan2(d[1], d[0]) - a0


def surface(shape: str) -> np.ndarray:
    import gmsh

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    W.mid(gmsh, "scratch/mw/mid.brep", shape)
    gmsh.model.occ.synchronize()
    f = gmsh.model.mesh.field.add("Box")
    for k, v in dict(VIn=0.12, VOut=3.0, XMin=-14, XMax=6, YMin=3, YMax=8, ZMin=8.4, ZMax=23.1, Thickness=6).items():
        gmsh.model.mesh.field.setNumber(f, k, v)
    gmsh.model.mesh.field.setAsBackgroundMesh(f)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.model.mesh.generate(2)
    X = np.vstack([gmsh.model.mesh.getNodes(2, t, True)[1].reshape(-1, 3) for _, t in gmsh.model.getBoundary(gmsh.model.getEntities(3), oriented=False)])
    gmsh.finalize()
    r = np.hypot(X[:, 0] - W.SLOT[0], X[:, 2])
    return X[(X[:, 0] > -14) & (X[:, 0] < 6) & (X[:, 2] > 8.4) & (X[:, 2] < 23) & (r > 19.2)]


def main() -> None:
    from scipy.spatial import cKDTree

    from docs.dryfire.hits import behind

    sc = behind.scene()
    pts = []
    for n in PARTS:
        m = behind.part(sc, n)
        q = np.vstack([m.sample(int(m.area / 0.0012)), m.vertices])
        for s in ((1, -1) if n[:4] in ("M2.5", "Slid") else (-1,) if n.endswith(("_M#1", "Dowel#2")) else (1,)):
            p = q * [1, s, 1]
            pts.append(p[(p[:, 1] > 3.0) & (p[:, 1] < 8.3)])
    T = cKDTree(np.vstack(pts))
    p = W.HERE / "room.json"
    db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated on CAD geometry, nominal, mm", shapes={})
    for shape in sys.argv[1:]:
        X = surface(shape)
        D = np.full(len(X), 0.9)
        for r, t in poses():
            c, s = math.cos(t), math.sin(t)
            q = X[:, [0, 2]] - r
            d, _ = T.query(np.c_[q[:, 0] * c + q[:, 1] * s + REAR[0], X[:, 1], -q[:, 0] * s + q[:, 1] * c + REAR[1]], distance_upper_bound=0.9, workers=4)
            D = np.minimum(D, d)
        o = {}
        for n, k in dict(all=X[:, 0] < 99, floors=(X[:, 1] > 6.05) & (X[:, 1] < 6.8), through_wall=(X[:, 1] > 6.8), front_end=(X[:, 1] < 6.0) & (X[:, 2] < 11.5) & (X[:, 0] < 3.6)).items():
            i = np.flatnonzero(k)[D[k].argmin()]
            o[n] = dict(gap=round(float(D[i]), 3), at=X[i].round(2).tolist())
        db["shapes"][shape] = o
        print(shape, len(X), json.dumps(o), flush=True)
        p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
