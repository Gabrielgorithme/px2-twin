"""HANDLE-DESIGN-4: the two directions not taken, as rough shapes only (nothing here is checked for strength or clearance).
  skeleton   all 7075, two milled halves with open windows, no wood
  axe        one long wooden body like a tool handle, metal only in the neck
Run: python docs/handles/fold/option4/directions.py -> scratch/opt4/<name>/design.json; ../render.py draws them."""
import json
import math

import manifold3d
import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator

import shapes as S
from shapes import I, M

BOX = S.box


def loft(us, back, front, width, n, m=72):
    fb, ff, fw, fn = (PchipInterpolator(us, q) for q in (back, front, width, n))
    rings, uu = [], np.linspace(us[0], us[-1], 60)
    t = np.linspace(0, 2 * math.pi, m, endpoint=False)
    for u in uu:
        c, a, w, k = (fb(u) + ff(u)) / 2, (ff(u) - fb(u)) / 2, fw(u), fn(u)
        v = c + a * np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / k)
        y = w * np.sign(np.sin(t)) * abs(np.sin(t)) ** (2 / k)
        xz = I.W0 + I.AX * u + np.outer(v, I.NRM)
        rings.append(np.c_[xz[:, 0], y, xz[:, 1]])
    k, F = len(rings), []
    for i in range(k - 1):
        for j in range(m):
            a0, a1 = i * m + j, i * m + (j + 1) % m
            F += [[a0, a0 + m, a1], [a1, a0 + m, a1 + m]]
    for j in range(m):
        F += [[k * m, j, (j + 1) % m], [k * m + 1, (k - 1) * m + (j + 1) % m, (k - 1) * m + j]]
    g = trimesh.Trimesh(np.vstack(rings + [rings[0].mean(0), rings[-1].mean(0)]), F)
    if g.volume < 0:
        g.invert()
    return g


def prism(q, a, b):
    """Always closed: extruded by manifold itself, x z in the outline, y from a to b."""
    q = S.biggest(q.buffer(.05).buffer(-.05).simplify(.02))
    rings = [np.asarray(r.coords)[:-1] for r in (q.exterior, *q.interiors)]
    m = manifold3d.Manifold.extrude(manifold3d.CrossSection(rings, manifold3d.FillRule.EvenOdd), b - a).to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    g = trimesh.Trimesh(np.c_[v[:, 0], a + v[:, 2], v[:, 1]], np.asarray(m.tri_verts)[:, ::-1], process=False)
    if g.volume < 0:
        g.invert()
    return g


both = lambda a, b: trimesh.boolean.intersection([a, b], engine="manifold")
minus = lambda a, b: trimesh.boolean.difference([a, b], engine="manifold")
join = lambda *a: trimesh.boolean.union(list(a), engine="manifold")


def common():
    return [("mount", "fixed", "al7075", join(prism(M.base(), -20.5, 20.5), prism(S.hub(), -6, 6))),
            ("pin", "fixed", "dowel", prism(S.Point(S.P).buffer(4, 32), -13, 13))]


def skeleton():
    q = S.plate()
    slot = lambda u0, v0, u1, v1, r: S.LineString([I.g(u0, v0), I.g(u1, v1)]).buffer(r, 24)
    win = S.unary_union([slot(37, 20, 58, 20, 10.5), slot(80, 20, 107, 20, 10), S.strip(38, 82, 7).buffer(-2).buffer(2)])
    body = loft(S.U, S.BACK, S.FRONT, [13.0] * len(S.U), [6.0] * len(S.U))
    grip = both(body, prism(q.difference(win), -13, 13))
    neck = prism(S.biggest(q.difference(S.box(-292, -200, -200, 0))).difference(win), 6.2, 12.2)
    neck2 = neck.copy()
    neck2.apply_transform(np.diag([1, -1, 1, 1]))
    gap = prism(S.unary_union([S.Point(S.P).buffer(24), S.strip(0, 40, 8)]), -6.2, 6.2)
    return common() + [("frame", "moving", "al7075", minus(join(grip, neck, neck2), gap))]


def axe():
    us = [2, 10, 22, 40, 62, 85, 105, 118, 130]
    body = loft(us, [6, 3, 0, 0, -4, -3, 3, 1, -6], [44, 43, 39, 37, 40, 39, 41, 48, 44], [13.5, 14.5, 13.5, 13, 16, 14.5, 14, 17, 11], [2.6, 2.3, 2, 2, 2, 2, 2, 2, 2])
    body = both(body, prism(BOX(-420, -400, -150, S.CUT - .5).difference(S.Point(S.P).buffer(44, 48)), -30, 30))
    neck = S.biggest(S.neck().difference(S.joint(1)))
    parts = common()
    for s in (1, -1):
        parts.append((f"neck {s}", "moving", "al7075", prism(neck, *sorted((s * 6.2, s * 12.2)))))
        body = minus(body, prism(neck.buffer(.05), *sorted((s * 6.2, s * 12.2))))
    return parts + [("wood", "moving", "wood", body)]


if __name__ == "__main__":
    for name, fn in (("skeleton", skeleton), ("axe", axe)):
        d = I.ROOT / "scratch" / "opt4" / name
        d.mkdir(parents=True, exist_ok=True)
        sc, ps = trimesh.Scene(), []
        for n, grp, mat, m in fn():
            sc.add_geometry(m, node_name=n, geom_name=n)
            ps.append({"mesh": f"{name}.glb", "node": n, "group": grp, "material": mat})
            print(name, n, round(m.volume), m.is_watertight, flush=True)
        sc.export(d / f"{name}.glb")
        (d / "design.json").write_text(json.dumps({"title": name, "pivot": list(I.PIVOT), "fold_deg": I.FOLD, "parts": ps}), encoding="utf-8", newline="\n")
