"""POCKET-RIM-CAD: every place where the folding carriage comes near an inner plate, from STEP files (simulated, meshes 0.2 mm).
    python gap_map.py <nose, mm x 10> ...     -> gap_map.json
Both ways: carriage points to the plate and plate points to the carriage. Near places are grouped by the two faces that meet (a face of one, a face of the
other); each group keeps its smallest gap and pose. The left plate is the shape its cutter leaves (r 0.75 in the lane corner). Exact readings: gaps_*.json."""
import json, math, sys
from pathlib import Path
import gmsh, numpy as np, trimesh
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; W = Path("C:/PX2work/sw_jobs/POCKET-RIM-CAD/r1"); PL = json.loads((W / "places.json").read_text()); S = "A. Slider-1/"
def tess(step, T, fine):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.occ.importShapes(str(step)); gmsh.model.occ.synchronize()
    T = np.array(T); M = T[:9].reshape(3, 3); t = T[9:12] * 1e3
    f = gmsh.model.mesh.field.add("MathEval")      # fine only near the notch (frame B x -26 to 14)
    # part point p -> p @ M + t
    X = "((%.9f)*x+(%.9f)*y+(%.9f)*z+(%.9f))" % (*M[:, 0], t[0]); Z = "((%.9f)*x+(%.9f)*y+(%.9f)*z+(%.9f))" % (*M[:, 2], t[2])
    gmsh.model.mesh.field.setString(f, "F", f"{fine}+0.25*(Max(0,0-26-{X})+Max(0,{X}-14)+Max(0,0-12-{Z})+Max(0,{Z}-25))")
    gmsh.model.mesh.field.setAsBackgroundMesh(f)
    for k, v in (("MeshSizeExtendFromBoundary", 0), ("MeshSizeFromCurvature", 0), ("MeshSizeMax", 4)): gmsh.option.setNumber("Mesh." + k, v)
    gmsh.model.mesh.generate(2)
    tag, P, _ = gmsh.model.mesh.getNodes(); ix = np.zeros(int(tag.max()) + 1, int); ix[tag.astype(int)] = np.arange(len(tag)); P = P.reshape(-1, 3) @ M + t; F, G = [], []
    for _, s in gmsh.model.getEntities(2):
        for a, b in zip(*[gmsh.model.mesh.getElements(2, s)[i] for i in (0, 2)]):
            if a == 2: F.append(ix[b.astype(int)].reshape(-1, 3)); G += [s] * len(F[-1])
    kinds = {s: gmsh.model.getType(2, s) for _, s in gmsh.model.getEntities(2)}; gmsh.finalize()
    return trimesh.Trimesh(P, np.vstack(F), process=False), np.array(G), kinds
PITCH, PHI0 = 22.8254, 104.0001
def at(fx, fz): rx = fx - math.sqrt(PITCH**2 - (fz - 6)**2); return rx, math.atan2(fz - 6, fx - rx)
arc = lambda p: at(-15.2097 + 17 * math.sin(math.radians(p)), 17 * math.cos(math.radians(p)))
r0, a0 = arc(PHI0)
def pose(X, p, back=False):
    rx, a = arc(p); c, s = math.cos(a - a0), math.sin(a - a0)
    if back: x, z = X[:, 0] - rx, X[:, 2] - 6; return np.stack([r0 + x * c + z * s, X[:, 1], 6 - x * s + z * c], -1)
    x, z = X[:, 0] - r0, X[:, 2] - 6; return np.stack([rx + x * c - z * s, X[:, 1], 6 + x * s + z * c], -1)
FOLD = [*range(0, 60, 5), *range(60, 100, 2), *range(100, 104), 103.5, PHI0, 104.1]
def near(car, mid, dy, sg):
    (C, gc, kc), (M, gm, km) = car, mid; out = {}; tree = (cKDTree(M.vertices), cKDTree(C.vertices))
    LIM = .149 if dy else .20      # pushed, the flat lane itself runs at its designed 0.15
    for p in FOLD:
        for way in (0, 1):
            if way == 0: V = pose(C.vertices, p) + [0, dy, 0]; T, gt = M, gm
            else: V = pose(M.vertices - [0, dy, 0], p, True); T, gt = C, gc
            lo, hi = T.bounds; k = np.flatnonzero(np.all((V > lo - .4) & (V < hi + .4), 1))
            k = k[tree[way].query(V[k], distance_upper_bound=LIM + .16)[0] < 9]      # points of the other mesh are 0.2 apart at most
            if not len(k): continue
            q, d, t = trimesh.proximity.closest_point(T, V[k])
            for i in np.flatnonzero(d < LIM):
                w = (V[k[i]] - [0, dy, 0]) if way == 0 else M.vertices[k[i]]; b = q[i] if way == 0 else M.vertices[k[i]]
                b = np.round(b, 2); key = (way, int(gt[t[i]]), *(np.round(b[[0, 2]] / 2.5).astype(int)), round(float(b[1]) * 4) / 4)
                if key not in out or d[i] < out[key][0]: out[key] = (float(d[i]), round(p, 1), b.tolist())
    # one row per place on the plate (3 mm)
    rows = []
    for d, p, b in sorted(out.values()):
        if all(np.linalg.norm(np.array(b) - r[2]) > 3 for r in rows): rows.append((round(d, 3), p, b))
    return rows
if __name__ == "__main__":
    f = H / "gap_map.json"; R = json.loads(f.read_text()) if f.exists() else {"label": "simulated (CAD solids as STEP, meshes 0.2 mm), mm; every place under 0.20 (centred) or 0.149 (pushed), 3 mm apart; at = point on the inner plate, frame B", "rows": {}}
    cars = {"right": tess(W / "PlateSliderV3_M.step", PL[S + "PlateSliderV3_M-2"]["T"], .2),
            "left": tess(H.parent / "CARRIAGE-TOOTH-CAD/PlateSliderV3_drawn_cut0p75.step", PL[S + "PlateSliderV3-4"]["T"], .2)}
    for n in sys.argv[1:]:
        mids = {"right": tess(W / f"midM_{n}.step", PL[S + "MirrorSliderBody_MidPlateV2-2"]["T"], .2), "left": tess(W / f"midL_{n}.step", PL[S + "SliderBody_MidPlateV2-1"]["T"], .2)}
        for side in cars:
            print(side, "bounds", cars[side][0].bounds.round(2).tolist(), mids[side][0].bounds.round(2).tolist(), len(cars[side][0].vertices), flush=True)
            for dy in (0., .1, -.1):
                r = near(cars[side], mids[side], dy, 0); R["rows"][f"nose {int(n) / 10} | {side} | pushed {dy:+.2f}"] = [dict(mm=a, fold=p, at=b) for a, p, b in r]
                print(n, side, dy, r, flush=True)
    f.write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
