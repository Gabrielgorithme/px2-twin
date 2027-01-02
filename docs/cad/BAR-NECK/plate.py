"""BAR-NECK: the middle plate's top edge redrawn to the bar's new neck (two sizes of its Sketch13 change), its gap to the bar and its strength again. Computed and simulated; his CAD is not touched.

    python docs/cad/BAR-NECK/plate.py draw       -> plate_neck.step, plate.json "gap" and "sketch"
    python docs/cad/BAR-NECK/plate.py solve      -> plate.json "strength": PLATE-BAR-FIT's own cases (strength.py there), the latched load on two meshes"""
import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO)]
OUT = HERE / "plate.json"
GAP, X0 = 0.3, -226.787                                          # the first round's centre as both of his sketches have it: 20.7 in the bar, 9.1 in the plate


def line(off, n=240):
    """Side view of the bar's underside, `off` below it, square to it: points from x -249 to -202, and the corners."""
    from docs.tens_topo.whole.neck import LINE
    a, r1, r2 = np.radians(LINE["a"]), LINE["r1"] + off, LINE["r2"] - off
    run = (LINE["top"] - LINE["flat"] - (LINE["r1"] + LINE["r2"]) * (1 - np.cos(a))) / np.sin(a)
    c1 = np.array([X0, LINE["flat"] + LINE["r1"]])
    p1 = c1 + r1 * np.array([np.sin(a), -np.cos(a)])
    p2 = p1 + run * np.array([np.cos(a), np.sin(a)])
    c2 = p2 + r2 * np.array([np.sin(a), -np.cos(a)])
    t = np.linspace(0, a, n)
    P = np.vstack([c1 + r1 * np.c_[np.sin(t), -np.cos(t)], np.linspace(p1, p2, n)[1:-1], c2 + r2 * np.c_[-np.sin(t[::-1]), np.cos(t[::-1])]])
    return P, dict(centre_1=c1, round_1=r1, ramp=(p1, p2), centre_2=c2, round_2=r2, end=c2 + [0, r2])


def draw():
    import gmsh
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    M = importlib.import_module("docs.cad.PLATE-BAR-FIT.strength").M
    v = o.importShapes(str(HERE.parent / "PLATE-BAR-FIT/plate_after.step"))
    o.affineTransform(v, M)
    _, k = line(GAP)
    q = lambda p: o.addPoint(float(p[0]), 5.5, float(p[1]))  # noqa: E731

    def region(z1, x0, x1):
        """Between the new edge and z1, x0 to x1."""
        a, b, c, d = q((x0, k["centre_1"][1] - k["round_1"])), q(k["centre_1"] - [0, k["round_1"]]), q(k["ramp"][0]), q(k["ramp"][1])
        e, f, g, h = q(k["end"]), q((x1, k["end"][1])), q((x1, z1)), q((x0, z1))
        L = [o.addLine(a, b), o.addCircleArc(b, q(k["centre_1"]), c), o.addLine(c, d), o.addCircleArc(d, q(k["centre_2"]), e), o.addLine(e, f), o.addLine(f, g), o.addLine(g, h), o.addLine(h, a)]
        return [w for w in o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(L)]))], 0, 2, 0) if w[0] == 3]
    was = o.getMass(*v[0])
    add = o.cut([(3, o.addBox(-226.9, 5.5, 13.1, 12.0, 2, 4.5))], region(30, -240, -205))[0]
    low = o.cut(add, v, removeTool=False)[0]                     # what the old edge lacks, above it only
    low = [w for w in low if o.getCenterOfMass(*w)[2] > 13.15 and abs(o.getCenterOfMass(*w)[0] + 216) > 1.05]
    v = o.fuse(v, low)[0] if low else v
    v = o.cut(v, region(19.0, -240, -203))[0]
    o.remove([w for w in o.getEntities(3) if w not in v], recursive=True)      # the piece of a screw hole left out of `low`: the file holds the plate alone
    o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    print("plate pieces", len(v), "mm3", round(was, 2), "->", round(o.getMass(*v[0]), 2), flush=True)
    assert len(v) == 1
    gmsh.write(str(HERE / "plate_neck.step"))
    (HERE / "plate_neck.step").write_bytes((HERE / "plate_neck.step").read_bytes().replace(b"\r\n", b"\n"))
    gmsh.clear()
    # gap: the bar's underside over the plate's 2 mm, both hands, against the edge's line
    from scipy.spatial import cKDTree

    from docs.tens_topo.build import HOLES
    from tools.seam_check import triangles
    gmsh.finalize()
    X = triangles(REPO / "docs/tens_topo/result/neck_frame_B.step")[0]
    edge, _ = line(GAP, 4000)
    edge = np.vstack([np.c_[np.linspace(-247, edge[0, 0], 4000), np.full(4000, edge[0, 1])], edge, np.c_[np.linspace(edge[-1, 0], -203, 4000), np.full(4000, edge[-1, 1])]])
    t, gap = cKDTree(edge), {}
    for n, s in (("left", 1), ("right", -1)):
        b = X[(s * X[:, 1] > 5.5) & (s * X[:, 1] < 7.5) & (X[:, 0] > -246) & (X[:, 0] < -204) & (X[:, 2] < 18.6)]
        b = b[np.hypot(b[:, 0] + 226.387, b[:, 2] - 17.668) > 2.2]
        b = b[(b[:, 2] < np.interp(b[:, 0], edge[:, 0], edge[:, 1]) + 1.0)]
        low = {}
        for q in b:                                              # the underside only: the lowest point on each 0.25 mm square, not the walls of holes and window above it
            i = tuple(np.round(q[:2] / 0.25).astype(int))
            low[i] = q if i not in low or q[2] < low[i][2] else low[i]
        b = np.array(list(low.values()))
        b = b[np.min([np.hypot(*(b[:, :2] - c).T) - r for c, r in HOLES.values()], 0) > 0.4]
        d = t.query(b[:, [0, 2]])[0]
        gap[n] = {"least": round(float(d.min()), 3), "most, x -246 to -212": round(float(d[b[:, 0] < -212].max()), 3), "most at": b[b[:, 0] < -212][d[b[:, 0] < -212].argmax()].round(2).tolist(), "at": b[d.argmin()].round(2).tolist(), "points": len(b)}
    save("gap", {"_label": "computed from the STEP files, mm", **gap})
    f = lambda p: np.round(np.asarray(p, float), 3).tolist()  # noqa: E731
    save("sketch", {"_": "Sketch13 of SliderBody_MidPlateV2: every size it has; only Bar_Ramp_A and Bar_Crown_R change", "Gap": 0.3, "Bar_Flat_H": 13.5, "Bar_Top_H": 17.9, "Bar_Round_R": 3.5, "Bar_Round_Y": 9.1, "Bar_Ramp_A": [140.5, 138.0], "Bar_Crown_R": [4.5, 12.0],
                    "plate's edge, frame B x z": {i: f(w) if np.ndim(w) else round(float(w), 3) for i, w in k.items()}})


def save(key, v):
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    d[key] = v
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(key, json.dumps(v), flush=True)


def frame_b(gmsh, step=""):
    gmsh.model.occ.importShapes(str(HERE / step))
    gmsh.model.occ.synchronize()


def one(kind):
    S = importlib.import_module("docs.cad.PLATE-BAR-FIT.strength")
    from tools import fe
    c = S.case(kind, "after")
    fine = "fine" in kind
    c["name"] = f"barneck_plate_{kind.replace(' ', '_')}"
    c["geometry"] = {"py": "docs.cad.BAR-NECK.plate:frame_b", "cache_tag": "n2", "args": {"step": "plate_neck.step"}}
    c["refine"] += [dict(at=[x, 6.5, z], r=2.5, h=0.24 if fine else 0.35) for x, z in ((-225.5, 13.5), (-223.9, 14.5), (-221.0, 16.5), (-218.5, 17.3), (-216.0, 17.6))]
    return S.post(fe.solve(c, quiet=True))


def solve():
    out = {"_label": "simulated, one density, latched also on a finer mesh; loads, holds and limit: docs/cad/PLATE-BAR-FIT/strength.py"}
    K = ["latched", "latched fine", "lever", "carriage"]
    for i in range(0, len(K), 2):
        ps = [subprocess.Popen([sys.executable, __file__, "one", k], stdout=subprocess.PIPE, text=True, cwd=REPO) for k in K[i:i + 2]]
        for k, p in zip(K[i:i + 2], ps):
            o = p.communicate()[0]
            assert p.returncode == 0, k
            out[k] = json.loads(o.strip().splitlines()[-1])
    save("strength", out)


if __name__ == "__main__":
    print(json.dumps(one(sys.argv[2]))) if sys.argv[1] == "one" else {"draw": draw, "solve": solve}[sys.argv[1]]()
