"""SCREW-HEADS: today against proposed.   python -m docs.screws.picture   -> docs/cards/SCREW-HEADS_heads.png
Today: the twin's mesh set of 1 January. Proposed: the same scene with the parts below changed in memory (gmsh); no CAD file is touched.
Front holder 7 mm with four equal countersinks (M3 x 10 screws, cushion studs cut flush); rear holder 1 mm thicker with two M4 x 10 low heads; M3 x 25 countersunk through the bow body."""
import math
import sys
import tempfile
from pathlib import Path

import gmsh
import numpy as np
import pyvista as pv
import trimesh
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/cards/SCREW-HEADS_heads.png"
STEPS = ROOT / "docs/cad/POSTS-SCREWS-CAD/step"
REAR = ROOT / "docs/cad/HOLDER-PINHOLE/RearLimbHolder_new.step"
TMP = Path(tempfile.mkdtemp())
o = gmsh.model.occ


def mesh(v, name):
    o.synchronize()
    for e in gmsh.model.getEntities(3):
        if e not in v:
            o.remove([e], recursive=True)
    o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 48)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 6)
    gmsh.model.mesh.generate(2)
    p = TMP / f"{name}.stl"
    gmsh.write(str(p))
    gmsh.clear()
    return trimesh.load(p)


def cyl(c, a, h, r):
    return 3, o.addCylinder(*c, *(h * x for x in a), r)


def cone(c, a, h, r0, r1):
    return 3, o.addCone(*c, *(h * x for x in a), r0, r1)


def head(at, a, r, rs, key, length=9.0):
    """countersunk screw: at = centre of its flat top, a = into the part"""
    q, _ = o.fuse([cone(at, a, r - rs, r, rs)], [cyl(at, a, length, rs * 0.9)])
    u = np.array([0, 0, 1.0]) if abs(a[2]) < 0.5 else np.array([1.0, 0, 0])
    w = np.cross(a, u)
    k = [np.array(at) - 0.1 * np.array(a) + key / math.sqrt(3) * (math.cos(t) * u + math.sin(t) * w) for t in np.arange(6) * math.pi / 3]
    p = [o.addPoint(*x) for x in k]
    f = o.addPlaneSurface([o.addCurveLoop([o.addLine(p[i], p[(i + 1) % 6]) for i in range(6)])])
    s = [e for e in o.extrude([(2, f)], *(0.1 * x + 1.1 * x for x in a)) if e[0] == 3]
    return o.cut(q, s)[0]


def frame(m, n, rear=False):
    """part axes -> frame B, from the part's own place in the scene (both holders are symmetric, so a mirrored side needs no mirrored part)"""
    sg = 1 if n.endswith("#1") else -1
    out, fwd = np.array([-math.sin(math.radians(15)), sg * math.cos(math.radians(15)), 0]), np.array([math.cos(math.radians(15)), sg * math.sin(math.radians(15)), 0])
    V = m.vertices
    o_, f_, z_ = (V @ out).max(), V @ fwd, 0.5 * (V[:, 2].min() + V[:, 2].max())
    if rear:                                                                # x back along the limb (front end at -1), y outwards (face at 4.5)
        X, Y, c = -fwd, out, out * (o_ - 4.5) + fwd * (f_.max() - 1.0)
        R = np.column_stack([X, Y, np.cross(X, Y)])
    else:                                                                   # z inwards (face at 0), y along the limb
        Z, Y, c = -out, fwd, out * o_ + fwd * 0.5 * (f_.min() + f_.max())
        R = np.column_stack([np.cross(Y, Z), Y, Z])
    A = np.eye(4)
    A[:3, :3], A[:3, 3] = R, c + [0, 0, z_]
    return A


def proposed(P):
    T = {n: frame(P[n], n, n.startswith("Rear")) for n in P if n.startswith(("FrontLimbHolder", "RearLimbHolder"))}
    new, drop = {}, []
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    # front holder: outer face z 0 -> -1
    h = o.importShapes(str(STEPS / "FrontLimbHolder.step"))
    o.synchronize()
    face = [f for f in gmsh.model.getBoundary(h, oriented=False) if (b := gmsh.model.getBoundingBox(*f))[5] < 1e-3]
    h, _ = o.fuse(h, [v for v in o.extrude(face, 0, 0, -1.0) if v[0] == 3])
    spots = [(0, 4), (0, -4), (18, 0), (-18, 0)]
    h, _ = o.cut(h, [cone((x, y, -1.05), (0, 0, 1), 1.65, 3.25, 1.6 if x == 0 else 1.55) for x, y in spots])
    hold = mesh(h, "front")
    sc = mesh(head((0, 4, -0.8), (0, 0, 1), 3.0, 1.5, 2.0) + head((0, -4, -0.8), (0, 0, 1), 3.0, 1.5, 2.0), "m3")
    plug = mesh([cyl((18, 0, -1.0), (0, 0, 1), 1.5, 2.3), cyl((-18, 0, -1.0), (0, 0, 1), 1.5, 2.3)], "studs")
    for n in P:
        if n.startswith("FrontLimbHolder"):
            new[n] = hold.copy().apply_transform(T[n])
            new["M3 csk " + n] = sc.copy().apply_transform(T[n])
            new["LimbCushion stud " + n] = plug.copy().apply_transform(T[n])
        if n.startswith("LimbCushion"):                                     # its stud's nose is cut flush with the new face
            A = T["FrontLimbHolder#1" if P[n].bounds[0][1] > 0 else "FrontLimbHolder#2"]
            new[n] = P[n].slice_plane(A[:3, 3] - 0.98 * A[:3, 2], A[:3, 2])
    drop += [n for n in P if n.startswith(("M4x10#", "M4x8#", "M3x25#1", "M3 Nut#"))]
    # rear holder: outer face y 4.5 -> 5.5 (part axes), seats 3.5 -> 2.7, screws at x 3.5 and 26.5, pin 0.5 longer
    h = o.importShapes(str(REAR))
    o.synchronize()
    b = gmsh.model.getBoundingBox(*h[0])
    f, r = 3.5, 26.5
    big = lambda y0, y1: (3, o.addBox(-50, y0, -60, 150, y1 - y0, 120))  # noqa: E731
    low, up = o.intersect(h, [big(-60, 3.2)], removeObject=False)[0], o.intersect(h, [big(3.2, 60)])[0]      # the whole outer skin with its rounds moves out
    o.synchronize()
    face = [q for q in gmsh.model.getBoundary(up, oriented=False) if (e := gmsh.model.getBoundingBox(*q))[4] < 3.201]
    mid = [v for v in o.extrude(face, 0, 1.0, 0) if v[0] == 3]
    o.translate(up, 0, 1.0, 0)
    h, _ = o.fuse(low, mid + up)
    h, _ = o.cut(h, [cyl((x, 2.7, 0), (0, 1, 0), 4, 3.85) for x in (f, r)] + [(3, o.addBox(b[0] - 1, 2.7, -3.85, f - b[0] + 1, 4, 7.7))])
    hold = mesh(h, "rear")
    low = []
    for x in (f, r):
        q, _ = o.cut([cyl((x, 2.7, 0), (0, 1, 0), 2.8, 3.5)], [(3, o.addCylinder(x, 4.0, 0, 0, 2, 0, 1.35))])
        low += q
    sc = mesh(low, "m4")
    for n in P:
        if n.startswith("RearLimbHolder"):
            new[n] = hold.copy().apply_transform(T[n])
            new["M4 low " + n] = sc.copy().apply_transform(T[n])
    new["M3 csk body"] = mesh(head((10.3, 12.52, 18.0), (0, -1, 0), 3.05, 1.5, 2.0), "body")
    new["M3 csk tip"] = mesh([cyl((10.3, -12.52, 18.0), (0, 1, 0), 2, 1.5)], "tip")
    gmsh.finalize()
    return {**{n: m for n, m in P.items() if n not in drop}, **new}


def colour(n):
    if n.startswith(("HandleWood", "HandleCheek")):
        return "#8a5a36"
    if n.startswith("LimbCushion"):
        return "#4a78b0"
    if "Limb#" in n:
        return "#23252a"
    if n.startswith(("M2.5", "M3", "M4", "M5", "M6", "LoadCable", "LoadPrimary")):
        return "#2b2e33"
    return "#bcc3cd"


def shot(parts, focus, d, scale, size):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#f3f4f6")
    for n, m in parts.items():
        p.add_mesh(pv.wrap(m), color=colour(n), smooth_shading=True, split_sharp_edges=True, feature_angle=25, specular=0.3, specular_power=20)
    d = np.array(d, float)
    p.camera.focal_point, p.camera.position, p.camera.up = focus, np.array(focus) + 400 * d / np.linalg.norm(d), (0, 0, 1)
    p.enable_parallel_projection()
    p.camera.parallel_scale = scale
    p.enable_anti_aliasing("ssaa")
    im = Image.fromarray(p.screenshot(None, return_img=True))
    p.close()
    return im


def main():
    s = trimesh.load(ROOT / "data/meshes/px2_2027-01-01_trim/px2.glb")
    T = {n: s.graph[n][0] for n in s.graph.nodes_geometry}
    P = {n: s.geometry[s.graph[n][1]].copy().apply_transform(T[n]) for n in T}
    Q = proposed(P)
    W, H1, H2 = 800, 560, 520
    im = Image.new("RGB", (2 * W + 20, H1 + H2 + 150), "white")
    dr = ImageDraw.Draw(im)
    font = lambda z: ImageFont.truetype("arialbd.ttf" if z > 30 else "arial.ttf", z)  # noqa: E731
    dr.text((24, 14), "Screw heads sunk into the metal: limb holders and front of the bow", font=font(38), fill="#1f2227")
    for i, (t, q) in enumerate((("Today", P), ("Proposed", Q))):
        x = i * (W + 20)
        dr.text((x + 24, 74), t, font=font(36), fill="#a33" if not i else "#27713c")
        im.paste(shot(q, (-305, 80, 23), (0.0, 1, 0.42), 41, (W, H1)), (x, 130))
        im.paste(shot(q, (-172, 0, -22), (0.3, 1, 0.45), 138, (W, H2)), (x, 130 + H1 + 20))
    im.save(OUT)
    if "debug" in sys.argv:
        shot(Q, (10, 12, 15), (0.5, 1, 0.3), 14, (800, 600)).save(ROOT / "scratch/q1.png")
        shot(Q, (10, -12, 15), (0.5, -1, 0.3), 14, (800, 600)).save(ROOT / "scratch/q2.png")
        for n in ("FrontLimbHolder#1", "RearLimbHolder#1", "LimbCushion#1"):
            print(n, P[n].bounds.round(2).tolist(), Q[n].bounds.round(2).tolist())


if __name__ == "__main__":
    main()
