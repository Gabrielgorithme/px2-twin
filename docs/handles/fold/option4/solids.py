"""HANDLE-DESIGN-4: the shapes of shapes.py as true solids (OpenCASCADE through gmsh).
Writes model/bolster_down.step, bolster_folded.step, bolster.glb (down), design.json for ../render.py and model/parts.json.
Run: python docs/handles/fold/option4/solids.py"""
from __future__ import annotations

import json
import math
import sys
import time

import gmsh
import numpy as np
import trimesh

import shapes as S
from shapes import I, M, P

T0 = time.time()
OUT = S.HERE / "model"
TMP = I.ROOT / "scratch" / "opt4"
RHO = {"al7075": 2.81e-3, "steel": 7.85e-3, "dowel": 7.85e-3, "screw": 7.85e-3, "wood": 0.64e-3, "spring": 7.85e-3, "iglidur": 0.0}
occ = gmsh.model.occ
FOLD_STOP = (3.0, 9.2)                       # stop screws: height on the base's face, |y|


def log(*a):
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


def vol(b):
    return sum(occ.getMass(3, e[1]) for e in b)


def prism(q, y0, y1, tidy=0.003):
    b, _ = M.occ_plate(occ, q, y0, y1, tidy)
    assert abs(vol(b) - q.area * (y1 - y0)) < 0.004 * q.area * (y1 - y0) + 1, ("prism", vol(b), q.area * (y1 - y0))
    return b


def cyl(c, y0, y1, d):
    return [(3, occ.addCylinder(c[0], y0, c[1], 0, y1 - y0, 0, d / 2))]


def rod(z, y, a, b, d):
    """Cylinder square to the inclined rear face, from a to b mm out of it."""
    o = M.face_pt(z, a)
    return [(3, occ.addCylinder(o[0], y, o[1], M.N[0] * (b - a), 0, M.N[1] * (b - a), d / 2))]


def cut(a, *bs):
    for b in bs:
        a, _ = occ.cut(a, b)
    return a


def fuse(a, b):
    r, _ = occ.fuse(a, b)
    return r


def common(a, b, keep=False):
    r, _ = occ.intersect(a, b, removeObject=True, removeTool=not keep)
    return r


def grip_body():
    """The rounded grip: closed splines across the grip, lofted along it."""
    wires = []
    for u in (-30, -14, 0, 6, 12, 17, 22, 28, 36, 45, 62, 80, 98, 110, 118, S.U_END):
        n, w = S.exponent(u), S.half_width(u)
        c, a = float(S.fb(u) + S.ff(u)) / 2, float(S.ff(u) - S.fb(u)) / 2
        pts = []
        for t in np.linspace(0, 2 * math.pi, 48, endpoint=False):
            p, q = math.cos(t), math.sin(t)
            x, z = I.g(u, c + a * math.copysign(abs(p) ** (2 / n), p))
            pts.append(occ.addPoint(x, w * math.copysign(abs(q) ** (2 / n), q), z))
        wires.append(occ.addWire([occ.addBSpline(pts + pts[:1])]))
    b = [e for e in occ.addThruSections(wires, makeSolid=True, makeRuled=False) if e[0] == 3]
    x0, x1 = -262.0, -200.0
    b = cut(b, [(3, occ.addBox(-420, -40, S.CUT - .5, 300, 80, 80))])
    corner = S.box(x0, -52, x1, 0).intersection(S.box(-400, -300, -100, S.CUT - .5)).difference(S.grip_outline())      # R_TOP
    for q in getattr(corner, "geoms", [corner]):
        if q.area > 3 and q.bounds[3] > S.CUT - 1:
            b = cut(b, prism(q.buffer(0.0), -40, 40, .02))
    assert len(b) == 1, len(b)
    return b


def flat_edges(b, y, longer=0.0):
    """Edges of the solid that lie in the plane y, longest first."""
    occ.synchronize()
    es = []
    for _, t in gmsh.model.getBoundary(gmsh.model.getBoundary(b, combined=False, oriented=False), combined=False, oriented=False):
        x = occ.getBoundingBox(1, t)
        if abs(x[1] - y) < 1e-3 and abs(x[4] - y) < 1e-3 and occ.getMass(1, t) > longer:
            es.append((occ.getMass(1, t), t))
    return [t for _, t in sorted(set(es), reverse=True)]


def round_edges(b, y, r, longer=0.0):
    """Round every edge in the plane y; if that fails together, one by one the edges longer than `longer`."""
    v0 = vol(b)

    def go(b, es):
        try:
            q = occ.fillet([b[0][1]], es, [r], removeVolume=False)
        except Exception:                                    # noqa: BLE001
            return None
        try:
            occ.synchronize()
        except Exception:                                    # noqa: BLE001  (a broken face: throw this try away)
            occ.remove(q, recursive=True)
            return None
        if len(q) == 1 and 0.8 * v0 < vol(q) < vol(b) - 1e-6:
            occ.remove(b, recursive=True)
            return q
        return None
    q = go(b, flat_edges(b, y))
    if q or not longer:
        assert q, "edges not rounded"
        return q
    done = 0
    for i in range(12):
        es = flat_edges(b, y, longer)
        hit = next((q for q in (go(b, [e]) for e in es) if q), None)
        if hit is None:
            break
        b, done = hit, done + 1
    log("edges rounded one by one:", done)
    return b


def plate(side, body, plain=False):
    """One 7075 plate, drawn on the left (y > 0). plain: without rounded edges, for the stress solve."""
    full = S.plate()
    above, below = S.joint(-1), S.joint(1)
    # neck: flat, 6 mm; ends inside the grip, under the oval's surface
    n2 = S.biggest(full.difference(S.Polygon([I.g(27, -30), I.g(27, 80), I.g(150, 80), I.g(150, -30)])))
    n2 = S.biggest(n2.difference(S.Polygon([I.g(-40, 24), I.g(-40, 80), I.g(60, 80), I.g(60, 24)])))
    n2 = S.biggest(n2.buffer(-2, 48).buffer(4, 48).buffer(-2, 48)) if not plain else n2
    a = prism(n2, S.PLATE_IN, S.PLATE_OUT, .03)
    if not plain:
        a = round_edges(a, S.PLATE_OUT, 1.5, longer=3.0)
    g_up = common(common(occ.copy(body), prism(above.intersection(S.box(-420, -300, -150, 60)), S.PLATE_IN, 20)), prism(full.buffer(.0), S.PLATE_IN - 1, 21, .01))
    g_lo = common(occ.copy(body), prism(below.intersection(S.box(-420, -300, -150, 60)), S.PLATE_IN, S.SCALE_Y))
    a = fuse(fuse(a, g_up), g_lo)
    holes = [cyl(P, 0, 30, 8.0), cyl(S.at(S.DOWEL_R), 0, 30, S.DOWEL_D)] + [cyl(I.g(*q), 0, 30, 5.3) for q in S.SCREWS]
    win = S.LineString([I.g(70, 19.5), I.g(88, 19.5)]).buffer(11.0, 32)
    # groove: R1 along its floor (6 mm end mill with a 1 mm corner radius); the bolt's ribs have a 1.1 mm chamfer there
    tool = round_edges(prism(S.groove(), 0, S.RIB_Y + .1, .01), S.RIB_Y + .1, 1.0)
    a = cut(a, tool, *holes, prism(win, 0, 30))
    # hidden pocket in the shoulder, 3 mm of wall outside; milled with the groove
    horn = S.biggest(S.grip_outline(12.0).buffer(-5).difference(S.joint(1)).difference(S.groove().buffer(4.0)).buffer(-3).buffer(3))
    a = cut(a, prism(S.Point(P).buffer(7.25, 48), S.EYE_Y, 30))
    a = cut(a, prism(horn, 0, S.EYE_Y - 2.7, .02))
    if side == "left":
        a = cut(a, prism(S.slot(), 0, 30), prism(S.scoop(), S.EYE_Y, 30))
    assert len(a) == 1, (side, len(a))
    return a


def scale(side, body):
    a = common(occ.copy(body), prism(S.joint(1).intersection(S.box(-420, -300, -150, 60)), S.SCALE_Y, 20))
    for q in S.SCREWS:
        a = cut(a, cyl(I.g(*q), 0, 30, 5.3), cyl(I.g(*q), 12.2, 30, 9.2))
    assert len(a) == 1
    return a


def mount():
    """Base plate, screw land and hub in one piece; tapers towards the bottom so that a cutter reaches the notches."""
    y = I.PLATE_Y
    soft = lambda q: S.biggest(q.buffer(1.5, 32).buffer(-1.5, 32))          # step to the screw land R1.5
    b = fuse(prism(soft(M.base()), -y, y), fuse(prism(soft(M.base(y=24)), y - .01, 23.5), prism(soft(M.base(y=24)), -23.5, -y + .01)))
    r = lambda yy, z, out: (M.face_pt(z, out)[0], yy, M.face_pt(z, out)[1])
    for s in (1, -1):                                    # shield shape seen from behind
        pts = [(23.6, 9.0), (15.0, -8.0), (30.0, -8.0), (30.0, 9.0)]
        p = [occ.addPoint(*r(s * a, z, -20)) for a, z in pts]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(i, j) for i, j in zip(p, p[1:] + p[:1])])])
        b = cut(b, [e for e in occ.extrude([(2, f)], M.N[0] * 60, 0, M.N[1] * 60) if e[0] == 3])
    b = fuse(b, prism(S.hub(), -S.HUB_Y, S.HUB_Y))
    b = cut(b, cyl(P, -30, 30, 8.0))
    for yy in I.M6_Y:
        b = cut(b, rod(I.M6_Z, yy, -2, 40, 6.6), rod(I.M6_Z, yy, M.SCREW_T - 4, 40, 11.0))
    for s in (1, -1):
        b = cut(b, rod(FOLD_STOP[0], s * FOLD_STOP[1], -2, 40, 5.0))
    assert len(b) == 1, len(b)
    return b


def bolt():
    q = S.bolt()
    rib = S.biggest(q.difference(S.Point(P).buffer(S.ROOT, 96)))
    thin = S.biggest(rib.buffer(-1.1))
    b = prism(q, -S.HUB_Y, S.HUB_Y)
    for s in (1, -1):                                  # the 1.1 chamfer drawn as a step
        b = fuse(b, prism(rib, *sorted((s * (S.HUB_Y - .01), s * (S.RIB_Y - 1.1)))))
        b = fuse(b, prism(thin, *sorted((s * (S.RIB_Y - 1.11), s * S.RIB_Y))))
    return cut(b, cyl(S.at(S.STUD_R), -3, 30, S.STUD_D))


def pad():
    y0, y1 = S.PAD_Y
    b = prism(S.pad(), y0, y1)
    lip = S.biggest(S.pad(-.2).intersection(S.strip(S.PAD[1] + 1.5, S.PAD[1] + 9, 9)))      # ridge the thumb pushes on, level with the rim
    b = fuse(b, prism(lip, y1 - .3, S.HALF_W - .2))
    for r in (S.PAD[0] - 2, S.PAD[0] + 1, S.PAD[0] + 4, S.PAD[0] + 7):
        b = cut(b, prism(S.strip(r, r + 1.2, 3.6), y1 - .5, y1 + 2))
    return b


def pivot():
    """Shoulder screw 8 x 25 (ISO 7379, M6 thread) with a thin nut: it keeps the plates from walking apart."""
    y = S.EYE_Y + .3
    b = fuse(cyl(P, -y, y, 8.0), cyl(P, -y - 5.5, -y, 13.0))
    b = cut(b, cyl(P, -y - 6, -y - 3, 5.5))
    b = fuse(b, cyl(P, y, y + 5.0, 6.0))
    six = S.Polygon([P + 5.77 * np.array([math.cos(a), math.sin(a)]) for a in np.arange(6) * math.pi / 3])
    return fuse(b, prism(six, y, y + 3.2))


def build(plain=False):
    """[(name, group, material, solid, release)]"""
    body = grip_body()
    log("grip body")
    d = [float(S.D[0] * S.TRAVEL), 0.0, float(S.D[1] * S.TRAVEL)]
    left = plate("left", body, plain)
    log("left plate")
    right = plate("right", body, plain)
    log("right plate")
    occ.mirror(right, 0, 1, 0, 0)
    out = [("mount", "fixed", "al7075", mount()), ("plate left", "moving", "al7075", left), ("plate right", "moving", "al7075", right)]
    if plain:
        return out + [("bolt", "latch", "al7075", bolt(), d)]
    log("mount")
    sl, sr = scale("left", body), scale("right", body)
    occ.mirror(sr, 0, 1, 0, 0)
    log("scales")
    tail = S.Polygon([I.g(-60, -80), I.g(-60, 6), I.g(27, 6), I.g(27, -80)])          # the strip under the bolt, flat edged
    kern = common(occ.copy(body), prism(S.biggest(S.core().difference(tail)), -S.PLATE_IN, S.PLATE_IN, .02))
    log("core, grip part", len(kern))
    kern = fuse(kern, prism(S.biggest(S.core().intersection(tail)), -S.PLATE_IN, S.PLATE_IN, .02))
    log("core, strip", len(kern))
    kern = cut(kern, *[cyl(I.g(*q), -20, 20, 5.3) for q in S.SCREWS], cyl(S.at(S.DOWEL_R), -20, 20, 5.2))
    log("core")
    out += [("wood left", "moving", "wood", sl), ("wood right", "moving", "wood", sr), ("wood core", "moving", "wood", kern),
            ("folding pin", "fixed", "screw", pivot()),
            ("spring dowel", "moving", "dowel", cyl(S.at(S.DOWEL_R), -S.PLATE_OUT, S.EYE_Y - .1, S.DOWEL_D)),
            ("bolt", "latch", "al7075", bolt(), d), ("stud", "latch", "dowel", cyl(S.at(S.STUD_R), -3, S.PAD_Y[0], S.STUD_D), d),
            ("thumb pad", "latch", "steel", pad(), d)]
    mark = S.pad(-.5)
    mark = S.biggest(mark.difference(S.affinity.translate(mark, *(S.D * 4))).difference(S.slot()))
    out.append(("yellow mark", "moving", "iglidur", prism(mark, S.EYE_Y, S.EYE_Y + .1, .01)))
    for i, q in enumerate(S.SCREWS):
        c = I.g(*q)
        for s, k in ((1, "left"), (-1, "right")):
            h = cut(cyl(c, 12.2, 14.4, 8.9), cyl(c, 13.0, 16, 3.4)) if s > 0 else cut(cyl(c, -14.4, -12.2, 8.9), cyl(c, -16, -13.0, 3.4))
            if s > 0:
                h = fuse(h, cyl(c, -12.2, 12.3, 5.0))
            out.append((f"M5 {i + 1} {k}", "moving", "screw", h))
    for yy in I.M6_Y:
        h = cut(rod(I.M6_Z, yy, M.SCREW_T - 4, M.SCREW_T + 2, 10.0), rod(I.M6_Z, yy, M.SCREW_T - 1, M.SCREW_T + 4, 5.4))
        out.append((f"M6 {yy:+.0f}", "fixed", "screw", fuse(h, rod(I.M6_Z, yy, -12, M.SCREW_T - 3.9, 6.0))))
    for s, k in ((1, "left"), (-1, "right")):
        out.append((f"stop screw {k}", "fixed", "screw", rod(FOLD_STOP[0], s * FOLD_STOP[1], 1.0, M.BASE_T, 5.0)))
    occ.remove(body, recursive=True)
    return out


def mesh_of(solid):
    occ.synchronize()
    fs = sorted({abs(t) for d, t in gmsh.model.getBoundary(solid, combined=False)})
    return fs


def main():
    OUT.mkdir(exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    info, sc, parts = {}, trimesh.Scene(), []
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    ps = build()
    occ.synchronize()
    keep = {t for p in ps for _, t in p[3]}
    extra = [e for e in occ.getEntities(3) if e[1] not in keep]
    assert not extra, extra
    for dim in (2, 1, 0):                                # construction leftovers
        gmsh.model.occ.remove([e for e in occ.getEntities(dim) if not gmsh.model.getAdjacencies(*e)[0].size and dim < 3], False)
    occ.synchronize()
    for p in ps:
        v = vol(p[3])
        info[p[0]] = {"group": p[1], "material": p[2], "mm3": round(v, 1), "g": round(v * RHO[p[2]], 1), "bodies": len(p[3])}
        for e in p[3]:
            gmsh.model.setEntityName(3, e[1], p[0])
    gmsh.write(str(OUT / "bolster_down.step"))
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 5)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.2)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    log("step written")
    for alg, curv, small in ((6, 40, .2), (5, 40, .2), (6, 32, .15), (1, 36, .2), (5, 24, .3), (1, 24, .1)):
        try:                                             # a closed face now and then refuses one setting
            gmsh.option.setNumber("Mesh.Algorithm", alg)
            gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curv)
            gmsh.option.setNumber("Mesh.MeshSizeMin", small)
            gmsh.model.mesh.generate(2)
            break
        except Exception as e:                           # noqa: BLE001
            log("meshing again:", e)
            gmsh.model.mesh.clear()
    else:
        raise SystemExit("not meshed")
    log("meshed")
    nt, nc, _ = gmsh.model.mesh.getNodes()
    lut = np.zeros(int(nt.max()) + 1, int)
    lut[nt.astype(int)] = np.arange(len(nt))
    xyz = nc.reshape(-1, 3)
    for p in ps:
        tri = []
        for f in mesh_of(p[3]):
            _, _, en = gmsh.model.mesh.getElements(2, f)
            tri += [lut[np.asarray(e, int)].reshape(-1, 3) for e in en]
        t = np.vstack(tri)
        m = trimesh.Trimesh(xyz, t, process=True)
        m.remove_unreferenced_vertices()
        m.fix_normals()
        err = abs(m.volume) / (info[p[0]]["mm3"] or 1) - 1
        info[p[0]]["mesh_vs_solid_pct"] = round(float(100 * err), 2)
        info[p[0]]["closed"] = bool(m.is_watertight)
        sc.add_geometry(m, node_name=p[0], geom_name=p[0])
        q = {"mesh": "model/bolster.glb", "node": p[0], "material": p[2], "group": p[1]}
        if len(p) > 4:
            q["release"] = {"shift": p[4]}
        parts.append(q)
    sc.export(OUT / "bolster.glb")
    for p in ps:
        if p[1] != "fixed":
            occ.rotate(p[3], P[0], 0, P[1], 0, 1, 0, math.radians(I.FOLD))
    gmsh.model.mesh.clear()
    occ.synchronize()
    gmsh.write(str(OUT / "bolster_folded.step"))
    gmsh.finalize()
    mass = lambda f: round(sum(v["g"] for v in info.values() if f(v)), 0)
    tot = {"all_g": mass(lambda v: True), "moving_g": mass(lambda v: v["group"] != "fixed"), "metal_plates_g": info["plate left"]["g"] + info["plate right"]["g"]}
    (OUT / "parts.json").write_text(json.dumps({"mass": tot, "parts": info}, indent=1) + "\n", encoding="utf-8", newline="\n")
    (S.HERE / "design.json").write_text(json.dumps({"title": "Option 4, Bolster", "pivot": list(I.PIVOT), "fold_deg": I.FOLD, "parts": parts}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(tot)
    for k, v in info.items():
        print(k, v)


if __name__ == "__main__":
    main()
