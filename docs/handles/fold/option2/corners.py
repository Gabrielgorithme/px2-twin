"""HANDLE-DESIGN-2: inside corners of the finished milled bodies, read from the export (option2.glb) -> numbers.json, "inside_corners".

A corner counts as sharp where two flat or curved faces meet hollow with more than 25 degrees between them (a round is drawn in
steps of 13 to 20 degrees). "upright": the edge runs along the cutter that makes the outline (y), so the cutter's radius has to be in it.
"floor": any other hollow edge; a cutter with a corner radius or a flat end leaves it, listed with its place.
Also the radii of all hollow upright rounds (and holes), read from the exact faces of option2_down.step. Exit code 1 when a sharp upright corner is found.
Run after solids.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/corners.py [other.glb]
"""
import json
import sys

import gmsh
import numpy as np
import trimesh

from shape import DV, HERE, NV, P
from solids import PARTS

SHARP, LONG = 25.0, 0.3
MILLED = ("base and hub", "bone left", "bone right", "core", "wood left", "wood right", "bolt", "pad left", "pad right")


def mesh(sc, n):
    T, g = sc.graph[n]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=4)
    m.update_faces(m.nondegenerate_faces())
    return m


def runs(m, pick):
    """Edges joined end to end -> [(length, box in r, off, y, x, z, largest angle)]."""
    e = m.face_adjacency_edges[pick]
    ang = np.degrees(m.face_adjacency_angles[pick])
    lab = trimesh.graph.connected_component_labels(e, node_count=len(m.vertices)) if len(e) else np.array([])
    out = []
    for k in np.unique(lab[e[:, 0]]) if len(e) else []:
        s = lab[e[:, 0]] == k
        X = m.vertices[np.unique(e[s])]
        L = float(np.linalg.norm(m.vertices[e[s][:, 0]] - m.vertices[e[s][:, 1]], axis=1).sum())
        if L < LONG:
            continue
        q = X[:, [0, 2]] - P
        rng = lambda v: [round(float(v.min()), 1), round(float(v.max()), 1)]
        out.append({"length": round(L, 1), "angle": round(float(ang[s].max())), "r": rng(q @ DV), "off": rng(q @ NV), "y": rng(X[:, 1]), "x": rng(X[:, 0]), "z": rng(X[:, 2])})
    return sorted(out, key=lambda c: -c["length"])


def corners(m):
    e, a = m.face_adjacency_edges, np.degrees(m.face_adjacency_angles)
    d = m.vertices[e[:, 1]] - m.vertices[e[:, 0]]
    ln = np.linalg.norm(d, axis=1)
    hollow = ~m.face_adjacency_convex & (ln > 1e-3)
    up = np.abs(d[:, 1]) > 0.999 * ln
    return {"upright_sharp": runs(m, hollow & up & (a > SHARP)), "floor_sharp": runs(m, hollow & ~up & (a > SHARP))}


def radii(step):
    """Radius of every cylinder face along y that is hollow (its axis side is air), per part, smallest first."""
    out = {}
    gmsh.initialize(interruptible=False)
    try:
        gmsh.option.setNumber("General.Verbosity", 0)
        gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        names = [n for n in PARTS if not n.startswith("mark")]         # the STEP holds them in this order, without names
        assert len(names) == len(gmsh.model.getEntities(3))
        for n, (_, v) in zip(names, gmsh.model.getEntities(3)):
            if n not in MILLED:
                continue
            q = set()
            for _, f in gmsh.model.getBoundary([(3, v)], oriented=False):
                if gmsh.model.getType(2, f) != "Cylinder":
                    continue
                lo, hi = gmsh.model.getParametrizationBounds(2, f)
                uv = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]
                k1, k2, d1, d2 = gmsh.model.getPrincipalCurvatures(f, uv)
                k, along = (k1[0], d2) if abs(k1[0]) > abs(k2[0]) else (k2[0], d1)
                if abs(along[1]) < 0.999:
                    continue
                x, nn, R = np.array(gmsh.model.getValue(2, f, uv)), np.array(gmsh.model.getNormal(f, uv)), 1 / abs(k)
                e = min(0.05, R / 4)                       # two points beside the face; the one nearer to the axis is air on a hollow one
                du = np.array(gmsh.model.getValue(2, f, [lo[0] + (hi[0] - lo[0]) * 0.4, uv[1]])) - x
                side = 1 if nn @ du > 0 else -1            # the arc bends towards its axis
                if not gmsh.model.isInside(3, v, (x + nn * side * e).tolist()):
                    q.add(round(float(R), 1))
            if q:                                              # the right-hand mirror twins lose their cylinder faces in the export: same as the left ones
                out[n] = sorted(q)
    finally:
        gmsh.finalize()
    return out


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else HERE / "option2.glb"
    sc = trimesh.load(f)
    R = {n: corners(mesh(sc, n)) for n in MILLED}
    for n, q in radii(HERE / "option2_down.step").items() if len(sys.argv) == 1 else ():
        R[n]["hollow_upright_radii_mm"] = q
    for n, q in R.items():
        print(n, "| hollow upright radii", q.get("hollow_upright_radii_mm"))
        for k in ("upright_sharp", "floor_sharp"):
            for c in q[k]:
                print("   ", k, json.dumps(c))
    bad = sum(len(q["upright_sharp"]) for q in R.values())
    print("sharp upright inside corners:", bad)
    if len(sys.argv) == 1:
        g = HERE / "numbers.json"
        d = json.loads(g.read_text(encoding="utf-8"))
        d["inside_corners"] = R
        g.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    sys.exit(bool(bad))
