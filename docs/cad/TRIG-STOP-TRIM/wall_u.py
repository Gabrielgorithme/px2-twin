"""TRIG-STOP-TRIM: stress in the thin wall beside the stop-bolt window when a finger hauls the trigger against the
over-travel stop. Plane-stress FE of one half (thickness summed over three y layers), the check of the handoff's hand bound.

Load: 150 N at the groove. Index finger hook pull, men: 70.8 +- 27.2 N, n = 50 (DiDomenico & Nussbaum, Ergonomics 46(15),
2003, table 2, "90 deg distal pad pull"); 150 N is mean + 2.9 SD, and is TRIG-HW's own abuse load.
    python docs/cad/TRIG-STOP-TRIM/wall_u.py before edited   -> wall_u.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from shapely import affinity
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points, unary_union
from shapely.prepared import prep

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure as M  # noqa: E402

FINGER, ARM_F = 150.0, 32.16                            # N; mm, longest finger arm in the groove (lock 3, band +-3.0)
RE, S_FAT, BEARING = 460.0, 338.0, 250.0                # MPa, 0_rules_and_sources rows 24 and 9
E, NU = 71000.0, 0.33
LAYERS = ((1.5, 2.15), (2.6, 1.35), (4.0, 1.75))        # y of the cut, thickness it stands for (half is 5.25 thick)
P = np.array(M.T)


def mesh2d(poly, bolt, h):
    import gmsh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        g = gmsh.model.occ
        loops = []
        for ring in (poly.exterior, *poly.interiors):
            c = np.asarray(ring.coords)[:-1]
            pts = [g.addPoint(x, z, 0) for x, z in c]
            loops.append(g.addCurveLoop([g.addLine(a, b) for a, b in zip(pts, pts[1:] + pts[:1])]))
        g.addPlaneSurface(loops)
        g.synchronize()
        f = gmsh.model.mesh.field
        f.add("MathEval", 1)
        f.setString(1, "F", f"{h}+0.12*Max(0,Sqrt((x-({bolt.x}))^2+(y-({bolt.y}))^2)-4.5)")
        f.setAsBackgroundMesh(1)
        for o in ("MeshSizeExtendFromBoundary", "MeshSizeFromPoints"):
            gmsh.option.setNumber("Mesh." + o, 0)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 0.8)
        gmsh.model.mesh.generate(2)
        gmsh.model.mesh.setOrder(2)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        X = xyz.reshape(-1, 3)[:, :2]
        ix = np.zeros(int(tags.max()) + 1, int)
        ix[tags.astype(int)] = np.arange(len(tags))
        _, en = gmsh.model.mesh.getElementsByType(9)
        T = ix[en.astype(int).reshape(-1, 6)]
    finally:
        gmsh.finalize()
    used = np.unique(T)
    re = np.full(len(X), -1)
    re[used] = np.arange(len(used))
    return X[used], re[T]


def shape(X, T, L):
    l1, l2, l3 = L
    dN = np.array([[4*l1-1, 0, 1-4*l3, 4*l2, -4*l2, 4*(l3-l1)], [0, 4*l2-1, 1-4*l3, 4*l1, 4*(l3-l2), -4*l1]])
    J = np.einsum("ai,eij->eaj", dN, X[T])
    det = np.linalg.det(J)
    d = np.linalg.solve(J, np.broadcast_to(dN, (len(T), 2, 6)))
    B = np.zeros((len(T), 3, 12))
    B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = d[:, 0], d[:, 1], d[:, 1], d[:, 0]
    return B, det


def solve(tag, h, part="TriggerLeft", s=1):
    out = {}
    stop = json.loads((HERE / "measure.json").read_text(encoding="utf-8"))[tag][part]["stop_deg"]
    m = M.mesh_B(part, tag)
    secs = [(M.cut(m, s * y).buffer(0), t) for y, t in LAYERS]
    bolt0 = Point(M.cut(M.CC._mesh(M.SC, "SafetyStopBolt#1"), 3.0).centroid)
    bolt = M.turn(bolt0, -stop)                         # trigger held still, the bolt swings
    whole = unary_union([g for g, _ in secs]).buffer(0.004).buffer(-0.004)
    if whole.geom_type != "Polygon":
        whole = max(whole.geoms, key=lambda g: g.area)
    whole = whole.simplify(0.003)
    X, T = mesh2d(whole, bolt, h)
    cen = X[T[:, :3]].mean(1)
    t = np.zeros(len(T))
    for g, w in secs:
        q = prep(g)
        t += w * np.array([q.contains(Point(c)) for c in cen])
    t = np.maximum(t, 1e-3)
    D = E / (1 - NU**2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
    G = [(2/3, 1/6, 1/6), (1/6, 2/3, 1/6), (1/6, 1/6, 2/3)]
    K = sum(np.einsum("eia,ij,ejb,e->eab", B, D, B, np.abs(det) * t / 6) for B, det in (shape(X, T, L) for L in G))
    dof = np.stack([2 * T, 2 * T + 1], 2).reshape(len(T), 12)
    n = 2 * len(X)
    K = sp.csr_matrix((K.ravel(), (np.repeat(dof, 12, 1).ravel(), np.tile(dof, (1, 12)).ravel())), (n, n))
    # bolt force on this half (equal share), square to the arm from the pivot, spread as a cosine over the flank it meets
    b = np.array([bolt.x, bolt.y])
    arm = np.hypot(*(b - P))
    u = (b - P) / arm
    push = np.array([-u[1], u[0]])
    push = push if push[1] < 0 else -push               # towards the blade
    F = FINGER * ARM_F / arm / 2
    r = X - b
    R = np.hypot(*r.T)
    cosang = (r @ push) / np.maximum(R, 1e-9)
    on = np.array([whole.boundary.distance(Point(p)) < 2e-3 for p in X])
    load = np.where(on & (R < 2.12) & (cosang > 0.6))[0]
    w = cosang[load] - 0.55
    f = np.zeros(n)
    f[2 * load], f[2 * load + 1] = F * push[0] * w / w.sum(), F * push[1] * w / w.sum()
    # finger: groove patch 32.16 mm from the pivot, on the +x face (TRIG-CHK1's groove), carries the balancing force
    face = np.where(on & (np.abs(np.hypot(*(X - P).T) - ARM_F) < 1.5))[0]
    pt = np.array([bolt0.x, bolt0.y])
    face = face[X[face][:, 0] > X[face][:, 0].mean()]
    k = 1e7
    pen = sp.lil_matrix((n, n))
    d = (X[face].mean(0) - P)
    d = np.array([-d[1], d[0]]) / np.hypot(*d)
    for i in face:                                      # held along the finger direction only
        a = np.zeros(2); a[:] = d
        for p in (0, 1):
            for q in (0, 1):
                pen[2*i+p, 2*i+q] += k / len(face) * a[p] * a[q]
    hole = np.where(on & (np.hypot(*(X - P).T) < 3.0))[0]
    act = np.ones(len(hole), bool)
    for _ in range(15):                                 # pivot pin: pushes only
        K2 = pen.copy()
        for i, a in zip(hole, act):
            if a:
                v = (X[i] - P) / np.hypot(*(X[i] - P))
                for p in (0, 1):
                    for q in (0, 1):
                        K2[2*i+p, 2*i+q] += 1e6 * v[p] * v[q]
        U = spsolve((K + K2.tocsr() + sp.eye(n) * 1e-3).tocsc(), f)
        rad = np.einsum("ij,ij->i", U.reshape(-1, 2)[hole], (X[hole] - P) / np.hypot(*(X[hole] - P).T)[:, None])
        new = rad < 0                                   # wall moves onto the pin
        if (new == act).all():
            break
        act = new
    N = np.zeros((len(X), 3)); c = np.zeros(len(X))
    for j, L in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))):
        B, _ = shape(X, T, L)
        S = np.einsum("ij,ejk,ek->ei", D, B, U[dof])
        good = t > 1
        np.add.at(N, T[good, j], S[good]); np.add.at(c, T[good, j], 1)
    S = N / np.maximum(c, 1)[:, None]
    vm = np.sqrt(S[:, 0]**2 + S[:, 1]**2 - S[:, 0]*S[:, 1] + 3 * S[:, 2]**2)
    # thinnest wall: between the window and the outer edge, full-depth section
    win = M.window(secs[1][0], bolt0)
    outer = LineString(secs[1][0].exterior.coords)
    a, o = nearest_points(LineString(win.exterior.coords), outer)
    seg = LineString([a, o])
    wall = np.array([seg.distance(Point(x)) < 1.5 for x in X]) & (R > 2.0)
    flank = np.array([win.distance(Point(x)) < 0.3 for x in X])
    i = np.where(wall)[0][vm[wall].argmax()]
    j = np.where(flank)[0][vm[flank].argmax()]
    near = np.where(R < 6)[0]
    q = near[vm[near].argmax()]
    react = (U.reshape(-1, 2)[face] @ d).sum() * k / len(face)
    return {"stop_deg": stop, "wall_mm": round(seg.length, 3), "bolt_arm_mm": round(arm, 3), "bolt_N_both": round(2 * F, 1), "bolt_N_half": round(F, 1),
            "finger_back_N_both": round(2 * react, 1), "nodes": len(X), "h_mm": h, "loaded_nodes": len(load), "finger_nodes": len(face), "pin_nodes": int(act.sum()),
            "finger_at_B": X[face].mean(0).round(2).tolist(), "wall_vm_MPa": round(vm[i], 1), "wall_at_B": X[i].round(2).tolist(),
            "wall_ends_B": [np.round(a.coords[0], 2).tolist(), np.round(o.coords[0], 2).tolist()],
            "window_edge_vm_MPa": round(vm[j], 1), "window_edge_at_B": X[j].round(2).tolist(),
            "max_within_6mm_MPa": round(vm[q], 1), "max_at_B": X[q].round(2).tolist()}


if __name__ == "__main__":
    res = {}
    for tag in sys.argv[1:]:
        for h in (0.15,):
            res[f"{tag}_h{h}"] = solve(tag, h)
            print(tag, h, json.dumps(res[f"{tag}_h{h}"]), flush=True)
    (HERE / "wall_u.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
