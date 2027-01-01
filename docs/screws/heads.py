"""SCREW-HEADS: how far every screw head and nut stands proud of the part round it, from the CAD mesh set.

    python -m docs.screws.heads     -> docs/screws/heads.json
Source: data/meshes/px2_2027-01-01_trim/px2.glb (PX2_2027-01-01.STEP, frame B, Load, handle folded; mesh within 0.05 mm of the CAD).
proud: height of the head's outer face over the part round it. In 24 directions the highest surface found 0.4 to 3 mm outside the head (so the floor of
a counterbore doesn't count), then the median of the directions; least and most beside it. Negative = the head sits below the surface.
open: share of the half space over the head from which it is seen (400 rays; 0 = hidden). near: distance from head to the closest string or cable.
"""
import json
import re
from pathlib import Path

import numpy as np
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray

ROOT = Path(__file__).resolve().parents[2]
SET = "px2_2027-01-01_trim"


def poly(m):
    p = vtk.vtkPolyData()
    pts = vtk.vtkPoints()
    pts.SetData(numpy_to_vtk(np.asarray(m.vertices, float), deep=1))
    c = vtk.vtkCellArray()
    f = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).astype(np.int64).ravel()
    c.ImportLegacyFormat(numpy_to_vtkIdTypeArray(f, deep=1))
    p.SetPoints(pts)
    p.SetPolys(c)
    return p


def load():
    s = trimesh.load(ROOT / f"data/meshes/{SET}/px2.glb")
    out = {}
    for n in s.graph.nodes_geometry:
        T, g = s.graph[n]
        out[n] = s.geometry[g].copy().apply_transform(T)
    return out


def axis(m):
    """(unit vector from tip to head, centre line point, head radius)"""
    V = m.triangles_center
    N, A = m.face_normals, m.area_faces
    w, E = np.linalg.eigh((N * A[:, None]).T @ N)
    best = None
    for k in range(3):                                            # the axis is where the radius is the same all round: try each principal direction
        a = E[:, k]
        q = m.vertices - m.vertices.mean(0)
        r = q - np.outer(q @ a, a)
        u, v = np.linalg.svd(a[None])[2][1:]
        ang = np.linspace(0, np.pi, 24, endpoint=False)
        w_ = [np.ptp(r @ (np.cos(t) * u + np.sin(t) * v)) for t in ang]
        sc = np.ptp(w_) / np.mean(w_)
        if best is None or sc < best[0]:
            best = (sc, a, u, v)
    _, a, u, v = best
    P = m.vertices
    c = a * 0 + u * (P @ u).min() / 2 + u * (P @ u).max() / 2 + v * (P @ v).min() / 2 + v * (P @ v).max() / 2
    t = P @ a
    r = np.linalg.norm(P - c - np.outer(t, a), axis=1)
    mid = (t[r > 0.97 * r.max()]).mean()
    if mid < (t.min() + t.max()) / 2:
        a = -a
        t = -t
    return a, c, r.max(), t


def main():
    P = load()
    names = [n for n in P if re.match(r"(Mirror)?M\d", n) and "Magnet" not in n]
    owner, app = [], vtk.vtkAppendPolyData()
    for i, (n, m) in enumerate(P.items()):
        app.AddInputData(poly(m))
        owner += [i] * len(m.faces)
    app.Update()
    owner, keys = np.array(owner), list(P)
    loc = vtk.vtkStaticCellLocator()
    loc.SetDataSet(app.GetOutput())
    loc.BuildLocator()

    def hit(a, b, skip):
        ids, pts = vtk.vtkIdList(), vtk.vtkPoints()
        loc.IntersectWithLine(a, b, 1e-6, pts, ids)
        best = None
        for j in range(ids.GetNumberOfIds()):
            k = keys[owner[ids.GetId(j)]]
            if k != skip:
                d = np.linalg.norm(np.array(pts.GetPoint(j)) - a)
                if best is None or d < best[0]:
                    best = (d, k)
        return best

    strings = {n: m for n, m in P.items() if re.search(r"[Ss]tring|[Cc]able(?!Knob)|Buss|Yoke", n)}
    sv = np.vstack([trimesh.sample.sample_surface(m, 6000, seed=1)[0] for m in strings.values()]) if strings else np.zeros((0, 3))
    rows = []
    for n in names:
        a, c, R, t = axis(P[n])
        top = t.max()
        u, v = np.linalg.svd(a[None])[2][1:]
        d, who, up = [], [], 3.0                                   # looks from 3 mm above the head
        for q in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            h = [hit(o, o - 40 * a, n) for o in (c + a * (top + up) + (R + dr) * (np.cos(q) * u + np.sin(q) * v) for dr in (0.4, 0.8, 1.2, 1.8, 2.4, 3.0))]
            h = [x for x in h if x]
            if h:
                x = min(h)
                d.append(x[0] - up)
                who.append(x[1])
        g = np.arange(400) + 0.5
        z, ph = 1 - g / 400, np.pi * (1 + 5 ** 0.5) * g
        D = np.outer(z, a) + np.sqrt(1 - z ** 2)[:, None] * (np.outer(np.cos(ph), u) + np.outer(np.sin(ph), v))
        o = c + a * (top + 0.05)
        seen = np.mean([hit(o, o + 300 * k, n) is None for k in D])
        near = float(np.linalg.norm(sv - (c + a * top), axis=1).min() - R) if len(sv) else None
        rows.append(dict(screw=n, head_dir=a.round(2).tolist(), head_top=(c + a * top).round(2).tolist(), head_d=round(2 * R, 2), length=round(float(np.ptp(t)), 2),
                         proud_median=round(float(np.median(d)), 2) if d else None, proud_least=round(min(d), 2) if d else None, proud_most=round(max(d), 2) if d else None,
                         directions=len(d), beside=max(set(who), key=who.count) if who else None, open=round(float(seen), 2), near_string=round(near, 1)))
    rows.sort(key=lambda r: -(r["proud_median"] or 0) * r["open"])
    json.dump(dict(mesh_set=SET, strings=sorted(strings), rows=rows), open(Path(__file__).with_name("heads.json"), "w", newline="\n"), indent=1)
    for r in rows:
        print(f"{r['screw']:22} d{r['head_d']:5} dir{str(r['head_dir']):22} top{str(r['head_top']):26} proud {r['proud_median']} [{r['proud_least']},{r['proud_most']}] n{r['directions']} open {r['open']} str {r['near_string']} {r['beside']}")
    print(sorted(strings))


if __name__ == "__main__":
    main()
