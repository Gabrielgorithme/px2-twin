"""The saved parts against the solved STEPs of OTHER-EDGES: python docs/cad/OTHER-EDGES-CAD/compare.py <folder of the saved STEPs> [out.json]
What is in one and not in the other (boolean), and how far the saved part's surface points lie from the solved shape and back. On the trigger halves the tip and the
two holes that BOW-EDITS-CAD and SMALL-EDITS-CAD changed after those STEPs were cut are listed apart."""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
SOFT = HERE.parent / "OTHER-EDGES"
# trigger, part x y: where today's part differs from the STEP for reasons older than this task
ZONE = {"tip and lower M3 screw (BOW-EDITS-CAD)": lambda p: p[1] > 31.5,
        "release block pin hole 1.0 -> 1.1 (SMALL-EDITS-CAD)": lambda p: np.hypot(p[0] - 17.62, p[1] - 7.33) < 0.6}


def pieces(a, b):
    """solids of a that are not in b: [(volume, box)]"""
    o = gmsh.model.occ
    gmsh.clear()
    A = [d for d in o.importShapes(str(a)) if d[0] == 3]
    B = [d for d in o.importShapes(str(b)) if d[0] == 3]
    va, vb = (sum(o.getMass(*d) for d in s) for s in (A, B))
    out, _ = o.cut(A, B)
    o.synchronize()
    return (va, vb), sorted(((round(o.getMass(*d), 5), [round(v, 3) for v in o.getBoundingBox(*d)]) for d in out if d[0] == 3), key=lambda r: -r[0])


def cloud(f, h):
    gmsh.clear()
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    for k, v in (("MeshSizeMax", h), ("MeshSizeMin", h / 4), ("MeshSizeFromCurvature", 0), ("MeshSizeExtendFromBoundary", 0)):
        gmsh.option.setNumber("Mesh." + k, v)
    gmsh.model.mesh.generate(2)
    return gmsh.model.mesh.getNodes()[1].reshape(-1, 3)


def off(P, f):
    """distance of the points P to the surface of the part f, exact (closest point on its faces)"""
    gmsh.clear()
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    best = np.full(len(P), np.inf)
    for _, s in gmsh.model.getEntities(2):
        b = np.array(gmsh.model.getBoundingBox(2, s))
        near = np.all((P > b[:3] - 0.6) & (P < b[3:] + 0.6), axis=1)
        if near.any():
            q = np.array(gmsh.model.getClosestPoint(2, s, P[near].ravel())[0]).reshape(-1, 3)
            inside = np.array([gmsh.model.isInside(2, s, x) for x in q]) > 0
            d = np.where(inside, np.linalg.norm(q - P[near], axis=1), np.inf)
            best[near] = np.minimum(best[near], d)
    edge = []
    for _, c in gmsh.model.getEntities(1):
        lo, hi = gmsh.model.getParametrizationBounds(1, c)
        edge.append(np.array(gmsh.model.getValue(1, c, np.linspace(lo[0], hi[0], 400))).reshape(-1, 3))
    return np.minimum(best, cKDTree(np.vstack(edge)).query(P)[0])


if __name__ == "__main__":
    new, res = Path(sys.argv[1]), {}
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    for part in ("PlateSliderV3", "PlateSliderV3_M", "FrontSpacer", "TriggerLeft", "TriggerRight"):
        a, b = new / f"{part}.step", SOFT / f"{part}_soft.step"
        r = res[part] = {}
        r["volume_mm3"], r["more_than_solved"] = pieces(a, b)
        _, r["less_than_solved"] = pieces(b, a)
        for key, P, f in (("saved_to_solved", cloud(a, 0.4), b), ("solved_to_saved", cloud(b, 0.4), a)):
            d = off(P, f)
            z = np.zeros(len(P), int)
            if part.startswith("Trigger"):
                z = np.array([1 if any(g(p) for g in ZONE.values()) else 0 for p in P])
            i = np.where(z == 0)[0][d[z == 0].argmax()]
            top = np.where((z == 0) & (d > 0.02))[0]
            r[key] = {"points": int(len(P)), "max_mm": round(float(d[i]), 4), "at": P[i].round(2).tolist(), "over_0.02": P[top][:12].round(2).tolist(), "n_over": int(len(top)),
                      "left_out_zone_max_mm": round(float(d[z == 1].max()), 3) if (z == 1).any() else None}
        print(part, json.dumps(r), flush=True)
    gmsh.finalize()
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n", newline="\n")
