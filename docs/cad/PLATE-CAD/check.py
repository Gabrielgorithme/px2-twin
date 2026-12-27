"""PLATE-CAD: the saved parts against the solved shape, and the room to the carriage. -> check.json

    python -m docs.cad.PLATE-CAD.check cannot be imported by name (dash): run
    python docs/cad/PLATE-CAD/check.py <plate.step> <mirror.step> <liner.step> [out.json] [--cad <his CAD.npz>]

1. Shape: distance between the CAD plate's surface and MID-WEB's solved shape `new` (web.py, needs scratch/mw/mid.brep: `web take`), both ways, in
   the changed zone x -14 to 7, z 8 to 23.
2. Room: MID-WEB's room.py (same carriage, same path, same 0.12 mm points) on the CAD plates and on the liner's pocket walls. The liner's rubbing face
   (|y| 8.0) runs at its designed 0.1 mm beside the slider plate and is left out: its walls are measured to what of the carriage stands inside the
   notch, |y| < 8.05 (to the slider plate they read 0.1 + 0.05 mm, today's liner too). So is the curved slot, where the carriage's plastic slider touches.
3. With --cad (triangles taken by docs/cad/GUIDE-PAD/tess.py): the ten plastic sliders against the bolt guide over the whole travel, tools/pad_room.py.
   Left out until GUIDE-PAD (12-27), and the deeper guide ran into the front pair."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from importlib import import_module  # noqa: E402

place = import_module("docs.cad.PLATE-CAD.src").place
from docs.dryfire.mid_web import room as R  # noqa: E402
from docs.dryfire.mid_web import web as W  # noqa: E402

X0 = 235.88673      # part y of frame B's x = 0


def points(make, fine: float = 0.12, y1: float = 8.2, flip: float | None = None) -> tuple:
    """(nodes, triangles) of the surface near the notch; `make(gmsh)` builds the solid in frame B, or its reflection
    in y = `flip`, undone on the nodes (gmsh spoils faces when it reflects a solid)."""
    import gmsh

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    make(gmsh)
    gmsh.model.occ.synchronize()
    f = gmsh.model.mesh.field.add("Box")
    ya, yb = (3, y1) if flip is None else (2 * flip - y1, 2 * flip - 3)
    for k, v in dict(VIn=fine, VOut=3.0, XMin=-14, XMax=7, YMin=ya, YMax=yb, ZMin=8, ZMax=23.1, Thickness=6).items():
        gmsh.model.mesh.field.setNumber(f, k, v)
    gmsh.model.mesh.field.setAsBackgroundMesh(f)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.model.mesh.generate(2)
    tag, X, _ = gmsh.model.mesh.getNodes()
    at = np.zeros(int(tag.max()) + 1, int)
    at[tag] = np.arange(len(tag))
    T = at[np.concatenate([gmsh.model.mesh.getElementsByType(2, t)[1] for _, t in gmsh.model.getEntities(2)]).astype(int)].reshape(-1, 3)
    vol = sum(gmsh.model.occ.getMass(*v) for v in gmsh.model.getEntities(3))
    gmsh.finalize()
    used, T = np.unique(T, return_inverse=True)     # construction points also carry a node: left out
    X = X.reshape(-1, 3)[used]
    if flip is not None:
        X[:, 1] = 2 * flip - X[:, 1]
    return X, T.reshape(-1, 3), vol


def cad(step: str, layer: float):
    """The part's STEP in frame B on the +y side: x = part y - X0, |y| = layer - part z, z = -part x
    (mirror plate and liner: |y| = layer + part z, by `flip` = layer in points())."""
    def make(gmsh):
        occ = gmsh.model.occ
        v = [q for q in occ.importShapes(str(step), highestDimOnly=True) if q[0] == 3]
        place(occ, v, [0, 1, 0, -X0, 0, 0, -1, layer, -1, 0, 0, 0])
    return make


def near(X: np.ndarray) -> np.ndarray:
    return (X[:, 0] > -14) & (X[:, 0] < 7) & (X[:, 2] > 8) & (X[:, 2] < 23.05)


def carriage():
    from scipy.spatial import cKDTree

    from docs.dryfire.hits import behind

    sc, out = behind.scene(), {}
    for side in (1, -1):        # each plate has its own half of the carriage; pins, spacer and screw belong to both
        pts = []
        for n in R.PARTS:
            m = behind.part(sc, n)
            q = np.vstack([m.sample(int(m.area / 0.0012)), m.vertices]) * [1, side, 1]
            pts.append(q[(q[:, 1] > 3.0) & (q[:, 1] < 9.0)])
        out[side] = cKDTree(np.vstack(pts))
    return out


def room(X: np.ndarray, tree) -> np.ndarray:
    D = np.full(len(X), 0.9)
    for r, t in R.poses():
        c, s = math.cos(t), math.sin(t)
        q = X[:, [0, 2]] - r
        d, _ = tree.query(np.c_[q[:, 0] * c + q[:, 1] * s + R.REAR[0], X[:, 1], -q[:, 0] * s + q[:, 1] * c + R.REAR[1]], distance_upper_bound=0.9, workers=4)
        D = np.minimum(D, d)
    return D


def main() -> None:
    import trimesh

    cad_npz = sys.argv.pop(sys.argv.index("--cad") + 1) if "--cad" in sys.argv else None
    if cad_npz:
        sys.argv.remove("--cad")
    plate, mirror, liner = sys.argv[1:4]
    out = Path(sys.argv[4]) if len(sys.argv) > 4 else Path(__file__).with_name("check.json")
    o = dict(label="simulated on CAD geometry, nominal, mm", shape={}, room={})
    want = points(lambda g: W.mid(g, "scratch/mw/mid.brep", "new"))
    got = {"plate": points(cad(plate, 7.5)), "mirror": points(cad(mirror, 7.5), flip=7.5 if mirror_flips(mirror) else None)}
    A = trimesh.Trimesh(want[0], want[1], process=False)
    for n, (X, T, vol) in got.items():
        B = trimesh.Trimesh(X, T, process=False)
        row = dict(volume_mm3=round(vol, 2), solved_volume_mm3=round(want[2], 2))
        for k, (P, S) in dict(cad_to_solved=(X, A), solved_to_cad=(want[0], B)).items():
            P = P[near(P)]
            d = np.concatenate([trimesh.proximity.closest_point(S, q)[1] for q in np.array_split(P, 40)])
            i = int(d.argmax())
            row[k] = dict(largest=round(float(d[i]), 3), at=P[i].round(2).tolist(), p99=round(float(np.quantile(d, 0.99)), 3))
        o["shape"][n] = row
        print(n, row, flush=True)
    from scipy.spatial import cKDTree

    trees = carriage()
    inside = {k: cKDTree(t.data[t.data[:, 1] < 8.05]) for k, t in trees.items()}
    lin = points(cad(liner, 7.5), y1=8.4, flip=7.5)
    for n, X, side in (("plate", got["plate"][0], 1), ("mirror", got["mirror"][0], -1), ("liner", lin[0], 1), ("liner_mirror_side", lin[0], -1)):
        r = np.hypot(X[:, 0] - W.SLOT[0], X[:, 2])
        k = near(X) & (X[:, 2] > 8.4) & (r > 19.2)
        if n.startswith("liner"):       # only its walls, not the face the carriage runs along
            k &= X[:, 1] < 7.99
        X = X[k]
        D = room(X, inside[side] if n.startswith("liner") else trees[side])
        i = int(D.argmin())
        o["room"][n] = dict(least=round(float(D[i]), 3), at=X[i].round(2).tolist(), points=len(X))
        print(n, o["room"][n], flush=True)
    if cad_npz:
        from tools import pad_room

        rows = pad_room.room(dict(np.load(cad_npz)), only=lambda n: "BoltGuide" in n)
        o["rear_pads_turned"] = pad_room.turned(dict(np.load(cad_npz)))      # PAD-TURN
        print("rear-pin pads:", o["rear_pads_turned"] or "the right way round", flush=True)
        o["pads_to_guide"] = dict(limit=pad_room.GUIDE_ROOM, least=rows[0]["gap"], ok=rows[0]["gap"] >= pad_room.GUIDE_ROOM, rows=rows)
        print("pads to guide", o["pads_to_guide"]["least"], flush=True)
    else:
        print("the plastic sliders were NOT checked against the guide: give --cad <npz>", flush=True)
    out.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


def mirror_flips(step: str) -> bool:
    """The mirrored plate's part frame has its inner face at z -4 (mirrored about z 0) or 4."""
    import gmsh

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    v = gmsh.model.occ.importShapes(str(step), highestDimOnly=True)
    gmsh.model.occ.synchronize()
    b = gmsh.model.getBoundingBox(*v[0])
    gmsh.finalize()
    print("mirror box", np.round(b, 3))
    return b[2] < -1


if __name__ == "__main__":
    main()
