"""TENS-TOPO-SETUP: the STEP files read back: do they leave his bar and the keep bodies alone, do they keep their distance from every part over the cycle, and how far may the bar grow.

    python -m docs.tens_topo.check       -> check.json"""
from __future__ import annotations

import json
from argparse import Namespace

import gmsh
import numpy as np
import trimesh
from scipy.spatial import cKDTree

from docs.tens_topo import build as B
from docs.tens_topo import room as R


def surface(name, h=1.5):
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(B.STEP / f"{name}.step"))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(t.max()) + 1, int)
        ix[t] = np.arange(len(t))
        m = trimesh.Trimesh(x.reshape(-1, 3), ix[gmsh.model.mesh.getElementsByType(2)[1]].reshape(-1, 3))
    finally:
        gmsh.finalize()
    m.merge_vertices(digits_vertex=5)
    if m.volume < 0:
        m.invert()
    assert m.is_volume, name
    return m


def signed(m, x):
    """Distance of points to a closed surface, negative inside (VTK: trimesh needs minutes for this)."""
    import pyvista as pv
    return np.asarray(pv.PolyData(np.asarray(x, float)).compute_implicit_distance(pv.wrap(m))["implicit_distance"])


def parts_near():
    """Points on every neighbour, about 0.6 mm apart, at every pose: (name, moving, points), moving ones thinned to one in 0.3 mm."""
    from tools import twin_motion_check as tm
    from tools.fe.twin import part_mesh
    P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
    pm, _ = tm._mesh_files(R.SET)
    names = [p["node"] for p in json.loads((B.G.REPO / f"data/meshes/{R.SET}/parts.json").read_text(encoding="utf-8"))["parts"]]
    lo, hi = np.array([B.X0, -B.YB, B.ZB]) - 2, np.array([B.X1, B.YB, B.ZT]) + 2
    near = lambda x: x[((x > lo) & (x < hi)).all(1)]  # noqa: E731
    thin = lambda x: x[np.unique((x / 0.3).round().astype(int), axis=0, return_index=True)[1]] if len(x) else x  # noqa: E731
    rider = {n: pid for pid, p in pm["parts"].items() for n in p["nodes"]}
    mv, rng = {}, 0
    for n in names:
        if n.startswith(R.OWN + R.SCREWS) or "String" in n or "Bolt_B" in n:
            continue
        m = part_mesh(n, R.SET)
        x = np.vstack([m.vertices, trimesh.sample.sample_surface(m, int(min(6000, m.area / 0.4)), seed=rng)[0]])
        if n not in rider:
            if len(near(x)):
                yield n, False, near(x)
        else:
            mv.setdefault(rider[n], []).append((n, x))
    for pid, L in mv.items():
        p, out, last = pm["parts"][pid], {}, None
        for s in P["samples"]:
            poses, cad, ride = s.get("poses") or {}, p["cad_pose"], p.get("ride_with")
            pose = poses.get(pid)
            if pose is None and ride:
                pose, cad = poses.get(ride), pm["parts"][ride]["cad_pose"]
            if pose is None or (key := json.dumps([np.round(pose["origin_B"], 2).tolist(), round(pose["angle_deg"], 2)])) == last:
                continue
            last = key
            for n, x in L:
                y = near(tm._place(pose, cad, x))
                if len(y):
                    out.setdefault(n, []).append(y)
        for n, y in out.items():
            yield n, True, thin(np.vstack(y))


def main():
    M = {p.stem: surface(p.stem) for p in sorted(B.STEP.glob("*.step"))}
    vol = lambda a, b: float(abs(a.intersection(b, engine="manifold").volume))  # noqa: E731
    nogo = {n: m for n, m in M.items() if n.startswith("nogo")}
    bar, keep = M["bar_today"], {n: m for n, m in M.items() if n.startswith("keep")}
    out = dict(label="computed from the STEP files read back; room: twin mesh set " + R.SET + ", its dry-fire cycle")
    out["today's bar outside the box, mm3"] = round(float(bar.volume - vol(bar, M["outer_box"])), 2)
    out["today's bar, box"] = bar.bounds.round(2).tolist()
    out["today's bar inside a no-go body, mm3"] = {n: round(vol(bar, m), 2) for n, m in nogo.items()}
    out["keep body inside a no-go body, mm3"] = {f"{k} / {n}": v for k, a in keep.items() for n, m in nogo.items() if (v := round(vol(a, m), 2)) > 0.01}
    # how deep today's bar goes into them: points of its own surface
    p = np.vstack([bar.vertices, trimesh.sample.sample_surface(bar, 20000, seed=0)[0]])
    deep = {}
    for n, m in nogo.items():
        q = p[((p > m.bounds[0]) & (p < m.bounds[1])).all(1)]
        if len(q):
            d = -signed(m, q)
            if d.max() > 0.02:
                deep[n] = [round(float(d.max()), 2), q[d.argmax()].round(1).tolist()]
    out["today's bar into them, mm at most, where"] = deep
    free = M["outer_box"]
    for m in nogo.values():
        free = free.difference(m, engine="manifold")
    big = max(free.split(only_watertight=True), key=lambda q: q.volume)
    out["room for the optimiser, mm3"] = dict(outer_box=round(M["outer_box"].volume), free=round(float(free.volume)), joined_to_the_keep_bodies=round(float(big.volume)), today=round(float(bar.volume)))
    gaps, posts = {}, trimesh.util.concatenate([M["keep_knob_left"], M["keep_knob_right"]])
    close = cKDTree(np.vstack([free.vertices, trimesh.sample.sample_surface(free, 60000, seed=0)[0]]))
    for n, mo, x in parts_near():
        x = x[close.query(x, distance_upper_bound=3.0)[0] < 3.0]   # the rest is further off than any gap asked for
        if not len(x):
            continue
        x = x[np.argsort(close.query(x)[0])[:2500]]             # exact distance for the nearest ones only
        d = signed(free, x)
        if not mo:                                               # the faces he mounts it on touch: not a gap
            k = np.minimum(signed(M["keep_mount"], x), signed(posts, x)) > 0.35
            d, x = d[k], x[k]
        if len(d) and d.min() < 3:
            gaps[n] = dict(moves=mo, least=round(float(d.min()), 2), at=x[d.argmin()].round(1).tolist())
    out["distance from the free room to each part, mm"] = dict(sorted(gaps.items(), key=lambda t: t[1]["least"]))
    grow, sec = [], R.level
    R.ZS = np.arange(9.53, 23, 1.0)                                # never through a mesh's own corners
    a, b = sec(bar.vertices, bar.faces), sec(big.vertices, big.faces)
    for z in b:
        g, t = b[z], a.get(z)
        g = g.intersection(R.box(-221.5, R.YM, B.X1 + 1, B.YB + 1))
        t = t.intersection(R.box(-221.5, R.YM, B.X1 + 1, B.YB + 1)) if t is not None else None
        row = dict(z=z, room_mm2=round(g.area), today_mm2=round(t.area) if t is not None else 0)
        arm = lambda q, y: q.intersection(R.box(-260, y - 0.05, -100, y + 0.05)).bounds  # noqa: E731
        for y in (18, 24, 30, 38.5):                             # along x at these widths: forward and back
            r, w = arm(g, y), arm(t, y) if t is not None else ()
            row[f"y {y}"] = dict(room=[round(r[0], 1), round(r[2], 1)] if len(r) and np.isfinite(r[0]) else None, today=[round(w[0], 1), round(w[2], 1)] if len(w) and np.isfinite(w[0]) else None)
        grow.append(row)
    out["room and today's bar, left hand, by height"] = grow
    (B.HERE / "check.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if "by height" not in k}, indent=0))
    for r in grow:
        print(r)


if __name__ == "__main__":
    main()
