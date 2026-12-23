"""PLATE-ROUNDS-CAD step 3: in-plane gaps at the round, on the SolidWorks exports (plate, liner, MidPlateV2), over the stow arc.

The lane runs 0.10 mm beside the liner's face, so a 3-D distance never shows the round's own room. Here each part is cut by
planes |y| = const (frame B): the liner layer |y| 7.5-8.0 and the MidPlateV2 layer 3.5-7.5, and the plate's outline is moved along
the carriage path of room.py (R17 stow arc) against the other part's outline. Measured on CAD.

    python docs/cad/PLATE-ROUNDS-CAD/room_saved.py <plate.step> <liner.step> <midplate.step> <out.json>
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "docs/fe/plate_corner_fillet"))
import room as Rm  # noqa: E402
import room2d as R2  # noqa: E402
R_LB = np.array([[0, 0, -1.0], [1, 0, 0], [0, -1, 0]])          # IgliCoating-7: part -> B (rows), PX2 Load 12-22
T_LB = np.array([-235.887, -7.5, 0.0])                       # MirrorSliderBody_MidPlateV2-2 sits the same way


def cuts(step, R, t, ys):
    """Exact sections |y| = const of a STEP solid, moved to frame B; curves sampled every 0.05 mm (2 deg on arcs)."""
    import gmsh
    out = {}
    for y in ys:
        gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); occ = gmsh.model.occ
        V = [v for v in occ.importShapes(str(step)) if v[0] == 3]
        M = R.T; a = math.acos((np.trace(M) - 1) / 2)
        ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * math.sin(a))
        occ.rotate(V, 0, 0, 0, *ax, a); occ.translate(V, *t)
        r = occ.addRectangle(-300, -40, 0, 330, 80); occ.rotate([(2, r)], 0, 0, 0, 1, 0, 0, math.pi / 2); occ.translate([(2, r)], 0, y, 0)
        S, _ = occ.intersect([(2, r)], V); occ.synchronize(); area = Polygon()
        for d, f in S:
            if d != 2: continue
            lines, ends = [], []
            for _, c in gmsh.model.getBoundary([(2, f)], oriented=False):
                lo, hi = [float(q[0]) for q in gmsh.model.getParametrizationBounds(1, abs(c))]
                n = 2 if gmsh.model.getType(1, abs(c)) == "Line" else max(24, int(gmsh.model.occ.getMass(1, abs(c)) / 0.05))
                P = np.array(gmsh.model.getValue(1, abs(c), list(np.linspace(lo, hi, n)))).reshape(-1, 3)[:, [0, 2]]
                for i in (0, -1):                          # snap curve ends that meet within 0.01 mm
                    e = next((e for e in ends if np.linalg.norm(e - P[i]) < 0.01), None)
                    if e is None: ends.append(P[i].copy())
                    else: P[i] = e
                lines.append(shapely.LineString(P))
            rings = sorted(shapely.ops.polygonize(shapely.unary_union(lines)), key=lambda q: -Polygon(q.exterior).area)
            q = Polygon(rings[0].exterior)
            for h in rings:
                if h is not rings[0]: q = q.difference(h) if rings[0].buffer(-1e-4).disjoint(h) else q
            assert abs(q.area - occ.getMass(2, f)) < 0.05, (step, y, q.area, occ.getMass(2, f))
            area = area.union(q)
        gmsh.finalize(); out[y] = area
    return out


def main(plate, liner, mid, out):
    sys.path.insert(0, str(HERE)); import recess_fe as F
    r0, ps = Rm.poses(); ps = [p for p in ps if p[0].startswith("stow arc")]
    win = shapely.box(2.0, 8.0, 9.0, 17.5)                      # the head's front corner region, stowed pose
    res = dict(task="PLATE-ROUNDS-CAD", label="measured on CAD exports", units="mm", inputs=[Path(p).name for p in (plate, liner, mid)], layers={})
    for name, src, ys in (("IgliCoating", liner, (-7.55, -7.75, -7.99)), ("MidPlateV2", mid, (-3.95, -5.5, -6.5, -7.0, -7.45))):
        AA, BB = cuts(plate, F.R_PB, F.T_PB, ys), cuts(src, R_LB, T_LB, ys)
        for y in ys:
            A, B = AA[y], BB[y].intersection(shapely.box(-50, -15, 20, 30)); E = B.boundary; shapely.prepare([B, E]); best = {}
            for region, a in (("round", A.intersection(win)), ("whole section", A)):
                q = shapely.segmentize(a, 0.05); C = shapely.get_coordinates(q); g = (9e9,)
                for lab, da, rp in ps:
                    W = shapely.points(R2.world(C, da, rp, r0)); d = shapely.distance(E, W); d = np.where(shapely.contains(B, W), -d, d)
                    i = d.argmin(); g = min(g, (float(d[i]), lab, [round(float(v), 2) for v in shapely.get_coordinates(W[i])[0]]))
                best[region] = dict(gap_mm=round(g[0], 3), pose=g[1], at_B_xz=g[2])
            res["layers"][f"{name} |y| {-y:g}"] = best; print(name, y, best, flush=True)
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
