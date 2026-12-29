"""HANDLE-EASY-CAD: each redrawn part against its planned solid, both ways, in the part's own frame. Runs outside SolidWorks: python compare.py [part ...] -> compare.json
CAD side: STEP of the saved file (step_out.py). Planned side: HANDLE-EASY-MILL's key and bow piece (key.step with HANDLE-MILL-PLAN's longer crank slot cut in), HANDLE-MILL-REST/PLAN's links. Both meshed with gmsh; a distance is from a spot on one surface to the nearest spot of the other, mm."""
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAD = ROOT / "scratch/easy_cad"
PLAN = ROOT / "scratch/mill_plan"
EASY = ROOT / "docs/handles/fold/easy_mill"
A0, B0, A, B = (np.array([x, 0, z]) for x, z in ((-334.2, -14.3), (-346.2, -6.5), (-344.8, -31.5), (-328.4, -33.7)))      # the plan's frame; the real place is 21 higher
occ = gmsh.model.occ


def frame(o, x, y=(0, 1, 0)):
    x, y = np.array(x, float) / np.linalg.norm(x), np.array(y, float)
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = np.array([x, y, np.cross(x, y)]).T, o
    return T


turned = lambda a: [math.cos(math.radians(a)), 0, math.sin(math.radians(a))]
F = math.radians(23.227)
KEY, BOW = frame(B, turned(-12)), frame([-309.0411, 0, 15.6463 - 21], [-math.cos(F), 0, math.sin(F)], (0, -1, 0))


def crank(T):
    """the crank pin's slot as reserve.eye() has it: top centre 0.4 over the slide line, 4.1 wide"""
    from_part = lambda p: (T @ [*p, 1])[:3]
    c, d = from_part((44.3, -6, .4)), T[:3, 1] * 12
    a = [(3, occ.addCylinder(*c, *d, 2.05))]
    b = occ.addBox(42.25, -6, -.65, 4.1, 12, 1.05)
    occ.affineTransform([(3, b)], T[:3].ravel().tolist())
    return a + [(3, b)]


PARTS = {  # cad step, planned solid, its place, what to cut from the planned one
    "HandleKey": ("HandleKey", EASY / "key.step", KEY, crank),
    "HandleBowPiece": ("HandleBowPiece", EASY / "bow_piece.step", BOW, None),
    # as solved (link_open.py): five thread notches in the deep hole and the other hole at the thread's outside, so up to 0.25 there
    "HandleLinkLong": ("HandleLinkLong_Left", PLAN / "link_long_open105.step", frame(B + [0, 11.9, 0], turned(-12)), None),
    "HandleLinkShort": ("HandleLinkShort", PLAN / "link_short_open105.step", frame(A0, A - A0), None),
}
r_ = lambda q, x, z: np.hypot(q[:, 0] - x, q[:, 2] - z)
_s = math.radians(15.49)
_b = (32.5 * math.cos(math.radians(135.2)), 32.5 * math.sin(math.radians(135.2)))
hole = lambda q, c, a: np.hypot(q[:, 1], -(q[:, 0] - c[0]) * math.sin(math.radians(a)) + (q[:, 2] - c[1]) * math.cos(math.radians(a))) < 2.2
_free = lambda q, a, *c: ~np.any([hole(q, k, a) for k in c], axis=0)
CARRY = {
    "HandleLinkLong": {"pin bores": lambda q: ((np.abs(r_(q, 0, 0) - 4) < .01) | (np.abs(r_(q, *_b) - 4) < .01)) & _free(q, 171.2, (0, 0), _b), "outline with both notches": lambda q: (np.abs(q[:, 1]) < 0.4) & (r_(q, 0, 0) > 4.1) & (r_(q, *_b) > 4.1) & _free(q, 171.2, (0, 0), _b), "sides": lambda q: np.abs(np.abs(q[:, 1]) - 2.5) < .005},
    "HandleLinkShort": {"pin bores": lambda q: ((np.abs(r_(q, 0, 0) - 4) < .01) | (np.abs(r_(q, 20.2, 0) - 4) < .01)) & _free(q, -30, (0, 0), (20.2, 0)), "outline": lambda q: (np.abs(q[:, 1]) < 2.4) & (r_(q, 0, 0) > 4.1) & (r_(q, 20.2, 0) > 4.1) & _free(q, -30, (0, 0), (20.2, 0)), "sides": lambda q: np.abs(np.abs(q[:, 1]) - 4) < .005},
    "HandleKey": {"wedge flanks": lambda q: (np.abs(q[:, 1]) > 9.45) & (q[:, 0] > 10.2) & (q[:, 0] < 12.8), "first bar, top and bottom": lambda q: (np.abs(np.abs(q[:, 2]) - 3.5) < .01) & (np.abs(q[:, 1]) > 5.1) & (np.abs(q[:, 1]) < 9.3) & (q[:, 0] < 13), "crown": lambda q: (q[:, 2] > 13.0) & (np.abs(q[:, 1]) > 4.2) & (np.abs(q[:, 0] - 24.5) < 3.5),
                  "hook on the lip": lambda q: (np.abs(q[:, 1]) < 4) & (q[:, 0] > 22) & (q[:, 0] < 25) & (np.abs(q[:, 2] - 7.7) < .2), "rod sides": lambda q: np.abs(np.abs(q[:, 1]) - 4.05) < .005, "crank slot": lambda q: np.abs(np.abs(q[:, 0] - 44.3) - 2.05) < .005},
    "HandleBowPiece": {"bow face": lambda q: np.abs(q[:, 0]) < .005, "pin bores": lambda q: (np.abs(r_(q, 19.59, -18.14) - 4.01) < .012) | (np.abs(r_(q, 33.70, -15.71) - 4.01) < .012), "seat": lambda q: (np.abs((q[:, 0] - 19.59) * math.cos(_s) - (q[:, 2] + 18.14) * math.sin(_s) + 6.7) < .02) & (q[:, 2] < -24.5) & (np.abs(q[:, 1]) < 2.8),
                       "slot walls": lambda q: np.abs(np.abs(q[:, 1]) - 4.2) < .005, "ears' sides": lambda q: (np.abs(np.abs(q[:, 1]) - 9.2) < .005) & (q[:, 0] > 14), "head seats": lambda q: np.abs(q[:, 0] - 10) < .005},
}


def solid(f, T=None, cut=None):
    """mesh and exact volume, in the part's frame"""
    gmsh.initialize(["gmsh", "-nopopup"])
    try:
        for k, v in (("General.Terminal", 0), ("Mesh.MeshSizeFromCurvature", 60), ("Mesh.MeshSizeMax", 1.0), ("Mesh.Algorithm", 6), ("Mesh.Binary", 1)):
            gmsh.option.setNumber(k, v)
        s = [e for e in occ.importShapes(str(f)) if e[0] == 3]
        if cut:
            s = occ.cut(s, cut(T))[0]
        occ.synchronize()
        v = sum(occ.getMass(*e) for e in s)
        gmsh.model.mesh.generate(2)
        t = CAD / "_m.stl"
        gmsh.write(str(t))
    finally:
        gmsh.finalize()
    m = trimesh.load(t)
    m.merge_vertices()
    if T is not None:
        m.apply_transform(np.linalg.inv(T))
    return m, v


def near(b, h=0.7, n=16):
    """distance from spots to the surface b: exact to the n triangles whose middles are nearest, b cut to edges of h at most"""
    from scipy.spatial import cKDTree
    v, f = trimesh.remesh.subdivide_to_size(b.vertices, b.faces, h, max_iter=14)
    t = v[f]
    tree = cKDTree(t.mean(1))

    def dist(q):
        i = tree.query(q, n)[1]
        c = trimesh.triangles.closest_point(t[i.ravel()], np.repeat(q, n, 0))
        return np.linalg.norm(c - np.repeat(q, n, 0), axis=1).reshape(-1, n).min(1)
    return dist


def far(a, b, carry=None):
    p = np.vstack([trimesh.sample.sample_surface_even(a, 60000, seed=1)[0], a.vertices])
    g = near(b)
    d = np.concatenate([g(q) for q in np.array_split(p, len(p) // 20000 + 1)])
    o = {"max": round(float(d.max()), 3), "p99": round(float(np.percentile(d, 99)), 3), "worst": []}
    seen = []
    for i in np.argsort(-d):
        if d[i] < 0.05 or len(seen) >= 8:
            break
        if all(np.linalg.norm(p[i] - s) > 3 for s in seen):
            seen.append(p[i])
            o["worst"].append([*np.round(p[i], 1).tolist(), round(float(d[i]), 3)])
    if carry:
        o["carries"] = {k: [int(w.sum()), round(float(d[w].max()), 3) if w.any() else None] for k, w in ((k, f(p)) for k, f in carry.items())}
    return o


if __name__ == "__main__":
    f = HERE / "compare.json"
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for n in sys.argv[1:] or PARTS:
        c, ref, T, cut = PARTS[n]
        (a, va), (b, vb) = solid(CAD / f"{c}.step"), solid(ref, T, cut)
        res[n] = {"volume_cad_mm3": round(va, 1), "volume_planned_mm3": round(vb, 1), "cad_to_planned": far(a, b, CARRY.get(n)), "planned_to_cad": far(b, a)}
        print(n, json.dumps(res[n]), flush=True)
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
