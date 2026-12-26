"""Grip "A", his own line in walnut. Outline, sweep, toe and borders from grip_a.py (the metal version); here the skin is all wood:
a smooth band stands 0.6 proud between two sunk fields with a big ball-mill knurl; the bones are 5 mm plate again, two bright lines and a small bare toe.
The knurl is cut with the ball's real swept shape (method of grip B): straight crossed passes, flat diamonds, ending in a pass along the border.
Run: python grip_w.py [draft]  -> scratch/handle_fold/opt6/<part>.stl, result/handle.json, result/sizes.json"""
import json, math, sys, time
import manifold3d as mf
import numpy as np
import shapely
import trimesh
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
import grip_a as A
from grip_a import D, HC, I, L, O2, YI, YO, ZT, big, clean, height, man, old, plate, side_at, tri, uv, xz

BUTT_WOOD, BUTT_WOOD_R = np.array(((111.6, 0.0), (122.6, 55.0))), 6.0          # the wood stops here, the bones go on to the butt: about 1 mm at the heel, 4 at the toe
SINK, TAPER = 0.7, 3.0                                              # the fields lie this much under the band; nothing at the grip's edge
R_, DEPTH, PITCH, ANG = 1.0, 0.80, 4.8, (45, 135)                   # 2 mm ball: a 3 mm one leaves scales, not diamonds, on the round sides
LINE = 0.35                                                         # the pass along the border goes this much deeper: the shadow line
LAND, LEFT = 1.0, 0.4                                               # plain wood to the bow body's metal and to openings; least wood under a groove
WALL = R_ * math.sin(math.radians(80))                              # ball's middle to the step
RIM, CH = 3.5, 0.8
to_xz = lambda g: shapely.transform(g, xz)
to_uv = lambda g: shapely.transform(g, uv)
geoms = lambda g: [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and not q.is_empty]
BELOW = to_uv(box(-420, -200, -200, ZT))


class Surf:
    """outer face of a part over (u, v): the grip's own shape, or today's bow body"""
    def __init__(self, mesh=None, s=1, edge=None, holes=()):
        self.m, self.s, self.edge, self.holes = mesh, s, edge, holes
        shapely.prepare(self.edge)

    def y(self, p):
        for h in self.holes:                                       # over a hole: the skin beside it
            c, k = np.array(h.centroid.coords[0]), math.sqrt(h.area / math.pi) + 0.6
            d = p - c
            n = np.linalg.norm(d, axis=1)
            p = np.where((n < k)[:, None], c + (d + [1e-6, 0]) / np.maximum(n, 1e-6)[:, None] * k, p)
        return np.maximum(height(p) if self.m is None else A.outside(self.m, xz(p), self.s), YO)

    def sink(self, p):
        q = shapely.points(p)
        d = np.where(shapely.contains_xy(self.edge, p[:, 0], p[:, 1]), shapely.distance(self.edge.exterior, q), 0)
        t = np.clip(d / TAPER, 0, 1)
        return SINK * t * t * (3 - 2 * t)

    def low(self, p):
        return self.y(p) - self.sink(p)


def closed(v, f):
    g = mf.Manifold(mf.Mesh64(vert_properties=np.asarray(v, float), tri_verts=np.asarray(f, np.uint64)))
    if g.status() == mf.Error.NoError and g.volume() < 0:
        g = mf.Manifold(mf.Mesh64(vert_properties=np.asarray(v, float), tri_verts=np.asarray(f, np.uint64)[:, ::-1]))
    assert g.status() == mf.Error.NoError, g.status()
    return g


def net(p, y, k, m, ring=False):
    """solid over a k x m net of points (u, v), from y up to 45"""
    b = xz(p)
    v = np.vstack([np.c_[b[:, 0], y, b[:, 1]], np.c_[b[:, 0], np.full(len(p), 45.0), b[:, 1]]])
    N = k * m
    i, j = (q.ravel() for q in np.meshgrid(np.arange(k if ring else k - 1), np.arange(m - 1), indexing="ij"))
    n = (i + 1) % k
    q = np.c_[i * m + j, i * m + j + 1, n * m + j + 1, n * m + j]
    quad = lambda a, b, c, d: np.vstack([np.c_[a, b, c], np.c_[a, c, d]])
    f = [quad(*q.T), quad(*(q[:, ::-1] + N).T)]
    e = np.arange(k if ring else k - 1)
    e2 = (e + 1) % k
    f += [quad(e * m, e2 * m, e2 * m + N, e * m + N), quad(e2 * m + m - 1, e * m + m - 1, e * m + m - 1 + N, e2 * m + m - 1 + N)]
    if not ring:
        w = np.arange(m - 1)
        f += [quad(w + 1, w, w + N, w + 1 + N), quad(w + (k - 1) * m, w + 1 + (k - 1) * m, w + 1 + (k - 1) * m + N, w + (k - 1) * m + N)]
    return closed(v, np.vstack(f))


_o = R_ * np.sin(np.radians(np.linspace(-80, 80, 17)))
_up = (R_ - DEPTH) - np.sqrt(R_ * R_ - _o * _o)


def one_pass(c, n, S, ring=False, more=0.0):
    p = (c[:, None] + n[:, None] * _o[None, :, None]).reshape(-1, 2)
    return net(p, S.low(p) + np.tile(_up, len(c)) - more, len(c), len(_o), ring)


def passes(z, S):
    """both families over one zone and the pass along its border (all on side +y)"""
    T, (x0, y0, x1, y1) = [], z.bounds
    for t in np.radians(ANG):
        d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        ks = [np.dot(p, n) / PITCH for p in ((x0, y0), (x0, y1), (x1, y0), (x1, y1))]
        for k in range(math.floor(min(ks)), math.ceil(max(ks)) + 1):
            for q in getattr(g := LineString([n * k * PITCH - d * 300, n * k * PITCH + d * 300]).intersection(z.buffer(2)), "geoms", [g]):
                if q.is_empty or q.length < 1:
                    continue
                m = max(3, int(q.length / 0.6))
                c = shapely.get_coordinates(shapely.line_interpolate_point(q, np.linspace(0, 1, m + 1), normalized=True))
                T.append(one_pass(c, np.tile(n, (m + 1, 1)), S))
    crossed = mf.Manifold.batch_boolean(T, mf.OpType.Add) ^ plate(to_xz(z), 0, 60)
    m = int(z.exterior.length / 0.5)
    c = shapely.get_coordinates(shapely.line_interpolate_point(z.exterior, np.arange(m) / m, normalized=True))
    d = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return crossed + one_pass(c, np.c_[-d[:, 1], d[:, 0]], S, True, LINE)


def sunk(z, S, h=0.6):
    """all that stands over the field's floor"""
    x0, y0, x1, y1 = z.bounds
    a, b = np.arange(x0 - 1, x1 + 1 + h, h), np.arange(y0 - 1, y1 + 1 + h, h)
    U, V = np.meshgrid(a, b, indexing="ij")
    p = np.c_[U.ravel(), V.ravel()]
    return net(p, S.low(p), len(a), len(b)) ^ plate(to_xz(z), 0, 60)


def leaf_zones(s, inside):
    """[(field, knurl zone)] on side s, both as (u, v) polygons; inside: what the wood covers, grown over the grip's edge"""
    out = []
    for q in A.leaves(s):
        q = q.intersection(inside.buffer(5))
        shut = unary_union([to_uv(L.wood_window(s)), to_uv(L.front_corner(0.0))] + HOLES[s]).buffer(LAND + WALL)
        z = q.buffer(-WALL, 32).difference(shut).intersection(COVER[s])
        z = z.buffer(-1.3, 32).buffer(1.3, 32)
        out.append((q, [g.simplify(0.004) for g in geoms(z) if g.area > 45]))
    return out


COVER, HOLES = {}, {1: [], -1: []}


def mirrored(k, s):
    return k if s > 0 else k.mirror([0, 1, 0])


def build(rough=False):
    t0 = time.time()
    say = lambda *a: print(round(time.time() - t0, 1), "s", *a, flush=True)
    h = 0.8 if rough else 0.5
    G = A.grip_solid(h)
    keep = A._b0, A._bt, A._bn, A.BUTT_R
    b0, b1 = BUTT_WOOD
    bt = (b1 - b0) / np.linalg.norm(b1 - b0)
    A._b0, A._bt, A._bn, A.BUTT_R = b0, bt, np.array([bt[1], -bt[0]]), BUTT_WOOD_R
    Gw = A.grip_solid(h)
    edge = to_uv(side_at(YO))
    under = plate(box(-420, -200, -200, ZT), 0, 60)
    under = under + under.mirror([0, 1, 0])
    out = {}
    heads = [plate(L.circ(c, D["screw_head_d"] / 2 + 0.3), YO, 60) for c in L.screw_at()]
    grip_surf = Surf(edge=edge.union(box(-60, -60, -4, 90)).buffer(0) if False else edge)
    skin = {}
    for s, n in ((1, "left"), (-1, "right")):
        cheek_xz = L.cheek_side()
        cheek_uv = to_uv(cheek_xz)
        COVER[s] = unary_union([BELOW.intersection(box(-60, -60, 150, 90)).buffer(0.5), cheek_uv.buffer(-LAND - WALL).union(cheek_uv.buffer(-LAND - WALL).intersection(BELOW.buffer(6)))])
        near = to_uv(box(-420, ZT - 1, -200, ZT + 5)).intersection(cheek_uv.buffer(-LAND - WALL).buffer(0.01).union(shapely.affinity.translate(cheek_uv.buffer(-LAND - WALL), 4, 0)))
        COVER[s] = unary_union([COVER[s], near.intersection(cheek_uv.buffer(0.6))]).buffer(0)
        sil = old(f"cheek {n}").rotate([-90, 0, 0]).project().to_polygons()
        HOLES[s] = [to_uv(Polygon(np.asarray(q) * [1, 1])).buffer(0) for q in sil if shapely.LinearRing(q).is_ccw is False and Polygon(q).area < 60]
        say(n, "holes in the cheek", [np.round(h.centroid.coords[0], 1).tolist() + [round(h.area, 1)] for h in HOLES[s]])
        zz = leaf_zones(s, unary_union([edge, cheek_uv]))
        # the grip's wood
        w = Gw ^ under ^ plate(box(-420, -200, -200, 100), YO, 60, s)
        for g in (L.wood_window(s), L.front_corner(0.0)):
            w = w - plate(g, YO - 1, 60, s)
        if s > 0:
            c = L.TAB
            w = w - mf.Manifold.sphere(D["scoop_r"], 160).translate([c[0], D["scoop_y"] + D["scoop_r"], c[1] - 4.0])
            for q in heads:
                w = w - q
        else:
            for c in L.screw_at():
                w = w - plate(L.circ(c, D["screw_d"] / 2), YO - 1, 11.2, s)
        floor = plate(box(-420, -300, -200, 100), YO + LEFT, 70)
        g_sunk = [sunk(f, grip_surf) for q, _ in zz for f in geoms(q.intersection(BELOW.buffer(1)).intersection(edge.buffer(3))) if f.area > 5]
        g_cut = [passes(z, grip_surf) for _, zs in zz for q in zs for z in geoms(q.intersection(BELOW.buffer(4)).intersection(edge.buffer(4))) if z.area > 10] if not rough or True else []
        smooth_w = w
        w = w - mirrored(mf.Manifold.batch_boolean(g_sunk, mf.OpType.Add), s) - mirrored(mf.Manifold.batch_boolean(g_cut, mf.OpType.Add) ^ floor, s)
        out[f"wood {n}"] = clean(w)
        # the cheek: today's, the band's border and the back field go on over it
        ck, full = old(f"cheek {n}"), trimesh.load(A.ROOT + f"look/full_{n}.stl")
        S = Surf(full, s, unary_union([cheek_uv, BELOW.intersection(cheek_uv.buffer(30))]).buffer(0.01).buffer(-0.01), HOLES[s])
        S.edge = max(geoms(S.edge), key=lambda q: q.area)
        above = to_uv(box(-420, ZT - 3, -200, 100))
        f0, f1 = D["cheek_floor"]
        c_s = [sunk(f, S) for q, _ in zz[1:] for f in geoms(q.intersection(above).intersection(cheek_uv.buffer(3))) if f.area > 5]
        c_k = [passes(z, S) for _, zs in zz[1:] for q in zs for z in geoms(q.intersection(above).intersection(cheek_uv.buffer(4))) if z.area > 10]
        deep = plate(box(-420, -300, -200, 100), f1 + LEFT, 70) + plate(L.cheek_deep(), f0 + LEFT, 70)
        for T, lim in ((c_s, deep), (c_k, deep)):
            if T:
                ck = ck - mirrored(mf.Manifold.batch_boolean(T, mf.OpType.Add) ^ lim, s)
        out[f"cheek {n}"] = clean(ck, 60)
        say(n, "wood", round(w.volume()), [round(p.volume()) for p in w.decompose()], "zones", [[round(z.area) for z in zs] for _, zs in zz], "cheek", round(ck.volume()))
        skin[n] = zz
    A._b0, A._bt, A._bn, A.BUTT_R = keep
    # bones: 5 mm plate; today's above u 12, new outline below
    new_side = L.bone().intersection(to_xz(box(11.9, -60, 150, 80)))
    for s, n in ((1, "left"), (-1, "right")):
        k = to_xz(Polygon([(-200, -300), (-200, 300), (12.0, 300), (12.0, 7), (27, 7), (27, -300)]))
        b = old(f"bone {n}") ^ plate(k, 0, 40, s)
        b1 = G ^ plate(new_side.buffer(1.0), YI, YO, s) ^ plate(to_xz(Polygon([(11.95, 6.9), (11.95, 90), (150, 90), (150, -60), (26.95, -60), (26.95, 6.9)])), 0, 40, s)
        # 0.8 chamfer round the bare butt
        nb = -(A._bn[0] * I.AX + A._bn[1] * I.NRM)
        p0 = xz(A._b0[None])[0]
        nn = np.array([nb[0], -s, nb[1]]) / math.sqrt(2)
        b1 = b1.trim_by_plane(nn, float(nn @ np.array([p0[0] + nb[0] * CH, s * YO, p0[1] + nb[1] * CH])))
        b = b + (b1 - plate(L.front_corner(1.0), 0, 40, s))
        b = b - plate(unary_union([L.key_slot(), L.bar_slot()] + ([L.crank_window()] if s > 0 else []) + windows()), YI - 1, YO + 1, s)
        for c in L.screw_at():
            b = b - plate(L.circ(c, D["screw_d"] / 2), YI - 1, 40, s)
        b = b - plate(L.circ(L.PV, D["lever_pin_d"] / 2), YI - 1, YO + 0.01, s)
        out[f"bone {n}"] = big(b)
        say(n, "bone", round(b.volume()), len(b.decompose()))
    core = G ^ (plate(L.core(), 0, HC) + plate(L.core(), 0, HC, -1))
    both = lambda q: q + q.mirror([0, 1, 0])
    for c in L.screw_at():
        core = core - both(plate(L.circ(c, D["spacer_d"] / 2 + 0.15), 0, HC + 1))
    out["core"] = big(core - both(plate(L.circ(L.PV, D["lever_pin_d"] / 2 + 0.2), 0, HC + 1)))
    d = np.array(I.g(*A.SCREWS[2])) - np.array(I.g(99.0, 17.5))
    for n in ("clamp screw 3", "spacer 3"):
        out[n] = old(n).translate([d[0], 0, d[1]])
    say("done")
    return out, skin, (b0, bt, grip_surf)


def windows():
    """through the 5 mm plates, all under the wood"""
    toe = to_uv(side_at(YO)).buffer(-9.0).intersection(box(100, -10, 140, 80)).difference(box(-10, -99, 200, -98))
    r = D["bone_window_r"]
    return [to_xz(q.buffer(-r, 32).buffer(r, 32)) for q in [box(a, c, b, d) for a, b, c, d in A.WINDOWS] + [toe]]


def main(rough):
    import bodies as S
    import knurl  # noqa: F401
    sys.path.insert(0, "C:/PX2work/scratch/handle_3d/build")
    import bake as B
    out, skin, (wb0, wbt, gs) = build(rough)
    plain = B.shade
    now = [0]

    def smooth(v, f, **k):
        """the shape's own normals on the band, on the bones' edges and on the diamonds' flats; creases stay creases"""
        P, N, I_ = plain(v, f, **k)
        q = np.c_[uv(P[:, [0, 2]]), P[:, 1]]
        grad = lambda x: np.stack([A.field(x + e) - A.field(x - e) for e in np.eye(3) * 0.02], 1)
        i = np.flatnonzero((q[:, 0] > -20) & (np.abs(q[:, 1]) < 70))
        ys = np.sign(q[i, 2])
        lift = q[i].copy()
        lift[:, 2] += ys * gs.sink(q[i, :2]) * now[0]               # a flat's normal is that of the skin over it
        for pts in (q[i], lift):
            on = np.abs(A.field(pts)) < 0.03
            j, g = i[on], grad(pts[on])
            w = g[:, :1] * I.AX + g[:, 1:2] * I.NRM
            g = trimesh.unitize(np.c_[w[:, 0], g[:, 2], w[:, 1]] + 1e-12)
            o = (g * N[j]).sum(1) > 0.94
            N[j[o]] = g[o]
        return P, N, I_
    label = {"cheek": "wood cheek", "bone": "metal bone", "core": "middle wood", "wood": "wood grip", "spacer": "spacer", "clamp": "black screw"}
    ap = {**B.APART, "wood left": 86, "wood right": -78, "cheek left": 84, "cheek right": -84}
    keep = A._b0, A._bt, A._bn, A.BUTT_R
    rec = []
    for n, k in out.items():
        m, g = S.PARTS[n]
        tri(k.simplify(0.002)).export(A.OUT + f"{n}.stl")
        v, f = B.arrays(k.simplify(0.004))
        wood = n.startswith("wood")
        now[0] = float(wood)
        if wood:
            A._b0, A._bt, A._bn, A.BUTT_R = wb0, wbt, np.array([wbt[1], -wbt[0]]), BUTT_WOOD_R
        B.shade = smooth if n.startswith(("bone", "wood", "core")) else plain
        rec.append(B.record(label[n.split()[0]], {"al7075": "al", "screw": "screw", "wood": "walnut"}[m], g, v, f, id=n, apart=ap.get(n, 0), set="A", **({"body": 1} if n.startswith("cheek") else {})))
        A._b0, A._bt, A._bn, A.BUTT_R = keep
        print(f"{n:14s} {k.volume():9.0f} mm3 {k.volume() * S.RHO[m]:6.1f} g  {len(f)} triangles", flush=True)
    json.dump(rec, open(A.ROOT + "result/handle.json", "w"))
    V = np.vstack([np.asarray(tri(out[n]).vertices) for n in ("wood left", "wood right", "core")])
    q = uv(V[:, [0, 2]])
    y = V[(q[:, 0] > 12) & (q[:, 0] < 105), 1]
    json.dump({"Grip": f"{np.ptp(y):.1f} mm wide, {np.ptp(q[:, 0]):.0f} long"}, open(A.ROOT + "result/sizes.json", "w"))
    print(open(A.ROOT + "result/sizes.json").read())


if __name__ == "__main__":
    main("draft" in sys.argv)
