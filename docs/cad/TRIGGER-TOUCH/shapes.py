"""TRIGGER-TOUCH: exact layers of the mid arms and the trigger halves, cut from the CAD's STEP files and laid on today's CAD (frame B x, z, mm).
    python docs/cad/TRIGGER-TOUCH/shapes.py C:/PX2work/sw_jobs/SMALL-EDITS-CAD/copy_tess.npz       -> registration.json: distance to the triangles
    python docs/cad/TRIGGER-TOUCH/shapes.py new                                                    -> new_*.step, new_parts.npz (needs touch.py's sizes)
STEP files: mid arms of the 25 December export (LEVER-RING/solids), trigger halves as saved 22 December (TRIG-STOP-TRIM). What changed since is inside
the outlines used here: the arm's rear screw, the crank hole's edge round, the safety pocket and the release block's pin hole."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import gmsh  # noqa: E402
import numpy as np  # noqa: E402
import shapely  # noqa: E402

import arm_geo as G  # noqa: E402
from tools import pad_room as R  # noqa: E402

STOP = np.array([R.STOP, 6.0])                                      # rear pin at the rear stop
CRANK = np.array(R.frames(R.STOP, 0.0)["midarm"][:2])
TPIV, TURN = np.array([-215.8867, 6.0]), 0.0408                      # trigger pivot; trigger part x axis in B as drawn, rad (rest -0.80 deg), fitted
M_OFF = np.array([25.5864, -58.1676])                                # right mid arm's part frame against the left one's (LEVER-RING)
FILES = {"L": "LEVER-RING/solids/PlateMidarmV2.step", "R": "LEVER-RING/solids/PlateMidarmV2_M.step",
         "TL": "TRIG-STOP-TRIM/TriggerLeft_saved.step", "TR": "TRIG-STOP-TRIM/TriggerRight_saved.step"}
NAMES = {"L": "A. Arm-1~PlateMidarmV2-2", "R": "A. Arm-1~PlateMidarmV2_M-1", "TL": "A. Slider-1~TriggerLeft-1", "TR": "A. Slider-1~TriggerRight-1"}
Y = [0.6, 1.6, 2.6, 3.6, 4.6]                                        # layers |y| where arm and trigger can meet; the arms also at 6.0 (their web)


def z_of(k, y):
    return {"L": 5.5 - y, "R": 13.018 + y, "TL": y - 5.25, "TR": -5.25 - y}[k]


_a, _b = np.subtract(G.CRANK, G.EYE), CRANK - STOP
_t = math.atan2(_b[1], _b[0]) - math.atan2(_a[1], _a[0])


def turn(p, a, frm, to):
    q = np.asarray(p, float) - frm
    return np.c_[q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)] + to


def arm_to_b(p):
    return turn(p, _t, G.EYE, STOP)


def trig_to_b(p):
    return turn(np.asarray(p, float) * [1, -1], TURN, 0, TPIV)


def layers(k):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    v = [d for d in o.importShapes(str(HERE.parent / FILES[k])) if d[0] == 3]
    o.synchronize()
    b = gmsh.model.getBoundingBox(*v[0])
    out = {}
    for y in Y + ([6.0] if k in "LR" else []):
        s = o.addRectangle(b[0] - 5, b[1] - 5, z_of(k, y), b[3] - b[0] + 10, b[4] - b[1] + 10)
        f, _ = o.intersect([(2, s)], v, removeTool=False)
        o.synchronize()
        parts = []
        for one in f:
            lines = []
            for _, c in gmsh.model.getBoundary([one], oriented=False):
                lo, hi = gmsh.model.getParametrizationBounds(1, c)
                lines.append(shapely.LineString(gmsh.model.getValue(1, c, np.linspace(lo[0], hi[0], 60)).reshape(-1, 3)[:, :2]))
            faces = shapely.get_parts(shapely.polygonize([shapely.union_all(shapely.set_precision(np.array(lines), 5e-3))]))
            parts.append(max(faces, key=lambda q: shapely.Polygon(q.exterior).area))
        g = shapely.union_all(parts)
        if k == "R":
            g = shapely.transform(g, lambda p: p - M_OFF)
        assert abs(g.area - sum(o.getMass(*q) for q in f)) < 0.5, (k, y, g.area)
        if k in "LR":                                                # the rear screw left this place on 28 December (LEVER-RING): its hole is filled
            g = g.union(shapely.Point(G.OLD_SCREW).buffer(3.3).intersection(shapely.Point(-31.864, 23.061).buffer(21.5, 256)))
        out[y] = g                                                   # part frame; both mid arms in the left one's
        o.remove(f, True)
        o.synchronize()
    gmsh.finalize()
    return out


def register(npz):
    P, F, W, out = dict(np.load(npz)), R.frames(R.STOP, 0.0), R.frames(*R._PATH[-1]), {}
    for k in FILES:
        p = P[NAMES[k]].astype(float).reshape(-1, 3)
        p = p[np.abs(p[:, 1]) < 0.01][:, [0, 2]]                      # corners on the inner face, y 0: exactly on the CAD's outline
        q = shapely.points(np.unique(np.round(R.xf(p, W["midarm"], F["midarm"]) if k in "LR" else p, 4), axis=0))
        e = shapely.boundary(shapely.transform(layers(k)[0.6], arm_to_b if k in "LR" else trig_to_b))
        zone = shapely.box(-222, -50, -186, 4) if k in "LR" else shapely.box(-219, -46, -190, 4)
        hole = shapely.union_all([shapely.Point(arm_to_b([h])[0]).buffer(1.6) for h in (G.SCREW, G.OLD_SCREW)]) if k in "LR" else shapely.Point(-198.0, -.7).buffer(2).union(shapely.Point(-209.6, 4.3).buffer(2.6))
        q = q[shapely.contains(zone.difference(hole), q)]
        worst = float(shapely.distance(e, q).max())
        out[NAMES[k].split("~")[1]] = round(worst, 3)
        print(k, out, flush=True)
    r = dict(label="largest distance, mm, of today's CAD triangle corners (28 Dec, inner face) from the STEP outlines used, near the trigger; screw, pin and safety holes left out", source=Path(npz).name, max=out)
    (HERE / "registration.json").write_text(json.dumps(r, indent=1) + "\n", newline="\n")


def new_parts():
    import touch as T
    tris = {}
    for k, f in FILES.items():
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        o = gmsh.model.occ
        v = [d for d in o.importShapes(str(HERE.parent / f)) if d[0] == 3]
        o.synchronize()
        old = o.getMass(*v[0])
        if k in "LR":
            off = M_OFF if k == "R" else np.zeros(2)
            z0, s = (13.018, 1) if k == "R" else (5.5, -1)            # inner face, way out
            cyl = lambda c, r, a, b: (3, o.addCylinder(c[0] + off[0], c[1] + off[1], z0 + s * a, 0, 0, s * (b - a), r))   # noqa: E731
            v, _ = o.fuse(v, [cyl(G.OLD_SCREW, 3.15 if k == "R" else 1.3, 0, 6.45)])
            tool = [cyl(T.SCREW, 1.55 if k == "R" else 1.25, -1, 8)] + ([cyl(T.SCREW, 3.1, 3.45, 8)] if k == "R" else [])
            for i, path in enumerate(G.pocket(**T.ARM)):
                path = [tuple(np.add(q, [*off, *off][:len(q)])) for q in path]
                p, fill = G.rounded(o, path, T.FLOOR, T.UPTO) if i else (G.prism(o, path), [])
                if k == "R":                                         # its floor looks the other way
                    o.mirror(p + fill, 0, 0, 1, 0)
                    o.translate(p + fill, 0, 0, z0 + 5.5)
                if fill:
                    v, _ = o.fuse(v, fill)
                tool += p
        else:
            g = T.toe_cut(T.TOE)
            pts = T.toe_path(T.TOE)
            tool = G.prism(o, pts)
            o.dilate(tool, 0, 0, 0, 1, 1, 3)
            o.translate(tool, 0, 0, -11)
            assert g.area > 0
        v, _ = o.cut(v, tool)
        o.synchronize()
        assert len(o.getEntities(3)) == 1, o.getEntities(3)
        name = NAMES[k].split("~")[1].rsplit("-", 1)[0]
        print(name, "volume", round(old, 2), "->", round(o.getMass(*v[0]), 2), flush=True)
        gmsh.write(str(HERE / f"new_{name}.step"))
        gmsh.option.setNumber("Mesh.MeshSizeMax", 1.0)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
        gmsh.model.mesh.generate(2)
        tags, X, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(tags.max()) + 1, int)
        ix[tags.astype(int)] = np.arange(len(tags))
        X = X.reshape(-1, 3)
        e = ix[gmsh.model.mesh.getElementsByType(2)[1].astype(int)].reshape(-1, 3)
        y = {"L": 5.5 - X[:, 2], "R": 13.018 - X[:, 2], "TL": X[:, 2] + 5.25, "TR": X[:, 2] + 5.25}[k]
        if k in "LR":                                                # stowed, as the CAD and the twin store it
            q = arm_to_b(X[:, :2] - off)
            q = R.xf(q, R.frames(R.STOP, 0.0)["midarm"], R.frames(*R._PATH[-1])["midarm"])
        else:
            q = trig_to_b(X[:, :2])
        tris[NAMES[k]] = np.stack([q[:, 0], y, q[:, 1]], 1)[e].astype(np.float32)
        gmsh.finalize()
    np.savez_compressed(HERE / "new_parts.npz", **tris)


if __name__ == "__main__":
    new_parts() if sys.argv[1] == "new" else register(sys.argv[1])
