"""The picked bones, woods, core, cheeks and bow body halves as real solids (OpenCASCADE through gmsh): result_pick/solids/<part>.step and .brep, frame B, mm.
The outside is a loft through 60 squared ovals of the same shape functions as the meshes. Left out, for the solve: the knurl, the 0.7 mm border line.
Run: python cad_p.py "bone left"  (one part at a time)"""
import json, math, sys, time
import gmsh
import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import grip_p as P
import grip_a as A
import bodies as S
from grip_a import D, HC, I, L, O2, YI, YO, ZT, xz
from bodies import occ, plate, cyl, cut, both, fuse, begin

OLD = "C:/PX2work/scratch/handle_6_solids/"
OUT = P.OUT + "solids/"
vol = lambda b: sum(occ.getMass(3, e[1]) for e in b)
T0 = time.time()



def say(*a):
    print(round(time.time() - T0, 1), "s", *a, flush=True)


def plates(g, y0, y1, tidy=0.01):
    return [e for q in P.geoms(g) for e in plate(q, y0, y1, tidy)]


def loft(butt_round=True):
    st = [*np.arange(-26, 30, 4.0), *np.arange(30, 100, 5.0), *np.arange(100, 137, 4.0)]
    w = []
    for u in st:
        v0, v1, b, n = float(A.V0(u)), float(A.V1(u)), float(A.HB(u)), float(A.SQ(u))
        c, a = (v0 + v1) / 2, (v1 - v0) / 2
        pts = []
        for t in np.linspace(0, 2 * math.pi, 36, endpoint=False):
            ct, s = math.cos(t), math.sin(t)
            k = (abs(ct) ** n + abs(s) ** n) ** (-1 / n)
            x, z = xz(np.array([[u, c + a * k * ct]]))[0]
            pts.append(occ.addPoint(x, b * k * s, z))
        w.append(occ.addWire([occ.addSpline(pts[:19]), occ.addSpline(pts[18:] + pts[:1])]))
    g = [e for e in occ.addThruSections(w, makeSolid=True, makeRuled=False) if e[0] == 3]
    say("loft", round(vol(g)))
    # the butt: a slanted plane, its edge R7
    n = A._bn
    far = Polygon([tuple(A._b0 - A._bt * 80), tuple(A._b1 + A._bt * 80), tuple(A._b1 + A._bt * 80 + n * 60), tuple(A._b0 - A._bt * 80 + n * 60)])
    g = cut(g, plates(P.to_xz(far), -60, 60))
    say("butt", round(vol(g)))
    if not butt_round:
        return g
    nb = n[0] * I.AX + n[1] * I.NRM
    p0 = xz(A._b0[None])[0]
    on = lambda x, z: abs((x - p0[0]) * nb[0] + (z - p0[1]) * nb[1]) < 0.02

    def pick(k, m):
        return on(m[0], m[2]) and min(abs((x - p0[0]) * nb[0] + (z - p0[1]) * nb[1]) for x, z in ((k[0], k[2]), (k[0], k[5]))) < 1.0
    g = S.soften(g, pick, A.BUTT_R, "butt")
    say("round", round(vol(g)))
    return g


def outer(s, g):
    """what lies outside y 9.2, for the +y side (the right one is mirrored at the end)"""
    a = both(g, [(3, occ.addBox(-420, YO, -200, 220, 40, 200 + ZT))])
    a = cut(a, *[plates(q, YO - 1, 45) for q in (L.wood_window(s), L.front_corner(0.0)) if not q.is_empty])
    if s > 0:
        c = L.TAB
        a = cut(a, [(3, occ.addSphere(c[0], D["scoop_y"] + D["scoop_r"], c[1] - 4.0, D["scoop_r"]))], *[cyl(q, D["screw_head_d"] + 0.6, YO - 1, 45) for q in L.screw_at()])
    return a


def bone(s):
    g = loft()
    n = "left" if s > 0 else "right"
    clip = P.to_xz(box(-30, -70, 135, 90))
    wood = plates(P.to_xz(unary_union(P.wood_plan(s))).intersection(clip), YO, 46)
    band = cut(outer(s, occ.copy(g)), wood)
    say("band", len(band), round(vol(band)))
    new = L.bone().intersection(P.to_xz(Polygon([(12, -60), (12, 80), (150, 80), (150, -60)])))
    low = P.to_xz(Polygon([(12, 7), (12, 90), (150, 90), (150, -60), (27, -60), (27, 7)]))
    b1 = both(g, plates(new.buffer(1.0).intersection(low).difference(L.front_corner(1.0)), YI, YO))
    say("lower plate", len(b1), round(vol(b1)))
    b0 = [e for e in occ.importShapes(OLD + f"bone {n}.brep") if e[0] == 3]
    if s < 0:
        occ.mirror(b0, 0, 1, 0, 0)
    b0 = both(b0, plates(P.to_xz(Polygon([(-200, -300), (-200, 300), (12, 300), (12, 7), (27, 7), (27, -300)])), YI - 1, YO + 1))
    say("today's neck", len(b0), round(vol(b0)))
    b = fuse(b0, b1, plates(P.to_xz(P.neck_fillet()), YI, YO))
    say("one plate", len(b), round(vol(b)))
    b = fuse(b, band)
    say("with the band", len(b), round(vol(b)))
    b = cut(b, plates(P.to_xz(unary_union(P.deep_plan(s))), P.FL, YO + 0.5))
    say("deep floors", len(b), round(vol(b)))
    b = cut(b, *[plates(P.to_xz(unary_union(gs)), YI - 1, y) for gs, y in P.hollows()])
    slots = unary_union([L.key_slot(), L.bar_slot()] + ([L.crank_window()] if s > 0 else []))
    holes = [cyl(c, D["screw_d"], YI - 1, 45 if s > 0 else 11.2) for c in L.screw_at()] + [cyl(L.PV, D["lever_pin_d"], YI - 1, YO)]
    b = cut(b, plates(slots.intersection(L.bone(True)), YI - 1, YO), *holes)
    say("hollows, holes", len(b), round(vol(b)))
    return b


def wood(s):
    g = loft()
    a = outer(s, g)
    clip = P.to_xz(box(-30, -70, 135, 90))
    a = both(a, plates(P.to_xz(unary_union(P.wood_plan(s))).intersection(clip), YO, 46))
    return fuse(a, plates(P.to_xz(unary_union(P.deep_plan(s))), P.FL, YO + 0.0))


def core():
    a = both(plates(L.core(), -HC, HC, 0.02), loft())
    a = cut(a, *[cyl(c, D["spacer_d"] + 0.3, -HC - 1, HC + 1) for c in L.screw_at()], cyl(L.PV, D["lever_pin_d"] + 0.4, -HC - 1, HC + 1))
    return cut(a, plates(P.to_xz(unary_union(P.core_windows())), -HC - 1, HC + 1))


def upper(s, cheek):
    a = S.body_half(s, False)
    back = P.to_xz(A.leaves(-1)[1])
    b = back.intersection(L.cheek_side())
    b = unary_union([b.buffer(-2, 32).buffer(2, 32), b.intersection(O2.below(-19))])
    f0, f1 = D["cheek_floor"]
    t = fuse(plates(b, f1, 60), plates(b.intersection(L.cheek_deep()), f0, 60))
    t = S.mirror(t, s)
    return both(a, t) if cheek else cut(a, t)


def main(n):
    s = -1 if n.endswith("right") else 1
    begin(n)
    k = n.split()[0]
    b = bone(s) if k == "bone" else wood(s) if k == "wood" else core() if k == "core" else upper(s, k == "cheek")
    if s < 0 and k in ("bone", "wood"):
        occ.mirror(b, 0, 1, 0, 0)
    occ.synchronize()
    v = [occ.getMass(3, e[1]) for e in b]
    say(n, "pieces", np.round(v, 1).tolist())
    keep = [e for e, x in zip(b, v) if x > 0.02 * max(v)]
    occ.remove([e for e in occ.getEntities(3) if e not in keep], recursive=True)
    occ.synchronize()
    gmsh.model.setEntityName(3, keep[0][1], n)
    gmsh.write(OUT + n + ".brep")
    gmsh.write(OUT + n + ".step")
    r = {"mm3": round(sum(occ.getMass(3, e[1]) for e in keep), 1), "pieces": len(keep), "faces": len(gmsh.model.getEntities(2))}
    print(n, r, flush=True)
    f = P.OUT + "solids/cad.json"
    try:
        d = json.load(open(f))
    except OSError:
        d = {}
    d[n] = r
    json.dump(d, open(f, "w"), indent=1)
    if "mesh" in sys.argv:
        m = S.mesh_of(keep, 3.0, 30, 0)
        print("closed", m.is_volume, "mesh volume", round(m.volume, 1))
        m.export(OUT + f"_{n} cad.stl")
    gmsh.finalize()


if __name__ == "__main__":
    main(sys.argv[1])
