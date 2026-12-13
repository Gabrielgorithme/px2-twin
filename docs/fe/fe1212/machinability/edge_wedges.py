"""FE-1212 session 13: knife-edge finder on a STEP (machinability table).

For every model edge inside a box (part coordinates, mm), samples points along the edge and, at each, a ring of
radius RHO in the plane normal to the edge; the fraction of ring points inside the solid x 360 deg is the material
wedge angle there (90 = square convex edge, 270 = square inside corner, ~180 = smooth). Reports edges whose smallest
wedge is under WMIN deg (knife edges) or over 360 - WMIN (slot-like inside corners), and edges shorter than LMIN.

Usage: python docs/fe/fe1212/machinability/edge_wedges.py <step> <out.json> [xmin xmax ymin ymax zmin zmax]
"""
import json
import math
import sys
import time

import gmsh
import numpy as np

RHO = 0.03
WMIN = 30.0
LMIN = 0.3
NS = 9
NR = 48


def main():
    step, out = sys.argv[1], sys.argv[2]
    box = [float(v) for v in sys.argv[3:9]] if len(sys.argv) >= 9 else [-9, 6, 5, 19, -1.2, 1.4]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(step)
    gmsh.model.occ.synchronize()
    vols = gmsh.model.getEntities(3)
    vtag = vols[0][1]
    rows = []
    t0 = time.time()
    for _, et in gmsh.model.getEntities(1):
        bb = gmsh.model.getBoundingBox(1, et)
        if bb[3] < box[0] or bb[0] > box[1] or bb[4] < box[2] or bb[1] > box[3] or bb[5] < box[4] or bb[2] > box[5]:
            continue
        lo, hi = gmsh.model.getParametrizationBounds(1, et)
        ts = np.linspace(lo[0], hi[0], NS + 2)[1:-1]
        pts = np.array(gmsh.model.getValue(1, et, list(np.linspace(lo[0], hi[0], 41)))).reshape(-1, 3)
        length = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
        wmin, wmax, at_min, at_max = 999.0, -1.0, None, None
        for t in ts:
            p = np.array(gmsh.model.getValue(1, et, [t]))
            d = np.array(gmsh.model.getDerivative(1, et, [t]))
            if np.linalg.norm(d) < 1e-12:
                continue
            d = d / np.linalg.norm(d)
            a = np.cross(d, [0, 0, 1]) if abs(d[2]) < 0.9 else np.cross(d, [1, 0, 0])
            a /= np.linalg.norm(a)
            b = np.cross(d, a)
            ring = [p + RHO * (math.cos(k * 2 * math.pi / NR) * a + math.sin(k * 2 * math.pi / NR) * b)
                    for k in range(NR)]
            ins = gmsh.model.isInside(3, vtag, list(np.array(ring).ravel()))
            w = 360.0 * ins / NR
            if w < wmin:
                wmin, at_min = w, p
            if w > wmax:
                wmax, at_max = w, p
        rows.append(dict(edge=et, length_mm=round(length, 4), wedge_min_deg=round(wmin, 1),
                         at_min=[round(float(v), 3) for v in at_min] if at_min is not None else None,
                         wedge_max_deg=round(wmax, 1),
                         at_max=[round(float(v), 3) for v in at_max] if at_max is not None else None))
        print("edge", et, "wmin", round(wmin, 1), "wmax", round(wmax, 1), "t", round(time.time() - t0, 1), flush=True)
    gmsh.finalize()
    flag = [r for r in rows if r["wedge_min_deg"] < WMIN or r["wedge_max_deg"] > 360 - WMIN or r["length_mm"] < LMIN]
    res = dict(step=step, box=box, rho_mm=RHO, n_edges=len(rows), flagged=sorted(flag, key=lambda r: r["wedge_min_deg"]),
               label="geometry check of the CAD (STEP), not a simulation")
    json.dump(res, open(out, "w", newline="\n"), indent=1)
    for r in res["flagged"]:
        print(r)
    print("edges checked", len(rows), "flagged", len(flag))


if __name__ == "__main__":
    main()
