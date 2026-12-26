"""Gabriel's pick: the metal version of grip A, outside exactly as he saw it (result_metal), inside finished.
New: wood pockets 2.5 mm deeper in the bones (stepped 1.2 mm inside the visible seam), blind hollows behind the band and in the toe instead of windows under the wood,
knurl cut with the ball's real swept shape. Bow body, cheeks, third screw and spacer are the picked ones, unchanged.
Run: python grip_p.py [2|3]   ball diameter -> result_pick/solids/*.stl, result_pick/handle.json, sizes.json"""
import json, math, sys, time
import manifold3d as mf
import numpy as np
import shapely
import trimesh
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
import grip_a as A
import grip_w as W
from grip_a import D, HC, I, L, O2, YI, YO, ZT, big, clean, height, man, old, plate, side_at, tri, uv, xz

OUT = (A.HERE.parents[3] / "scratch/handle_grip").as_posix() + "/"
SEEN = A.ROOT + "result_metal/"
FL, LEDGE, DEEP_U = 6.2, 1.0, 27.5                                 # deep floor of the wood pockets; the seam keeps its metal this wide; the neck above stays as it was
SKIN, WALL, BOSS = 2.5, 2.0, 6.4                                   # hollows from the inside: metal left outside, to the wood's pockets, round the screws
LEFT = 1.5
LANDS = 1.3                                                        # border to the knurl, as he saw it
BALL = {2: (1.0, 0.80, 4.4), 3: (1.5, 0.60, 4.6)}                  # ball radius, depth, pitch
geoms, to_uv, to_xz = W.geoms, W.to_uv, W.to_xz
opened = lambda g, r: g.buffer(-r, 48).buffer(r, 48)


def edge():
    return to_uv(side_at(YO))


def wood_plan(s):
    """[finger side, back] as he saw them, every inside corner of the metal at least R1.5"""
    return [opened(q, 1.5) for q in A.leaves(s)]


def deep_plan(s):
    e = edge().buffer(-LEDGE)
    keep = unary_union([L.circ(c, 6.0) for c in A.SCREWS])
    q = unary_union(wood_plan(s)).intersection(e).intersection(box(DEEP_U, -99, 200, 99)).difference(keep)
    return [g for g in geoms(opened(q, 1.6)) if g.area > 20]


def hollows():
    """[(plan, up to y)] behind the band and in the toe, corners R3; the same on both sides"""
    wood = unary_union([q for s in (1, -1) for q in wood_plan(s)])
    e = edge()
    boss = unary_union([L.circ(c, BOSS) for c in A.SCREWS])
    out = []
    for y in (10.0, 11.8):
        q = e.buffer(-3.4).difference(wood.buffer(WALL)).difference(boss).intersection(to_uv(side_at(y + SKIN))).intersection(box(35, -99, 200, 99))
        # the butt itself: 4.5 mm
        out.append(([g for g in geoms(opened(q, 3.0)) if g.area > 30], y))
    return out


def neck_fillet():
    """carries the neck's back edge on, R28, into the grip's back: no step at u 26 (today's bone has one of 0.3 to 1.3 mm)"""
    q = to_uv(L.bone())
    v0 = q.intersection(box(25.9, -30, 25.95, 6)).bounds[1]
    t = np.linspace(0, 8, 33)
    v = v0 + 0.38 * t - 0.0175 * t * t
    pts = [(25.8, v0 - 0.04), *zip(25.93 + t, v), (40.0, v[-1] + 0.6)]
    return Polygon([*pts, (40.0, 3.0), (25.8, 3.0)])


def core_windows():
    return [g for g in geoms(opened(unary_union(hollows()[0][0]).buffer(-0.5), 3.0)) if g.area > 30]


def build():
    t0 = time.time()
    say = lambda *a: print(round(time.time() - t0, 1), "s", *a, flush=True)
    G = A.grip_solid(0.5)
    under = plate(box(-420, -200, -200, ZT), 0, 40)
    under = under + under.mirror([0, 1, 0])
    out, zones = {}, {}
    cb = [plate(L.circ(c, D["screw_head_d"] / 2 + 0.3), YO, 40) for c in L.screw_at()]
    new_side = L.bone().intersection(to_xz(Polygon([(11.9, -60), (11.9, 80), (150, 80), (150, -60)])))
    for s, n in ((1, "left"), (-1, "right")):
        wp, dp = wood_plan(s), deep_plan(s)
        lv = [to_xz(q) for q in wp]
        outer = G ^ under ^ plate(box(-420, -200, -200, 100), YO - 0.3, 40, s)      # 0.3 into the plate: a face laid on it would leave a slit of 2e-7 mm
        for g in (L.wood_window(s), L.front_corner(0.0)):
            outer = outer - plate(g, YO - 1, 40, s)
        if s > 0:
            c = L.TAB
            outer = outer - mf.Manifold.sphere(D["scoop_r"], 160).translate([c[0], D["scoop_y"] + D["scoop_r"], c[1] - 4.0])
            for c in L.screw_at():
                outer = outer - plate(L.circ(c, D["screw_head_d"] / 2 + 0.3), YO - 1, 40)
        tubes = []                                                  # the machined line between metal and wood, as in grip_a
        area = unary_union([to_xz(q) for q in A.leaves(s)]).intersection(to_xz(Polygon([(-60, -60), (-60, 90), (150, 90), (150, -60)])))
        for g in geoms(area):
            foot = side_at(5.5).intersection(O2.below(ZT - 0.2)).difference(L.front_corner(0.0))
            on = LineString(np.array(g.exterior.coords)).intersection(foot).intersection(to_xz(box(-60, -60, 114.5, 90)))
            for ln in getattr(on, "geoms", [on]):
                if ln.length < 8:
                    continue
                q = np.array([ln.interpolate(k).coords[0] for k in np.linspace(0, ln.length, int(ln.length / 0.8))])
                e0, e1, y = q[0] - q[1], q[-1] - q[-2], height(uv(q))
                y0, y1 = y[0] - y[1], y[-1] - y[-2]
                # at the joint the line runs on into the bow body; at the grip's edge the ball lifts out before it would notch the edge
                top0, top1 = q[0, 1] > ZT - 2.5, q[-1, 1] > ZT - 2.5
                hy = y.copy()
                for flag, order in ((top0, slice(None)), (top1, slice(None, None, -1))):
                    if not flag:
                        run = np.minimum(np.where(hy[order] > YO + 0.4, 1, 0).cumsum() * 0.8, 3.2)
                        y[order] = np.maximum(y[order], hy[order]) + 0.75 * (1 - run / 3.2)
                q = np.vstack([q[0] + e0 * 3, q[0] + e0 * 1.5, q, q[-1] + e1 * 1.5, q[-1] + e1 * 3])
                y = np.r_[y[0] + 3 * y0 if top0 else y[0] + 2, y[0] + 1.5 * y0 if top0 else y[0] + 1, y, y[-1] + 1.5 * y1 if top1 else y[-1] + 1, y[-1] + 3 * y1 if top1 else y[-1] + 2]
                tubes.append(A.tube(q, y * s, A.GROOVE_R, s * (A.GROOVE_R - A.GROOVE_H)))
        W_ = plate(unary_union(lv), YO - 1, 40, s)
        deep = plate(to_xz(unary_union(dp)), FL, YO + 0.01, s)
        wood, band = outer ^ plate(unary_union(lv), YO, 40, s), outer - W_
        k1 = to_xz(Polygon([(-200, -300), (-200, 300), (12.0, 300), (12.0, 7), (27, 7), (27, -300)]))
        b0 = old(f"bone {n}") ^ plate(k1, 0, 40, s)
        b1 = G ^ plate(new_side.buffer(1.0), YI, YO, s) ^ plate(to_xz(Polygon([(11.95, 6.9), (11.95, 90), (150, 90), (150, -60), (26.95, -60), (26.95, 6.9)])), 0, 40, s)
        bone = b0 + (b1 - plate(L.front_corner(1.0), 0, 40, s)) + (band + mf.Manifold())
        bone = bone + plate(to_xz(neck_fillet()), YI, YO, s)
        bone = bone - deep
        wood = wood + deep
        for t in tubes:
            bone, wood = bone - t, wood - t
        bone = bone - plate(unary_union([L.key_slot(), L.bar_slot()] + ([L.crank_window()] if s > 0 else [])), YI - 1, YO, s)
        for gs, y in hollows():
            for g in gs:
                bone = bone - plate(to_xz(g), YI - 1, y, s)
        for c in L.screw_at():
            bone = bone - plate(L.circ(c, D["screw_d"] / 2), YI - 1, 11.2 if s < 0 else 40, s)
        bone = bone - plate(L.circ(L.PV, D["lever_pin_d"] / 2), YI - 1, YO + 0.01, s)
        out[f"bone {n}"], out[f"wood {n}"] = big(bone), clean(wood)
        say(n, "bone", round(bone.volume() * 2.81e-3, 1), "g, wood", round(wood.volume() * .706e-3, 1), "g", [round(p.volume()) for p in wood.decompose()])
    both = lambda q: q + q.mirror([0, 1, 0])
    core = G ^ (plate(L.core(), 0, HC) + plate(L.core(), 0, HC, -1))
    for c in L.screw_at():
        core = core - both(plate(L.circ(c, D["spacer_d"] / 2 + 0.15), 0, HC + 1))
    core = big(core - both(plate(L.circ(L.PV, D["lever_pin_d"] / 2 + 0.2), 0, HC + 1)))
    out["core"] = big(core - both(plate(to_xz(unary_union(core_windows())), 0, HC + 1)))
    say("core", round(out["core"].volume() * .706e-3, 1), "g, windows", round(sum(g.area for g in core_windows())), "mm2")
    return out


class Skin(W.Surf):
    """the grip's skin for the passes: toward the grip's edge the ball rises out of the wood, so that 1.5 mm stays under it"""
    def low(self, p):
        return self.y(p)

    def lift(self, p):
        q = shapely.points(p)
        d = np.where(shapely.contains_xy(self.edge, p[:, 0], p[:, 1]), shapely.distance(self.edge.exterior, q), 0)
        t = np.clip((p[:, 0] - DEEP_U - 0.5) / 8, 0, 1)
        d0 = 1.9 + (1.5 - 1.9) * t                                  # above the deep floor (u 27.5) the wood is thinner
        k = np.clip((d - d0) / 0.8, 0, 1)
        return (W.DEPTH + 0.15) * (1 - k * k * (3 - 2 * k))


def knurl_plan(s):
    """[(zone, border lines)] in (u, v); the zones go on over the grip's edge"""
    r, h, _ = BALL[KIND]
    c = math.sqrt(r * r - (r - h) ** 2)                             # half a groove's width
    arch = Polygon([*A.curve(((20, -20), (12.5, -4), (12, 3.5), (15.5, 9.5), (24, 14), (40, 18))), (140, 18), (140, -20)])
    far, out = edge().buffer(3), []
    for k, q in enumerate(wood_plan(s)):
        z = q.buffer(-LANDS - c, 32)
        z = z.intersection(arch) if k == 1 else z
        end = max(d.bounds[2] for d in deep_plan(s) if d.intersects(q.buffer(-1)))
        z = z.intersection(box(-60, -60, end - 3.0, 90))            # the narrow tails lie on the ledge: too thin to cut
        z = z.difference(box(96, -60, 200, 90).difference(unary_union(deep_plan(s)).buffer(-0.7)))
        for g in geoms(opened(z, 1.0).intersection(far)):
            if g.intersection(edge().buffer(-LEDGE)).area < 12:
                continue
            ln = g.exterior.intersection(edge().buffer(-0.2))
            ln = shapely.line_merge(ln) if ln.geom_type != "LineString" else ln
            out.append((g.simplify(0.004), [l for l in getattr(ln, "geoms", [ln]) if l.length > 3]))
    return out


KIND = 2


def set_ball(kind):
    global KIND
    KIND = kind
    W.R_, W.DEPTH, W.PITCH = BALL[kind]
    W.SINK, W.LINE = 0.0, 0.0
    W.WALL = W.R_ * math.sin(math.radians(80))
    W._o = W.R_ * np.sin(np.radians(np.linspace(-80, 80, 17)))
    W._up = (W.R_ - W.DEPTH) - np.sqrt(W.R_ ** 2 - W._o ** 2)


def lifted(c, n, S):
    """one pass; the ball rises as a whole where its middle comes near the grip's edge"""
    m = len(W._o)
    p = (c[:, None] + n[:, None] * W._o[None, :, None]).reshape(-1, 2)
    return W.net(p, S.low(p) + np.tile(W._up, len(c)) + np.repeat(S.lift(c), m), len(c), m)


def knurl(k, s):
    S, T = Skin(edge=edge()), []
    for z, lines in knurl_plan(s):
        (x0, y0, x1, y1), X = z.bounds, []
        for t in np.radians(W.ANG):
            d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            ks = [np.dot(p, n) / W.PITCH for p in ((x0, y0), (x0, y1), (x1, y0), (x1, y1))]
            for i in range(math.floor(min(ks)), math.ceil(max(ks)) + 1):
                g = LineString([n * i * W.PITCH - d * 300, n * i * W.PITCH + d * 300]).intersection(z.buffer(1))
                for q in getattr(g, "geoms", [g]):
                    if not q.is_empty and q.length > 1:
                        m = max(3, int(q.length / 0.3))
                        X.append(lifted(shapely.get_coordinates(shapely.line_interpolate_point(q, np.linspace(0, 1, m + 1), normalized=True)), np.tile(n, (m + 1, 1)), S))
        T.append(mf.Manifold.batch_boolean(X, mf.OpType.Add) ^ plate(to_xz(z), 0, 60))
        for q in lines:
            m = int(q.length / 0.3)
            c = shapely.get_coordinates(shapely.line_interpolate_point(q, np.linspace(0, 1, m + 1), normalized=True))
            d = np.gradient(c, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None]
            T.append(lifted(c, np.c_[-d[:, 1], d[:, 0]], S))
    return clean(k - W.mirrored(mf.Manifold.batch_boolean(T, mf.OpType.Add), s), 5)


def small(k, t, limit=1.5):
    """fewer triangles, only as far as the solid stays the same (mm3 of difference)"""
    while t > 1e-5:
        q = k.simplify(t)
        m = tri(q)
        m.vertices = np.asarray(m.vertices, np.float32)
        b = man(m)
        d = (k - b).volume() + (b - k).volume()
        if d < limit and abs(b.volume() - k.volume()) < limit:
            return q
        print("   simplify", t, "refused, difference", round(d, 2), flush=True)
        t /= 2
    raise ValueError("mesh does not survive rounding")


def records(out):
    import bodies as S
    import knurl as _k  # noqa: F401
    sys.path.insert(0, "C:/PX2work/scratch/handle_3d/build")
    import bake as B
    plain = B.shade

    def smooth(v, f, **k):
        P, N, I_ = plain(v, f, **k)
        q = np.c_[uv(P[:, [0, 2]]), P[:, 1]]
        i = np.flatnonzero((q[:, 0] > -20) & (np.abs(q[:, 1]) < 70))
        i = i[np.abs(A.field(q[i])) < 0.02]
        g = np.stack([A.field(q[i] + e) - A.field(q[i] - e) for e in np.eye(3) * 0.02], 1)
        w = g[:, :1] * I.AX + g[:, 1:2] * I.NRM
        g = trimesh.unitize(np.c_[w[:, 0], g[:, 2], w[:, 1]] + 1e-12)
        o = (g * N[i]).sum(1) > 0.93
        N[i[o]] = g[o]
        return P, N, I_
    label = {"bone": "metal bone", "core": "middle wood", "wood": "wood grip"}
    ap = {**B.APART, "wood left": 86, "wood right": -78}
    seen = {r["id"]: r for r in json.load(open(SEEN + "handle.json"))}
    for n, k in out.items():
        m, g = S.PARTS[n]
        v, f = B.arrays(small(k, 0.005, 6))
        B.shade = smooth
        seen[n] = B.record(label[n.split()[0]], {"al7075": "al", "wood": "walnut"}[m], g, v, f, id=n, apart=ap.get(n, 0), set="A")
        print(n, len(f), "triangles", flush=True)
    B.shade = plain
    for r in seen.values():
        r["set"] = "A"
        if r["mat"] == "wood":
            r["mat"] = "walnut"
    return list(seen.values())


def main(kind):
    import shutil
    set_ball(kind)
    out = build()
    for n in ("bone left", "bone right", "wood left", "wood right"):
        if n.startswith("wood"):
            tri(out[n].simplify(0.002)).export(OUT + f"solids/{n} no knurl.stl")
            out[n] = knurl(out[n], 1 if n.endswith("left") else -1)
    for n, k in out.items():
        tri(small(k, 0.002)).export(OUT + f"solids/{n}.stl")
    for n in ("body left", "body right", "cheek left", "cheek right", "clamp screw 3", "spacer 3"):
        shutil.copy(SEEN + f"stl/{n}.stl", OUT + f"solids/{n}.stl")
    json.dump(records(out), open(OUT + "handle.json", "w"))
    V = np.vstack([np.asarray(tri(out[n]).vertices) for n in ("wood left", "wood right", "core")])
    q = uv(V[:, [0, 2]])
    y = V[(q[:, 0] > 12) & (q[:, 0] < 105), 1]
    json.dump({"Grip": f"{np.ptp(y):.1f} mm wide, {np.ptp(q[:, 0]):.0f} long"}, open(OUT + "sizes.json", "w"))
    print(open(OUT + "sizes.json").read(), [round(z.area) for z, _ in knurl_plan(1)], flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
