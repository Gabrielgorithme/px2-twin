"""TENSIONER-SLOT-NOSE: room round the nose. The metal the new nose adds (surface points of the new STEP that lie outside the
old part) against
- every part of the twin's mesh set at rest (px2_2026-12-21, drawn cocked), and
- every moving part and cable of the twin's own dry-fire cycle (draw, rear stop, forward, latch, stow = lever folded, trigger,
  launch, ring-down: 241+ samples), posed as the viewer poses them (tools/twin_motion_check).
The knob slides inside the slot, which is unchanged; its parts are measured at (b) and moved over the slot's 7.158 + 5 mm.

    python -m docs.tens_resolve.slot_nose.clearance <old.step> <new.step>   -> clearance.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
KNOB = ("CableKnob#", "M6x16 Countersunk#", "M6 Washer#", "M6 Nut#")
R_CABLE = 1.5       # CAD cable: z 18.5-21.5 over the wing, centre z 20


def surface(step, h=0.6):
    import gmsh
    import trimesh
    from docs.tens_resolve.geom import AFFINE
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        o = gmsh.model.occ
        e = o.importShapes(str(step))
        o.affineTransform(e, AFFINE)
        o.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(t.max()) + 1, int)
        ix[t] = np.arange(len(t))
        tri = ix[gmsh.model.mesh.getElementsByType(2)[1]].reshape(-1, 3)
        return trimesh.Trimesh(x.reshape(-1, 3), tri)
    finally:
        gmsh.finalize()


def dist(m, P, cut=1e9):
    import trimesh
    lo, hi = m.bounds
    near = np.linalg.norm(np.maximum(0, np.maximum(lo - P, P - hi)), axis=1)
    k = np.flatnonzero(near < cut)
    if not len(k):
        return np.inf, None
    d = trimesh.proximity.closest_point(m, P[k])[1]
    i = int(np.argmin(d))
    return float(d[i]), P[k][i]


def seg_dist(L, P):
    a, b = L[:-1], L[1:]
    ab = b - a
    t = np.clip(np.einsum("pij,ij->pi", P[:, None] - a, ab) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)
    d = np.linalg.norm(P[:, None] - a - t[..., None] * ab, axis=2)
    return float(d.min()), P[int(np.argmin(d.min(1)))]


def main(old, new, mesh_set=None, thin=1.0, h=0.6, near=None, out=None):
    """mesh_set: None is the part list of px2_2026-12-21 on the design build's own meshes. h: the STEPs' surface mesh; thin: point spacing kept.
    near=(box low, box high): the old part's own surface there instead of the added metal. out: a dict is returned, nothing written."""
    from argparse import Namespace

    import trimesh
    from tools import twin_motion_check as tm
    from tools.fe.twin import part_mesh
    a, b = surface(old, h), surface(new, h)
    d = trimesh.proximity.closest_point(a, b.vertices)[1]
    x = b.vertices[d > 0.05]
    if near is not None:
        x = a.vertices[np.all((a.vertices >= near[0]) & (a.vertices <= near[1]), axis=1)]
    _, i = np.unique((x / thin).round().astype(int), axis=0, return_index=True)      # one point per `thin` mm
    x = x[np.sort(i)]
    if near is None:
        x = x[~a.contains(x)]
    print("added metal: points", len(x), "box", x.min(0).round(2), x.max(0).round(2), "furthest out", round(float(d.max()), 2))
    res = {"label": f"simulated (mesh distances, twin mesh set {mesh_set or 'px2_2026-12-21'} and the twin's dry-fire cycle)",
           "added_metal": dict(points=len(x), box_B=[x.min(0).round(2).tolist(), x.max(0).round(2).tolist()],
                               furthest_out_mm=round(float(d.max()), 2))}
    names = [p.get("node") or p.get("name") for p in json.loads((REPO / "data/meshes" / (mesh_set or "px2_2026-12-21") / "parts.json").read_text(encoding="utf-8"))["parts"]]
    mesh = {n: part_mesh(n, mesh_set) for n in names if not n.startswith("Tensioner")}
    rest = []
    for n, m in mesh.items():
        q, at = dist(m, x, 30.0)
        if np.isfinite(q):
            rest.append([n, round(q, 2), at.round(2).tolist()])
    res["at_rest"] = sorted(rest, key=lambda r: r[1])[:12]
    for r in res["at_rest"]:
        print("  rest", r)
    P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
    pm, _ = tm._mesh_files(None, "p2_pick")
    S, best, last = P["samples"], {}, {}
    for i, s in enumerate(S):
        tag = f"{s['phase']}.{s['segment']}"
        for pid, p in pm["parts"].items():
            ride = p.get("ride_with")
            pose = (s.get("poses") or {}).get(pid)
            cad = p["cad_pose"] if pose is not None else pm["parts"][ride]["cad_pose"] if ride else None
            pose = pose or ((s.get("poses") or {}).get(ride) if ride else None)
            if pose is None:
                continue
            key = json.dumps([pose["origin_B"], pose["angle_deg"]])
            if last.get(pid) == key:
                continue
            last[pid] = key
            y = tm._place(cad, pose, x)                    # the added metal seen from the part's CAD pose
            for n in p["nodes"]:
                if n in mesh and not n.startswith(KNOB):
                    q, at = dist(mesh[n], y, best.get(n, [40.0])[0])
                    if q < best.get(n, [40.0])[0]:
                        best[n] = [q, pid, i, tag]
        for k, sh in (s.get("shapes") or {}).items():
            if len(sh.get("points_B", [])) >= 2:
                q, at = seg_dist(np.asarray(sh["points_B"], float), x)
                q -= R_CABLE
                if q < best.get(k, [1e9])[0]:
                    best[k] = [q, "shape, radius 1.5 taken off", i, tag, at.round(2).tolist()]
    phases = []
    for s in S:
        t = f"{s['phase']}.{s['segment']}"
        if t not in phases:
            phases.append(t)
    res["cycle"] = dict(samples=len(S), stages=phases, moving_parts=len({p for p in last}),
                        closest=[[k, round(v[0], 2), *v[1:]] for k, v in sorted(best.items(), key=lambda t: t[1][0])[:14]])
    print(phases)
    for r in res["cycle"]["closest"]:
        print("  cycle", r)
    if out is not None:
        return res
    Path(__file__).with_name("clearance.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
