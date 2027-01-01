"""closed meshes of the changed handle sides and wood covers, cut with manifold3d from the same tools as shapes.py (a STEP with planes on planes does not always mesh closed): sides_mesh.py NAME -> scratch/rear/NAME/*.stl"""
import sys
from pathlib import Path
sys.path.insert(0, "docs/handles/rear")
import manifold3d as mf
import numpy as np
import trimesh
from solid_mesh import mesh
from view import load

D = Path("scratch/rear") / sys.argv[1]


def man(t):
    t.merge_vertices(digits_vertex=5)
    q = mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    assert not q.is_empty(), "open mesh"
    return q


def save(q, f):
    q = max(q.decompose(), key=lambda x: x.volume())
    m = q.to_mesh()
    trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts, process=False).export(f)
    print(Path(f).stem, round(q.volume(), 1), flush=True)


T = {f.stem: man(mesh(f)) for f in (D / "tool").glob("*.step")}
E = T["E"] ^ T["front"]
HY = D.name == "hybrid"                                              # one skin in front of x -290 too, for the wood only
if HY:
    Ef, E = T["Ef"], E.trim_by_plane((-1, 0, 0), 290.0)
    R = mf.Manifold.cube((14.0, 40, 8.8)).translate((-290.0, 5, -4.0))
old = load()
mir = lambda q: q.mirror((0, 1, 0)).translate((0, -0.1, 0))
band = None
if D.name == "slim":                                                 # 3 mm of metal closes the wood at the rear
    a = np.radians(23.227)
    out = np.array([-np.cos(a), 0.0, np.sin(a)])
    at = np.array([-309.0411, 0, 15.6463])
    band = mf.Manifold.cube((80, 60, 80)).translate((-350, 5, -30)).trim_by_plane(tuple(out), float(at @ out) - 3.0)
for side, n in ((lambda q: q, "Left"), (mir, "Right")):
    o = {}
    for k, add in (("Handle", T["metal"] - T["wood"]), ("HandleCheek", T["wood"])):
        m = old[f"{k}{n}#1"]
        o[k] = (man(trimesh.Trimesh(m.points, m.regular_faces)) - side(T["low"])) + side(E ^ add)
    if HY:
        k = o["HandleCheek"] ^ side(R)
        up = 1 if n == "Left" else -1
        fp = k + k.translate((0, .3 * up, 0)) + k.translate((0, .6 * up, 0))
        o["HandleCheek"] = (o["HandleCheek"] - k) + (fp ^ side(Ef))
    if band is not None:
        b = side(band)
        o["Handle"], o["HandleCheek"] = o["Handle"] + (o["HandleCheek"] ^ b), o["HandleCheek"] - b
    for k, q in o.items():
        save(q, D / f"{k}{n}.stl")
save(E ^ (T["plate"] - T["metal"]), D / "_plate_add.stl")
