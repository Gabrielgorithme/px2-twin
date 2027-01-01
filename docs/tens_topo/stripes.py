"""TENS-TOPO: reflection stripes and a plain shaded look of a STEP or a mesh, straight from above, below and two slopes; below each a map of its distance to another mesh.

    python -m docs.tens_topo.stripes <out.png> <file> [<mesh to compare with>]      frame B files (STEP or STL)
The normals of a STEP are its surfaces' own, so a wave in the stripes is a wave in the surface. After the coordinator's zebra.py."""
from __future__ import annotations

import sys

import numpy as np
import pyvista as pv

pv.OFF_SCREEN = True
VIEWS = [("above", (0, 0, 1), (1, 0, 0)), ("below", (0, 0, -1), (1, 0, 0)), ("above, rear", (-.9, .3, 1), (0, 0, 1)), ("below, rear", (-.9, .3, -1), (0, 0, -1)), ("below, front", (.9, .5, -1), (0, 0, -1)), ("side", (.5, 1, -.25), (0, 0, 1))]


def load(f):
    """Points, triangles, normals."""
    if str(f).lower().endswith(".stl"):
        m = pv.read(str(f)).clean().compute_normals(split_vertices=True, feature_angle=35)
        return np.array(m.points), m.faces.reshape(-1, 4)[:, 1:], np.array(m.point_data["Normals"])
    from docs.tens_topo.smooth import ocp
    ocp()
    from nanocct import TopoDS
    from nanocct.BRep import BRep_Tool
    from nanocct.BRepMesh import BRepMesh_IncrementalMesh
    from nanocct.BRepTools import BRepTools  # noqa: F401
    from nanocct.Geom import Geom_BSplineSurface  # noqa: F401
    from nanocct.GeomLProp import GeomLProp_SLProps
    from nanocct.STEPControl import STEPControl_Reader
    from nanocct.TopAbs import TopAbs_ShapeEnum
    from nanocct.TopExp import TopExp_Explorer
    from nanocct.TopLoc import TopLoc_Location
    if str(f).endswith(".brep"):
        from nanocct.BRep import BRep_Builder
        from nanocct.TopoDS import TopoDS_Shape
        w = TopoDS_Shape()
        BRepTools.Read_s(w, str(f), BRep_Builder())
    else:
        r = STEPControl_Reader()
        r.ReadFile(str(f))
        r.TransferRoots()
        w = r.OneShape()
    BRepMesh_IncrementalMesh(w, 0.01, False, 0.12, True)
    P, F, N, n = [], [], [], 0
    x = TopExp_Explorer(w, TopAbs_ShapeEnum.TopAbs_FACE)
    while x.More():
        q = TopoDS.Face(x.Current())
        x.Next()
        t = BRep_Tool.Triangulation_s(q, TopLoc_Location())
        if t is None:
            continue
        g = GeomLProp_SLProps(BRep_Tool.Surface_s(q), 1, 1e-9)
        c, nn = np.empty((t.NbNodes(), 3)), np.zeros((t.NbNodes(), 3))
        for i in range(len(c)):
            p, u = t.Node(i + 1), t.UVNode(i + 1)
            c[i] = p.X(), p.Y(), p.Z()
            g.SetParameters(u.X(), u.Y())
            if g.IsNormalDefined():
                d = g.Normal()
                nn[i] = d.X(), d.Y(), d.Z()
        e = np.array([[t.Triangle(i + 1).Value(k) for k in (1, 2, 3)] for i in range(t.NbTriangles())]) - 1
        if q.Orientation().name.endswith("REVERSED"):
            e = e[:, ::-1]
        a = np.cross(c[e[:, 1]] - c[e[:, 0]], c[e[:, 2]] - c[e[:, 0]])
        P.append(c), F.append(e + n), N.append(nn * (np.sign((a * nn[e].mean(1)).sum()) or 1))
        n += len(c)
    return np.vstack(P), np.vstack(F), np.vstack(N)


def main(out, f, other=None, part="all", rows=("stripes", "shaded")):
    P, F, N = load(f)
    import trimesh
    t = trimesh.Trimesh(P, F)
    t.merge_vertices(digits_vertex=3)
    print("as triangles: closed", t.is_watertight, "pieces", t.body_count, "mm3", round(t.volume))
    if part == "arm":                                            # one arm, close
        k = (P[:, 1] > 9) & (P[:, 0] > -222.6)
        F = F[k[F].all(1)]
        u, F = np.unique(F, return_inverse=True)
        P, N, F = P[u], N[u], F.reshape(-1, 3)
    m = pv.PolyData.from_regular_faces(P, F)
    rows = [*rows, *(["distance"] if other else [])]
    if other:
        d = -trimesh.proximity.signed_distance(trimesh.load(other), P)
        m["distance, mm"] = d
        d0, d = d, d[(np.hypot(P[:, 0] + 190.49, abs(P[:, 1] + 0.05) - 38.55) > 9) & (P[:, 0] > -222.6)]      # mount and knob's hole are put in exact
        print("under the mesh by more than 0.3:", round(100 * (d < -.3).mean(), 1), "%, over it:", round(100 * (d > .3).mean(), 1), "%")
        print("distance to the mesh: median", np.median(abs(d)).round(3), "90 %", np.percentile(abs(d), 90).round(2), "95 %", np.percentile(abs(d), 95).round(2), "over 0.3:", round(100 * (abs(d) > .3).mean(), 1), "%")
    c = (P.min(0) + P.max(0)) / 2
    p = pv.Plotter(off_screen=True, shape=(len(rows), len(VIEWS)), window_size=(460 * len(VIEWS), 480 * len(rows)), border=False)
    p.set_background("#2b2e33", all_renderers=True)
    for i, what in enumerate(rows):
        for j, (t, d, up) in enumerate(VIEWS):
            p.subplot(i, j)
            d, up = np.array(d, float) / np.linalg.norm(d), np.array(up, float)
            eye = c + d * 400
            q = m.copy()
            if what == "stripes":
                V = P - eye
                V /= np.linalg.norm(V, axis=1)[:, None]
                R = V - 2 * (V * N).sum(1)[:, None] * N
                x = np.cross(up, d)
                x /= np.linalg.norm(x)
                a = np.arctan2(R @ np.cross(d, x), np.hypot(R @ d, R @ x))
                q["z"] = 1 / (1 + np.exp(-9 * np.sin(a * 18)))
                p.add_mesh(q, scalars="z", cmap="gray", clim=(-.25, 1.25), lighting=False, show_scalar_bar=False)
            elif what == "distance":
                p.add_mesh(q, scalars="distance, mm", cmap="coolwarm", clim=(-.6, .6), lighting=False, show_scalar_bar=j == 0)
            else:
                q.point_data.active_normals = N.astype(np.float32)
                p.add_mesh(q, color="#b9c0cc", smooth_shading=True, specular=.6, specular_power=25)
            p.add_text(t, font_size=10, color="white")
            p.camera.position, p.camera.focal_point, p.camera.up = eye, c, up
            p.camera.view_angle = 2.2 * np.degrees(np.arctan(np.linalg.norm(np.ptp(P, 0)[:2]) / 2 / 400))
    p.screenshot(out)
    p.close()


if __name__ == "__main__":
    main(*sys.argv[1:])
