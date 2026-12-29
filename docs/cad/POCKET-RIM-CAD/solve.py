"""POCKET-RIM-CAD step 3: MidPlateV2's thin web beside the moved edge, before and after, 100 N down on the strip (PLATE-CAD's / MID-WEB's two cases, same holds).
The plate is linear, so u after = u before (PLATE-CAD: 0.839 at 9 in 10, 0.05 play) x the ratio of the two solves.
    python docs/cad/POCKET-RIM-CAD/solve.py 142 140 142:0.7 140:0.7     -> fe.json (simulated)"""
import json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; REPO = H.parents[2]; sys.path[:0] = [str(REPO)]
from docs.dryfire.mid_web import web as W
from tools import fe
X0 = 235.88673
def step(n):
    """part frame -> frame B: x = y - X0, y = 7.5 - z, z = -x (PLATE-CAD strength.py), as rotation and shift, no mirror"""
    import gmsh
    out = REPO / f"scratch/rim_{n}.step"; R = np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float); assert abs(np.linalg.det(R) - 1) < 1e-9
    gmsh.initialize(interruptible=False); gmsh.option.setNumber("General.Terminal", 0); o = gmsh.model.occ
    v = [q for q in o.importShapes(f"C:/PX2work/sw_jobs/POCKET-RIM-CAD/r1/midL_{n}.step", highestDimOnly=True) if q[0] == 3]
    a = np.arccos((np.trace(R) - 1) / 2); w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(a))
    o.rotate(v, 0, 0, 0, *w.tolist(), float(a)); o.translate(v, -X0, 7.5, 0); o.synchronize()
    print(n, "volume", round(o.getMass(*v[0]), 3), "box", [round(q, 3) for q in o.getBoundingBox(*v[0])], flush=True); gmsh.write(str(out)); gmsh.finalize(); return out
def spot(X, v, m):
    i = np.flatnonzero(m)[v[m].argmax()]; return dict(MPa=round(float(v[i]), 1), at_B=X[i].round(2).tolist())
for a in sys.argv[1:]:
    n, k = (a.split(":") + ["1"])[:2]; k = float(k); st = step(n)
    for load, c in W.cases("new", k).items():
        if load == "rear": continue
        c = dict(c, geometry={"step": st.relative_to(REPO).as_posix()}, name=f"rim_{n}_{load}_{round(k * 100)}")
        c["fields"] = c["fields"] + [f"{0.3 * k}+0.25*Max(0, Sqrt((x-6)^2+(z-12)^2)-3.5)"]
        r = fe.solve(c, where="winder", quiet=True); f = r.fields(); X, v = np.asarray(f["nodes"]), np.asarray(f["vm"])
        near = (X[:, 0] > -16) & (X[:, 0] < 7.6) & (X[:, 2] > 8)
        cor = np.hypot(X[:, 0] - 4.83, X[:, 2] - 10.07) < 1.25; rim = (X[:, 0] > 5.0) & (X[:, 0] < 7.6) & (X[:, 2] > 10.9) & (X[:, 2] < 17.5)
        row = dict(key=r["key"], nodes=len(X), web=spot(X, v, near & ~cor & ~rim), notch_corner=spot(X, v, cor), moved_edge=spot(X, v, rim))
        p = H / "fe.json"; db = json.loads(p.read_text()) if p.exists() else dict(task="POCKET-RIM-CAD", label="simulated, 100 N still on one plate, elastic; von Mises MPa; nose 142 = before (Nose_X 14.2), 140 = after (14.0)", rows={})
        db["rows"][f"nose {n} | {load} | mesh {k:g}"] = row; p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n"); print(a, load, json.dumps(row), flush=True)
