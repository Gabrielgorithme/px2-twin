"""GUIDE-LUG: room round the foot of the guide's slope (Fillet2), old and new solid: the carriage over its whole folding path, and the string. -> room.json

    python docs/cad/GUIDE-LUG/room.py <foot name> ...        names as in solids.json "feet"

The carriage as MID-WEB's room.py has it (his CAD's mesh as one piece, every 0.17 mm at the pin), here its parts within |y| 3.6 of the middle. Points every
0.1 mm on the guide's top, part x 143 to 152. The string in a normal shot stops at x -32.65 (190 gr, BOLTGUIDE-WALLS/height.json). Simulated on CAD geometry, nominal.
The plastic sliders are not in it, as in MID-WEB's: the front pads do meet the guide's underside, far from here (pads.py)."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.dryfire.mid_web import room as R  # noqa: E402


def top(brep: str) -> np.ndarray:
    """Points on the guide's upper faces, x -30.5 to -21."""
    import gmsh

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(REPO / "scratch/pc" / brep))
    gmsh.model.occ.synchronize()
    f = gmsh.model.mesh.field.add("Box")
    for k, v in dict(VIn=0.1, VOut=3.0, XMin=-31, XMax=-20.5, YMin=-4, YMax=4, ZMin=22.8, ZMax=26, Thickness=4).items():
        gmsh.model.mesh.field.setNumber(f, k, v)
    gmsh.model.mesh.field.setAsBackgroundMesh(f)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.model.mesh.generate(2)
    X = gmsh.model.mesh.getNodes()[1].reshape(-1, 3)
    gmsh.finalize()
    return X[(X[:, 0] > -30.5) & (X[:, 0] < -21) & (X[:, 2] > 23.3) & (np.abs(X[:, 1]) < 3.41)]


def main() -> None:
    from scipy.spatial import cKDTree

    from docs.dryfire.hits import behind

    feet = json.loads((HERE / "solids.json").read_text(encoding="utf-8"))["feet"]
    sc, pts = behind.scene(), []
    for n in R.PARTS:
        m = behind.part(sc, n)
        q = np.vstack([m.sample(int(m.area / 0.0012)), m.vertices])
        pts.append(q[np.abs(q[:, 1]) < 5.5])
    T = cKDTree(np.vstack(pts))
    o = dict(label="simulated on CAD geometry, nominal, mm", string_stops_x=-32.65, feet={})
    for name in sys.argv[1:]:
        X = top(feet[name]["brep"])
        D = np.full(len(X), 9.0)
        for r, t in R.poses():
            c, s = math.cos(t), math.sin(t)
            q = X[:, [0, 2]] - r
            d, _ = T.query(np.c_[q[:, 0] * c + q[:, 1] * s + R.REAR[0], X[:, 1], -q[:, 0] * s + q[:, 1] * c + R.REAR[1]], distance_upper_bound=9.0, workers=4)
            D = np.minimum(D, d)
        row = {}
        for k, m in dict(foot=X[:, 0] < -22.2, wall_top=X[:, 0] >= -22.2).items():
            i = np.flatnonzero(m)[D[m].argmin()]
            row[k] = dict(carriage=round(float(D[i]), 3), at=X[i].round(2).tolist())
        e = X[np.abs(X[:, 1]) > 3.3]
        row["edge_z_at_x"] = {str(x): round(float(e[np.abs(e[:, 0] - x) < 0.1, 2].max()), 3) for x in (-30, -29, -28, -27, -26, -25, -24, -23, -22)}
        o["feet"][name] = row
        print(name, len(X), json.dumps(row), flush=True)
    (HERE / "room.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()