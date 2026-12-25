"""CAM-DRYPROOF step 1: room for his groove cutter (D6 R1.5, shank 2.7 mm, Gabriel 12-23; 2.9 before CAM-DRYPROOF-CAD) round the cam's two posts.

Same slices as docs/dryfire/cutter_envelope.py, with his real cutter: the head reaches the groove root, so its axis runs on
the circle rho = flange R + 1.5 round the post, and the shank passes the post's own flange by 1.5 - 1.35 = 0.15 mm. The head is
3 mm thick: two full R1.5 edges need 3.0, and the grooves are 3.0 wide. Read at each angle of the arc the eye needs (the seated half, from one leg's
tangent point round to the other, + the run where the leg leaves the flange circle):
  shank gap = distance from the axis to other metal in the shank's layer - 1.35;  head gap = the same over the head's height.
Eye throats: 12.0 mm from the string post's centre (STR-14), 12.2 mm from the cable post's (loop length 53.2 mm, STR-SIZE;
the CAD's drawn cable has 12.6): FE-CAM's 20 mm throat is the cable's hub tangent point, not the eye's.
  python -m docs.cam_dryproof.cutter today cp3        (tags of shapes.py) -> cutter.json;  ... cutter bite <tags>: the head's 3D penetration only
"""
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union

from docs.cam_dryproof.shapes import REPO, SHAPES, step_of

SHANK_R, HEAD_R = 1.35, 3.0
POSTS = {   # centre, flange R, throat distance and pull direction (deg), cord radius, groove z, shank layer z
    "string post": dict(c=(12.5805, 8.5594), R=4.0, D=12.0, pull=266.1, rc=1.4225, z=(0.6, 3.6), zs=(3.65, 3.9, 4.15)),
    "cable post": dict(c=(-8.1149, 21.3320), R=8.0, D=12.2, pull=262.9, rc=1.261, z=(-3.6, -0.6), zs=(-3.65, -3.9, -4.15)),
}


def mesh_of(step, h=0.6):
    out = REPO / "scratch/dp" / (Path(step).stem + ".stl")
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(REPO / step))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
        gmsh.model.mesh.generate(2)
        gmsh.write(str(out))
    finally:
        gmsh.finalize()
    return trimesh.load(out)


def section(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    reg = Polygon()
    if s is not None:
        for q in polygonize(unary_union([LineString(s.vertices[e.points][:, :2]) for e in s.entities])):
            reg = reg.symmetric_difference(q)
    return reg


def path(p, leads):
    """Axis positions: the seated arc, then straight along each leg until the leg's cord is off the flange circle."""
    c, R = np.array(p["c"]), p["R"]
    half = 180 - math.degrees(math.acos((R - 1.5 + p["rc"]) / p["D"]))
    run = math.sqrt(R * R - (R - 1.5) ** 2)
    u = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])  # noqa: E731
    far = p["pull"] + 180
    P = [(f"arc {a % 360:.0f} deg", c + (R + 1.5) * u(a)) for a in np.arange(far - half, far + half + 0.1, 1.0)]
    for s, on in zip((-1, 1), leads):
        a = far + s * half
        if on:
            P += [(f"leg from {a % 360:.0f} deg, {d:.1f} mm", c + (R + 1.5) * u(a) + d * u(a + s * 90)) for d in np.arange(0, run + 0.01, 0.2)]
    return P


def room(m, p, leads=(True, True)):
    R, own, zm = p["R"], Point(p["c"]).buffer(p["R"] + 0.02, 256), sum(p["z"]) / 2
    out = dict(shank_to_own_flange_mm=round(1.5 - SHANK_R, 3), leg_runs_cut_by_it=list(leads))
    for k, zs, r in (("shank", p["zs"], lambda z: SHANK_R),
                     ("head", np.linspace(p["z"][0] + 0.03, p["z"][1] - 0.03, 9), lambda z: HEAD_R - 1.5 + math.sqrt(max(2.25 - (z - zm) ** 2, 0)))):
        best = (99.0, None, None)
        for z in zs:
            reg = section(m, float(z)).difference(own)
            for t, q in path(p, leads):
                g = Point(q).distance(reg) - r(float(z))
                if g < best[0]:
                    best = (g, t, float(z))
        out[k] = dict(gap_mm=round(best[0], 3), at=best[1], z=round(best[2], 2))
    return out


def bite(m, p, leads=(True, True)):
    """Deepest point of the cam inside the head (3D): the head is a disc of radius 1.5 rounded by 1.5, so a point's depth is
    1.5 - its distance to that disc. All surface points 0.03 mm apart near the path; the post itself (flange R + 0.02) left out."""
    zm, c = sum(p["z"]) / 2, np.array(p["c"])
    T = m.triangles
    T = T[(np.abs(T[:, :, 2] - zm).min(1) < 1.7) & (np.linalg.norm(T[:, :, :2] - c, axis=2).min(1) < p["R"] + 8)]
    A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    n = np.random.default_rng(0).choice(len(T), int(A.sum() / 0.03 ** 2), p=A / A.sum())
    w = np.random.default_rng(1).dirichlet((1, 1, 1), len(n))
    X = np.vstack([(T[n] * w[:, :, None]).sum(1), T.reshape(-1, 3)])
    X = X[np.linalg.norm(X[:, :2] - c, axis=1) > p["R"] + 0.02]
    best = (-99.0, None, None)
    for t, q in path(p, leads):
        d = 1.5 - np.hypot(np.maximum(np.linalg.norm(X[:, :2] - q, axis=1) - 1.5, 0), X[:, 2] - zm)
        j = int(d.argmax())
        if d[j] > best[0]:
            best = (float(d[j]), t, X[j].round(2).tolist())
    return dict(penetration_mm=round(best[0], 3), at=best[1], metal=best[2])


if __name__ == "__main__":
    if sys.argv[1] == "bite":                                           # 3D penetration only, added to the stored rows
        f = Path(__file__).with_name("cutter.json")
        res = json.loads(f.read_text(encoding="utf-8"))
        for t in sys.argv[2:]:
            m = mesh_of(step_of(t), 0.4)
            for k, lead in (("string post", (True, True)), ("cable post", (t != "cad" and not {"rib", "rib2"} & set(SHAPES.get(t, {})), True))):
                res.setdefault(t, {}).setdefault(k, {})["head_3D"] = bite(m, POSTS[k], lead)
                print(t, k, res[t][k]["head_3D"], flush=True)
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        raise SystemExit
    f = Path(__file__).with_name("cutter.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in sys.argv[1:]:
        m = mesh_of(step_of(t))
        res[t] = {"string post": room(m, POSTS["string post"]),
                  "cable post": room(m, POSTS["cable post"], (t != "cad" and not {"rib", "rib2"} & set(SHAPES.get(t, {})), True))}    # rib: that leg's run-out is an end mill slot from the cable side
        print(t, json.dumps(res[t]), flush=True)
    res["label"] = "geometry; his cutter D6 R1.5 shank 2.7, so the head is 3.0 mm thick; rows with shank_to_own_flange 0.05 are on the earlier 2.9 shank"
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
