"""HANDLE-DESIGN-6: solids of links.py (OpenCASCADE through gmsh) -> option6_down.step, option6_folded.step; in scratch/handle_fold/opt6: the .glb of both and
design_down.json, design_folded.json (for ../render.py), masses in numbers.json.

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/bodies.py [part,part]
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import sys

import gmsh
import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from shapely.geometry import LineString, Point

import links as L
from links import A0, B0, A, B, D, HERE, I, M, O2, loc, near  # noqa: F401

_s = importlib.util.spec_from_file_location("o2_solids", HERE.parent / "option2" / "solids.py")
S2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S2)                                          # option 2's grip loft, plates, screws, mesher
occ, plate, cyl, cut, both, mirror, begin, mesh_of = S2.occ, S2.plate, S2.cyl, S2.cut, S2.both, S2.mirror, S2.begin, S2.mesh_of
W = I.CACHE / "opt6"
P8 = D["pin_d"]
RHO = S2.RHO
CAD = I.CACHE / "cad"                                             # HandleLeft, HandleMiddle, HandleRight out of the CAD export of 12-25 (cad_parts)
STEP = I.ROOT / "data" / "cad_exports" / "2026-12-25_CAD-RESYNC-LAST_raw" / "PX2_2026-12-25.STEP"
# name: (material, how it moves)
PARTS = {
    "body left": ("al7075", "bow"), "body right": ("al7075", "bow"), "body middle": ("al7075", "bow"), "cheek left": ("wood", "bow"), "cheek right": ("wood", "bow"),
    "bow piece": ("al7075", "bow"), "M6 left": ("screw", "bow"), "M6 middle": ("screw", "bow"), "M6 right": ("screw", "bow"),
    "pin A0": ("dowel", "short"), "pin B0": ("dowel", "long"), "pin A": ("dowel", "short"), "pin B": ("dowel", "long"),
    "short link": ("al7075", "short"), "long link left": ("al7075", "long"), "long link right": ("al7075", "long"),
    **{f"set screw {k}": ("screw", m) for k, m in (("A0", "short"), ("A", "short"), ("B0 left", "long"), ("B0 right", "long"), ("B left", "long"), ("B right", "long"))},
    "bone left": ("al7075", "handle"), "bone right": ("al7075", "handle"), "core": ("wood", "handle"), "wood left": ("wood", "handle"), "wood right": ("wood", "handle"),
    "spacer 1": ("al7075", "handle"), "spacer 2": ("al7075", "handle"), "spacer 3": ("al7075", "handle"),
    "key": ("al7075", "key"), "lever": ("al7075", "lever"), "crank pin": ("dowel", "lever"), "lever pin": ("dowel", "handle"), "lever screw": ("screw", "handle"),
    "clamp screw 1": ("screw", "handle"), "clamp screw 2": ("screw", "handle"), "clamp screw 3": ("screw", "handle"),
}
KEPT = {"body left": "HandleLeft", "body right": "HandleRight", "body middle": "HandleMiddle"}      # today's parts, redrawn below
MIRROR = {"bone right": None, "wood right": None, "long link right": "long link left"}


def fuse(a, *bs):
    for b in bs:
        a, _ = occ.fuse(a, b)
    return a


def soften(body, pick, r, name=""):
    """Round the edges pick(bbox, midpoint) chooses; smaller when the kernel refuses."""
    occ.synchronize()
    f = str(W / f"_soft{os.getpid()}.brep")
    W.mkdir(parents=True, exist_ok=True)
    gmsh.write(f)
    for k in (1.0, 0.8, 0.6, 0.4):
        occ.synchronize()
        e = []
        for _, t in gmsh.model.getEntities(1):
            lo, hi = gmsh.model.getParametrizationBounds(1, t)
            if pick(gmsh.model.getBoundingBox(1, t), gmsh.model.getValue(1, t, [(lo[0] + hi[0]) / 2])):
                e.append(t)
        try:
            v0 = sum(occ.getMass(3, b[1]) for b in body)
            new = [n for n in occ.fillet([b[1] for b in body], e, [r * k], removeVolume=True) if n[0] == 3]
            v = sum(occ.getMass(3, n[1]) for n in new)
            assert new and abs(v / v0 - 1) < 0.1
            print("round", name, len(e), "edges R", round(r * k, 2), flush=True)
            occ.synchronize()
            if len(occ.getEntities(3)) == len(new):                # alone in the model: read back, for clean numbering (a cut after a round could lose the body)
                gmsh.write(f)
                occ.remove(occ.getEntities(3), recursive=True)
                occ.synchronize()
                new = [q for q in occ.importShapes(f) if q[0] == 3]
            return new
        except Exception as err:                                   # noqa: BLE001
            print("round", name, r * k, len(e), str(err)[:90], flush=True)
            occ.remove(occ.getEntities(3), recursive=True)
            occ.synchronize()
            body = [b for b in occ.importShapes(f) if b[0] == 3]
    return body


def bow_piece(rounds=True):
    d = O2.D_
    w, o = d["base_half"], d["base_out"]
    b = fuse(plate(O2.base_side(), -w, w), plate(O2.base_side(True), w, o) + plate(O2.base_side(True), -o, -w))
    b = both(b, S2.shield())
    yi, yo = D["plate_in"], D["plate_out"]
    b = fuse(b, plate(L.ear_full(), -yo, yo, 0.01))
    fh = D.get("fin_half", yi)                                      # raised handle: 0.2 off the bones that swing past it, and no feather edge where the pocket ends
    b = fuse(b, plate(L.fin(), -fh, fh, 0.01))
    r = D["pocket_edge_r"]                                         # the pocket's end wall runs into the ears with a round
    room = plate(L.pocket(), -yi, yi, 0.005)
    room = soften(room, lambda k, m: k[4] - k[1] < 0.01 and abs(abs(m[1]) - yi) < 0.01 and np.hypot(m[0] - A0[0], m[2] - A0[1]) < 30, r, "pocket")
    b = cut(b, room)
    if rounds:
        for sg in (1, -1):
            b = fuse(b, foot_bead(sg))
    ts = d["base_t_screws"]
    for y in I.M6_Y:
        b = cut(b, S2.along_face(M.face_pt(I.M6_Z, -2), y, 30, 3.3), head_bore(M.face_pt(I.M6_Z, ts - 4.0), y, d["m6_head_d"] / 2, D.get("bore_floor_r", 0)))
    return cut(b, cyl(A0, P8, -yo - 1, yo + 1), cyl(B0, P8, -yo - 1, yo + 1))


def head_bore(o, y, r, k):
    """The M6 head's bore, as a tool; k: round at its floor (an end mill with that corner)."""
    c = S2.along_face(o, y, 40, r)
    if not k:
        return c
    occ.synchronize()
    far = lambda t: np.linalg.norm(np.array(gmsh.model.getValue(1, t, [1.0])) - [o[0], y, o[1]])
    t = min((q[1] for q in gmsh.model.getBoundary(gmsh.model.getBoundary(c, oriented=False), combined=False, oriented=False)), key=far)
    return [q for q in occ.fillet([c[0][1]], [t], [k]) if q[0] == 3]


def foot_bead(sg):
    """Round between an ear's outside and the plate, drawn as a solid: it follows the plate's rear side up to the end of the ear's top round."""
    r, yo = D["ear_foot_r"], D["plate_out"]
    g = O2.base_side(True)
    e = LineString(g.exterior.coords)
    p0, p1 = M.face_pt(D["root_z"][0] + 0.9, 9), M.face_pt(10.2, 9.0)
    s0, s1 = sorted(e.project(Point(*p)) for p in (p0, p1))
    if e.interpolate((s0 + s1) / 2).x > -320:                     # the other way round the outline
        s0, s1 = s1, s0 + e.length
    q = np.array([e.interpolate(t % e.length).coords[0] for t in np.linspace(s0, s1, 20)])
    q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    t = np.gradient(q, axis=0)
    n = np.c_[t[:, 1], -t[:, 0]] / np.linalg.norm(t, axis=1)[:, None]
    n = n if n[:, 0].mean() < 0 else -n
    w, w0 = [], None
    for i, a in enumerate(np.radians(np.linspace(0, 90, 10))):     # from the ear's face (r out from the plate) to the plate (r out from the ear)
        off, y = r * (1 - math.sin(a)) - 0.06, yo - 0.06 + r * (1 - math.cos(a))
        o = q + n * off
        pts = [occ.addPoint(x, sg * y, z) for x, z in [*o, *(q[[-1, 0]] - n[[-1, 0]] * 1.5)]]
        c = occ.addWire([occ.addSpline(pts[:20]), *[occ.addLine(pts[j], pts[(j + 1) % 22]) for j in (19, 20, 21)]])
        w.append(c)
        w0 = occ.addCurveLoop([occ.addSpline(pts[:20]), *[occ.addLine(pts[j], pts[(j + 1) % 22]) for j in (19, 20, 21)]]) if i == 0 else w0
    k = [v for v in occ.addThruSections(w, makeSolid=True, makeRuled=False) if v[0] == 3]
    k = fuse(k, S2.occ.extrude([(2, occ.addPlaneSurface([w0]))], 0, -sg * 2.0, 0)[1:2])      # 2 mm into the ear, and its top 0.4 mm below the ear.s, so that no thin strip is left there
    return both(k, plate(L.unary_union([L.ear_full(), g]).buffer(-0.4), *sorted((sg * (yo - 3), sg * (yo + r + 1)))))


def grub(c, deg, y, wall, long=0.0):
    """M3 set screw from the link's edge onto a flat of the pin: a bar along deg, from grub_in inside the pin's face outwards."""
    d = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    a = np.asarray(c) + d * (P8 / 2 - D["grub_in"] - (0.0 if long else 0.01))
    h = long or wall + D["grub_in"] + 3.0
    return [(3, occ.addCylinder(a[0], y, a[1], d[0] * h, 0, d[1] * h, D["grub_d"] / 2))]


def grubs():
    """name: (pin, direction, y, length)"""
    t = lambda p, q: math.degrees(math.atan2(*(p - q)[::-1]))
    ym = (D["long_in"] + D["long_out"]) / 2
    (g0, l0), (g1, l1) = D["grub_long"]
    o = {"set screw A0": (A0, t(A0, A), 0.0, D["grub_short"]), "set screw A": (A, t(A, A0), 0.0, D["grub_short"])}
    for n, y in (("left", ym), ("right", -ym)):
        o[f"set screw B0 {n}"], o[f"set screw B {n}"] = (B0, g0, y, l0), (B, g1, y, l1)
    return o


def pin(c, h, name):
    """Dowel with the small ground flats the set screws sit on."""
    a = cyl(c, P8, -h, h)
    for n, (p, deg, y, _) in grubs().items():
        if p is c:
            d = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
            b = [(3, occ.addBox(P8 / 2 - D["grub_in"], -1.8, -10, 5, 3.6, 20))]
            occ.rotate(b, 0, 0, 0, 0, 1, 0, -math.radians(deg))
            occ.translate(b, c[0], y, c[1])
            a = cut(a, b)
    return a


def long_link(plain=False):
    yi, yo = D["long_in"], D["long_out"]
    seg = L.long_link_path()                                       # exact lines and arcs: the rounded edges need it
    pt = [occ.addPoint(p[0], yi, p[1]) for p, _, _ in seg]
    pt.append(pt[0])
    ln = [occ.addLine(pt[i], pt[i + 1]) if c is None else occ.addCircleArc(pt[i], occ.addPoint(c[0], yi, c[1]), pt[i + 1]) for i, (_, _, c) in enumerate(seg)]
    a = [q for q in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))], 0, yo - yi, 0) if q[0] == 3]
    # the inner edge round all along: the key bends a little and would press on a sharp one
    a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yi) < 0.01, D["cam_edge_r"], "long link, inner edge")
    if not plain:                                                  # 2 mm on the outside, where the hand is
        a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yo) < 0.01, D["hand_edge_r"], "long link, hand's edge")
    a = cut(a, cyl(B0, P8, yi - 1, yo + 1), cyl(B, P8, yi - 1, yo + 1))
    return a if plain else cut(a, *[grub(p, deg, y, 9) for n, (p, deg, y, _) in grubs().items() if n.endswith("left")])


def short_link(plain=False):
    h = D["short_half"]
    a = soften(plate(L.short_link(), -h, h), lambda k, m: k[4] - k[1] < 0.01 and abs(abs(m[1]) - h) < 0.01, D["pocket_edge_r"], "short link edge")
    a = cut(a, cyl(A0, P8, -h - 1, h + 1), cyl(A, P8, -h - 1, h + 1))
    return a if plain else cut(a, *[grub(p, deg + 1.5, y, 4) for n, (p, deg, y, _) in grubs().items() if n in ("set screw A0", "set screw A")])


def bone(s, plain=False, slot=0.01):
    """plain: for the stress solves, without the rounded neck edge and the grip's oval (sharp edges and a flat grip, away from the peaks)."""
    yi, yo = D["plate_in"], D["plate_out"]
    q = L.bone(not plain)
    hollow = [plate(w, yi - 1, yo + 1) for w in L.bone_windows()] + [plate(q, yi - 1, yo + 1) for q in (L.key_slot(slot), L.bar_slot(slot))] + ([plate(L.crank_window(), yi - 1, yo + 1, 0.01)] if s > 0 else [])
    holes = [(A, P8), (B, P8), (L.PV, D["lever_pin_d"]), *[(c, D["screw_d"]) for c in L.screw_at()]]
    a = plate(q if plain else L.bone(True, False), yi, yo, 0.01)
    if not plain:                                                  # in the grip the oval trims it; the neck stays flat
        z, out = L.neck_zone().buffer(-0.5), L.bone(True, False).exterior
        a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yo) < 0.01 and z.contains(Point(m[0], m[2])) and out.distance(Point(m[0], m[2])) < 0.05, D["neck_edge_r"], "neck edge")
        far = [(3, occ.addBox(-420, yi - 1, -200, 220, yo - yi + 2, 200 + I.CHEEK_CUT_Z + 0.5))]
        far = cut(far, plate(L.neck_zone(), yi - 2, yo + 2))
        a = cut(a, cut(far, grip_loft()), cyl(A0, 2 * (D["ear_low_r"] + D["ear_gap"]), yi - 1, yo + 1))
    a = cut(a, *hollow, *[cyl(c, d, yi - 1, yo + 1) for c, d in holes])
    z, i = L.key_slot(slot).exterior, L.bar_slot(slot).exterior    # the slots' edges round where the key bends onto them: the first bar's outside, the second bar's inside
    a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and min(abs(m[1] - yo), abs(m[1] - yi)) < 0.01 and z.distance(Point(m[0], m[2])) < 0.03, D["slot_edge_r"], "key slot's edges")
    a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yi) < 0.01 and i.distance(Point(m[0], m[2])) < 0.03, D["slot_edge_r"], "bar slot's inner edge")
    return mirror(a, s)


def barrel(c, r, h):
    """the wheel that leaves the second bar's top round both ways: radius r at |y| = m, falling away sideways with radius q; level between the bones"""
    q, m = D["bar2_barrel"]
    yi = D["plate_in"]
    at = lambda k, y: occ.addPoint(c[0] - L.V[0] * k, y, c[1] - L.V[1] * k)      # drawn on the far side, so the seam is nowhere near the bar
    k = lambda y: r - q + math.sqrt(q * q - (abs(y) - m) ** 2)
    arc = lambda s, y0, y1: occ.addCircleArc(p[y0 * s], at(r - q, s * m), p[y1 * s])
    p = {y: at(k(y), y) for y in (-h, -yi, yi, h)}
    a0, a1 = at(0, -h), at(0, h)
    w = [occ.addLine(a0, p[-h]), arc(-1, h, yi), occ.addLine(p[-yi], p[yi]), arc(1, yi, h), occ.addLine(p[h], a1), occ.addLine(a1, a0)]
    return [e for e in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(w)]))], c[0], 0, c[1], 0, 1, 0, 2 * math.pi) if e[0] == 3]


def key():
    """Two cross bars and the rod in one piece."""
    yi, yo, h = D["plate_in"], D["long_out"], D["rod_half"]
    a = plate(L.rod(), -h, h)
    for s in (1, -1):
        a = fuse(a, plate(L.key_mid(), *sorted((s * h, s * D["long_in"]))), plate(L.bar_mid(), *sorted((s * h, s * D["bar_out"]))))
        a = fuse(a, plate(L.key_end(), *sorted((s * D["long_in"], s * yo))))
    if D["key_foot_r"]:                                            # HANDLE-GRIP: the inside corner where the first bar's rear face stands on the rod was sharp; 161 MPa at the round in the folded knock
        z, u1 = L.key_mid().exterior, D["key_tip"] + D["key_len"]
        rear = lambda k, m: k[4] - k[1] < 0.01 and abs(abs(m[1]) - h) < 0.01 and z.distance(Point(m[0], m[2])) < 0.02 and u1 - 1.5 < (np.array([m[0], m[2]]) - B) @ L.U and L.rod().buffer(-0.05).contains(Point(m[0], m[2]))
        a = soften(a, rear, D["key_foot_r"], "key, foot of the first bar")
    if D["bar2_crown"]:                                            # HANDLE-GRIP: the second bar's top slightly domed, over bars and nose: a flat top pressed on its end (409 MPa in the bone), and one level sideways on the start of the slot's round
        (r, u), (u0, u1, _, t1), y = D["bar2_crown"], D["bar"], D["long_in"]
        c = L.loc(u, t1 - 0.003 - r)                               # 0.003: under the tops of both plates, whose fitted outlines differ by 0.001
        a = cut(a, cut(plate(L.rect(u0 - 1, u1 + 1, t1 - 2.0, t1 + 1.0), -y, y), barrel(c, r, y + 1) if D["bar2_barrel"] else cyl(c, 2 * r, -y - 1, y + 1)))
    return cut(a, plate(L.crank_slot(), -h - 1, h + 1))


def lever():
    y0, y1 = D["lever_y"]
    a = fuse(plate(L.lever(), y0, y1), plate(L.pad(), y1 - 0.1, D["pad_y"]))
    a = soften(a, lambda q, m: q[4] - q[1] < 0.01 and abs(m[1] - D["pad_y"]) < 0.01, 1.2, "pad")
    return cut(a, cyl(L.PV, D["lever_pin_d"], y0 - 1, y1 + 1), cyl(L.PC, D["crank_pin_d"], y0 - 1, y1 + 1))


def core():
    h = D["core_half"]
    a = both(plate(L.core(), -h, h, 0.02), grip_loft())
    return cut(a, *[cyl(c, D["spacer_d"] + 0.3, -h - 1, h + 1) for c in L.screw_at()], cyl(L.PV, D["lever_pin_d"] + 0.4, -h - 1, h + 1))


# front edge v of the ovals that trim the bow body, by u: 1 to 20 mm wider in front than the grip's, so that they cut the back and sides only and today's front corner stays whole
BODY_FRONT = ((-26, 50.0), (-16, 46.0), (-11, 43.0), (-6, 41.2), (-2, 40.7), (3, 40.3), (12, 39.6))


def grip_loft(body=False):
    """Squared ovals from the bow body down the grip (option 2's, more of them where the shape flares into the body); the butt rounded off.
    body: the wider ones that trim the bow body."""
    front = PchipInterpolator(*zip(*BODY_FRONT))
    r, end = O2.D_["butt_round"], O2.D_["butt_u"]
    st = [(u, 0.0) for u in (-26, -21, -18, -16, -13.5, -11, -8.5, -6, -4, -2, 0.5, 3, 6, 9, 12, 18, 25, 35, 45, 55, 65, 75, 85, 95, 105, end - r - 3, end - r)]
    st += [(end - r + r * math.sin(a), r * (1 - math.cos(a))) for a in np.radians((20, 40, 58, 74))]
    wires = []
    for u, off in st:
        v0, v1, b, n = O2.grip_at(u)
        v1 = float(front(u)) if body and u < BODY_FRONT[-1][0] else v1
        c, a, b = (v0 + v1) / 2, (v1 - v0) / 2 - off, b - off
        pts = []
        for t in np.linspace(0, 2 * math.pi, 48, endpoint=False):
            ct, s = math.cos(t), math.sin(t)
            k = (abs(ct) ** n + abs(s) ** n) ** (-1 / n)
            x, z = I.g(u, c + a * k * ct)
            pts.append(occ.addPoint(x, b * k * s, z))
        wires.append(occ.addWire([occ.addSpline(pts[:25]), occ.addSpline(pts[24:] + pts[:1])]))
    return [e for e in occ.addThruSections(wires, makeSolid=True, makeRuled=False) if e[0] == 3]


def outer_wood(s):
    yo, zt = D["plate_out"], O2.D_["wood_top_z"]
    a = both(grip_loft(), [(3, occ.addBox(-420, yo, -200, 220, 30, 200 + zt))])
    a = cut(a, *[plate(q, yo - 1, 40) for g in (L.wood_window(s), L.front_corner(0.0)) for q in L.parts(g)])
    if s > 0:
        c = L.TAB                                                  # a hollow for the thumb round the pad
        a = cut(a, [(3, occ.addSphere(c[0], D["scoop_y"] + D["scoop_r"], c[1] - 4.0, D["scoop_r"]))], *[cyl(q, D["screw_head_d"] + 0.6, yo - 1, 40) for q in L.screw_at()])
    else:
        a = cut(a, *[cyl(q, D["screw_d"] + 0.5, yo - 1, 11.2) for q in L.screw_at()])
    return mirror(a, s)


# ---- the bow body above the grip: today's HandleLeft, HandleRight, HandleMiddle, their lower part redrawn
def cad_parts():
    """The three parts out of the CAD export, once."""
    if (CAD / "HandleRight.brep").exists():
        return
    CAD.mkdir(parents=True, exist_ok=True)
    begin("cad")
    occ.importShapes(str(STEP))
    occ.synchronize()
    names = {gmsh.model.getEntityName(3, t).split("/")[-1]: t for _, t in gmsh.model.getEntities(3)}
    vol = {}
    for n in KEPT.values():
        vol[n] = occ.getMass(3, names[n])
    keep = [names[n] for n in KEPT.values()]
    occ.remove([e for e in occ.getEntities(3) if e[1] not in keep], recursive=True)
    occ.synchronize()
    gmsh.write(str(CAD / "three.brep"))
    gmsh.finalize()
    for n in KEPT.values():
        begin(n)
        v = [e for e in occ.importShapes(str(CAD / "three.brep")) if e[0] == 3]
        k = min(v, key=lambda e: abs(occ.getMass(3, e[1]) - vol[n]))
        occ.remove([e for e in v if e != k], recursive=True)
        occ.synchronize()
        gmsh.write(str(CAD / f"{n}.brep"))
        gmsh.finalize()


def cad(n):
    a = [e for e in occ.importShapes(str(CAD / f"{n}.brep")) if e[0] == 3]
    if I.LIFT:                                                     # the raised handle's frame: the bow comes down
        occ.translate(a, 0, 0, -I.LIFT)
    return a


def above(z):
    return [(3, occ.addBox(-460, -80, z, 320, 160, 200))]


def outside_flow():
    """Everything below the oval at u -26 that lies outside the ovals carried on upwards."""
    o = I.g(-26.0, 0)
    a = [(3, occ.addBox(-200, -80, -150, 400, 160, 150))]          # its top face is turned into the oval's plane
    t = math.atan2(I.NRM[1], I.NRM[0])
    occ.rotate(a, 0, 0, 0, 0, 1, 0, -t)
    occ.translate(a, o[0], 0, o[1])
    return cut(a, grip_loft(body=True))


def body_half(s, wood=True):
    a = both(cad("HandleLeft" if s > 0 else "HandleRight"), above(I.CHEEK_CUT_Z))
    a = cut(a, outside_flow())
    return cut(a, cheek_tool(s)) if wood else a


def cheek_tool(s, less=0.0):
    f0, f1 = D["cheek_floor"]
    r = lambda a, y: a
    a = fuse(plate(L.cheek_side(), f1, 60), plate(L.cheek_deep(), f0, 60))
    return mirror(r(a, 0), s)


def cheek(s):
    a = both(cad("HandleLeft" if s > 0 else "HandleRight"), above(I.CHEEK_CUT_Z))
    a = both(cut(a, outside_flow()), cheek_tool(s))
    return a


def body_middle():
    a = both(cad("HandleMiddle"), above(L.TOP_Z))
    h = D["tongue_half"]
    q = L.tongue(True)
    if L.I.LIFT:                                                  # its back never stands behind the bow's own back face
        f = O2.M.face_pt
        q = L.big(q.intersection(L.Polygon([f(-60, -0.02), f(40, -0.02), f(40, -90), f(-60, -90)])))
    return fuse(a, plate(q, -h, h, 0.004))


def make(n):
    s = -1 if n.endswith("right") else 1
    h1, h2 = D["pin_short_len"] / 2, D["pin_long_len"] / 2
    y1 = D["lever_y"][1]
    if n.startswith("M6"):
        return S2.m6({"left": 15.0, "middle": 0.0, "right": -15.0}[n.split()[-1]])
    if n.startswith("body"):
        return body_middle() if n.endswith("middle") else body_half(s)
    if n.startswith("cheek"):
        return cheek(s)
    if n.startswith("spacer"):
        h = (D["plate_in"] - 0.0)
        return cut(cyl(L.screw_at()[int(n[-1]) - 1], D["spacer_d"], -h, h), cyl(L.screw_at()[int(n[-1]) - 1], D["screw_d"] + 0.2, -h - 1, h + 1))
    if n.startswith("set screw"):
        p, deg, y, l = grubs()[n]
        return grub(p, deg, y, 0, l)
    if n.startswith("clamp"):
        c, y = L.screw_at()[int(n[-1]) - 1], D["plate_out"]
        return fuse(S2.screw_head(c, y, D["screw_head_d"], D["screw_head_h"], 3.4), cyl(c, D["screw_d"], y - 20.0, y))
    return {"bow piece": bow_piece, "pin A0": lambda: pin(A0, h1, n), "pin A": lambda: pin(A, h1, n), "pin B0": lambda: pin(B0, h2, n), "pin B": lambda: pin(B, h2, n),
            "short link": short_link, "long link left": long_link, "bone left": lambda: bone(1), "bone right": lambda: bone(-1), "core": core, "wood left": lambda: outer_wood(1), "wood right": lambda: outer_wood(-1),
            "key": key, "lever": lever, "crank pin": lambda: cyl(L.PC, D["crank_pin_d"], y1 - 16.0, y1), "lever pin": lambda: cyl(L.PV, D["lever_pin_d"], y1 - 20.0, y1),
            "lever screw": lambda: S2.screw_head(L.PV, y1 + 0.02, 9.0, 2.2, 2.5)}[n]()


def parts_run(only=None):
    W.mkdir(parents=True, exist_ok=True)
    f = W / "volumes.json"
    vol = json.loads(f.read_text()) if f.exists() else {}
    for n in PARTS:
        src = MIRROR.get(n)
        if only and n not in only and src not in only:
            continue
        begin(n)
        if src:
            b = [e for e in occ.importShapes(str(W / f"{src}.brep")) if e[0] == 3]
            occ.mirror(b, 0, 1, 0, 0)
        else:
            b = make(n)
        occ.synchronize()
        v = [occ.getMass(3, e[1]) for e in b]
        if len(b) > 1:                                             # crumbs of a boolean
            print(n, "pieces, mm3", np.round(v, 2).tolist(), flush=True)
            assert sorted(v)[-2] < 0.02 * max(v), (n, "falls apart", v)
            b, v = [b[int(np.argmax(v))]], [max(v)]
        occ.remove([e for e in occ.getEntities(3) if e not in b], recursive=True)
        gmsh.write(str(W / f"{n}.brep"))
        m = mesh_of(b, *((2.0, 48, 0) if "wood" in n or "bone" in n or "cheek" in n else ()))
        gmsh.finalize()
        ok = m.is_volume and abs(m.volume / v[0] - 1) < 0.01
        m.export(W / f"{n}.stl")
        vol = json.loads(f.read_text()) if f.exists() else {}
        vol[n] = v[0]
        f.write_text(json.dumps(vol))
        print(f"{n:16s} {v[0]:9.1f} mm3  {v[0] * RHO[PARTS[n][0]]:6.1f} g  mesh {len(m.faces):6d} {'ok' if ok else 'BAD ' + str(m.volume)}", flush=True)
    return vol


def turn(p, rad, shift=(0.0, 0.0)):
    """4x4: turn by rad (ccw in the side view, x right, z up) about p, then shift."""
    c, s = math.cos(rad), math.sin(rad)
    T = np.eye(4)
    T[0, 0], T[0, 2], T[2, 0], T[2, 2] = c, -s, s, c
    q = np.array(p) - np.array([c * p[0] - s * p[1], s * p[0] + c * p[1]]) + np.array(shift)
    T[0, 3], T[2, 3] = q
    return T


def where(kind, s, pull=0.0):
    x, th, a, b = L.pose(s)
    H = turn(A, th, x - A)
    if kind == "bow":
        return np.eye(4)
    if kind == "short":
        return turn(A0, a)
    if kind == "long":
        return turn(B0, b)
    if kind == "key":
        K = np.eye(4)
        K[0, 3], K[2, 3] = L.U * pull
        return H @ K
    if kind == "lever":
        return H @ turn(L.PV, math.radians(L.lever_turn(pull)))
    return H


def assemble():
    import knurl as K
    for s, tag in ((0, "down"), (1, "folded")):
        sc = trimesh.Scene()
        for n, (_, k) in PARTS.items():
            sc.add_geometry(trimesh.load(W / f"{n}.stl").apply_transform(where(k, s)), node_name=n, geom_name=n)
        sc.export(W / f"option6_{tag}.glb")
        begin(tag)
        for n, (_, k) in PARTS.items():
            b = [e for e in occ.importShapes(str(W / f"{n}.brep")) if e[0] == 3]
            occ.affineTransform(b, where(k, s).flatten().tolist())
            occ.synchronize()
            gmsh.model.setEntityName(3, b[0][1], n)
        for sg in (1, -1):                                         # the borders of the knurl as curves beside the wood
            for z in K.zones(sg > 0):
                c = np.array(z.simplify(0.05).exterior.coords[:-1])
                p = [occ.addPoint(*(where("handle", s) @ [*np.insert(I.g(*q), 1, sg * 15.0), 1.0])[:3]) for q in c]
                e = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
                occ.addWire(e)
        occ.synchronize()
        gmsh.write(str(HERE / f"option6_{tag}.step"))
        gmsh.finalize()
        ps = [{"mesh": f"option6_{tag}.glb", "node": n, "material": m, "group": "fixed"} for n, (m, _) in PARTS.items()]
        (W / f"design_{tag}.json").write_text(json.dumps({"title": f"Option 6, {tag}", "pivot": list(I.PIVOT), "fold_deg": 0.0, "parts": ps}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    cad_parts()
    v = parts_run(sys.argv[1].split(",") if len(sys.argv) > 1 else None)
    if set(v) >= set(PARTS):
        assemble()
        f = HERE / "numbers.json"
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        g = {n: round(v[n] * RHO[PARTS[n][0]], 1) for n in PARTS}
        wood = sum(m for n, m in g.items() if PARTS[n][0] == "wood")
        d["mass_g"] = {**g, "total": round(sum(g.values())), "without_wood": round(sum(g.values()) - wood), "goes_away_today": 343, "option_2": 336}
        f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(d["mass_g"]["total"], "g, without wood", d["mass_g"]["without_wood"])
