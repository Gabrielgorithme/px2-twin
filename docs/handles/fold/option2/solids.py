"""HANDLE-DESIGN-2: the solids of shape.py through OpenCASCADE (gmsh): option2_down.step, option2_folded.step, option2.glb, design.json,
masses, and overlap checks of the 3D bodies over the whole motion (numbers.json).

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/solids.py [part,part]
"""
from __future__ import annotations

import json
import math
import sys

import gmsh
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from shape import D_, DIM, DV, HERE, I, M, P, at, base_side, below, bolt_room, bolt_side, bone_side, bone_windows, core_side, folded, front_rib, girth, grip_at, groove_side, groove_strips, hub_side, near_bow, neck_reach, neck_segments, pad_side, rear_rib, screw_at, spring_room, stop_point, strip, stud_slot, window_side  # noqa: F401

RHO = {"al7075": 2.81e-3, "steel": 7.85e-3, "screw": 7.85e-3, "dowel": 7.85e-3, "wood": 0.706e-3, "iglidur": 0.0}
SHIFT = [float(DV[0] * D_["travel"]), 0.0, float(DV[1] * D_["travel"])]
occ = gmsh.model.occ
# name: (material, group)
PARTS = {
    "base and hub": ("al7075", "fixed"), "folding pin": ("dowel", "fixed"), "stop screw left": ("screw", "fixed"), "stop screw right": ("screw", "fixed"),
    "M6 left": ("screw", "fixed"), "M6 middle": ("screw", "fixed"), "M6 right": ("screw", "fixed"),
    "bone left": ("al7075", "moving"), "bone right": ("al7075", "moving"), "core": ("wood", "moving"),
    "wood left": ("wood", "moving"), "wood right": ("wood", "moving"), "spring dowel": ("dowel", "moving"),
    "clamp screw 1": ("screw", "moving"), "clamp screw 2": ("screw", "moving"), "clamp screw 3": ("screw", "moving"),
    "mark left": ("iglidur", "moving"), "mark right": ("iglidur", "moving"),
    "bolt": ("al7075", "latch"), "stud": ("dowel", "latch"), "pad left": ("al7075", "latch"), "pad right": ("al7075", "latch"),
}


def plate(q, y0, y1, tidy=0.002):
    return M.occ_plate(occ, q, y0, y1, tidy)[0]


def cyl(c, d, y0, y1):
    return [(3, occ.addCylinder(c[0], y0, c[1], 0, y1 - y0, 0, d / 2))]


def cut(a, *bs):
    for b in bs:
        a, _ = occ.cut(a, b)
    return a


def both(a, b, keep=False):
    r, _ = occ.intersect(a, b, removeTool=not keep)
    return r


def along_face(o, d, h, r):
    """Cylinder square to the bow's rear face: o (x, z), y = d, from o outwards by h."""
    return [(3, occ.addCylinder(o[0], d, o[1], M.N[0] * h, 0, M.N[1] * h, r))]


def grip_loft():
    """Squared ovals along the grip; the butt is rounded off over the last millimetres."""
    r, end = D_["butt_round"], D_["butt_u"]
    st = [(u, 0.0) for u in (-26, -20, -13, -6, 0, 6, 12, 18, 25, 35, 45, 55, 65, 75, 85, 95, 105, end - r - 3, end - r)]
    st += [(end - r + r * math.sin(a), r * (1 - math.cos(a))) for a in np.radians((20, 40, 58, 74))]
    wires = []
    for u, off in st:
        v0, v1, b, n = grip_at(u)
        c, a, b = (v0 + v1) / 2, (v1 - v0) / 2 - off, b - off
        pts = []
        for t in np.linspace(0, 2 * math.pi, 40, endpoint=False):
            ct, s = math.cos(t), math.sin(t)
            # even steps on a squared oval
            k = (abs(ct) ** n + abs(s) ** n) ** (-1 / n)
            x, z = I.g(u, c + a * k * ct)
            pts.append(occ.addPoint(x, b * k * s, z))
        wires.append(occ.addWire([occ.addSpline(pts[:21]), occ.addSpline(pts[20:] + pts[:1])]))      # seams front and back, in the core
    return [e for e in occ.addThruSections(wires, makeSolid=True, makeRuled=False) if e[0] == 3]


def edges_at_y(body, y, test):
    """Edges of body lying flat at height y whose middle passes test(x, z)."""
    occ.synchronize()
    out = []
    for _, e in gmsh.model.getBoundary(body, combined=False, oriented=False, recursive=False) and \
            {(1, abs(t)) for f in gmsh.model.getBoundary(body, combined=False, oriented=False) for _, t in gmsh.model.getBoundary([f], combined=False, oriented=False)}:
        b = gmsh.model.getBoundingBox(1, e)
        if abs(b[1] - y) < 1e-3 and abs(b[4] - y) < 1e-3:
            lo, hi = gmsh.model.getParametrizationBounds(1, e)
            x = gmsh.model.getValue(1, e, [(lo[0] + hi[0]) / 2])
            if test(x[0], x[2]):
                out.append(e)
    return sorted(out)


def rounded(body, y, test, r):
    """Round those edges; r is tried smaller when the kernel refuses. Returns (body, radius made)."""
    v0 = sum(occ.getMass(3, b[1]) for b in body)
    f = str(I.CACHE / "opt2" / "_before.brep")
    occ.synchronize()
    gmsh.write(f)                                      # only this body is in the model now
    for k in (1.0, 0.8, 0.6, 0.5, 0.3):
        try:
            e = edges_at_y(body, y, test)
            new = [n for n in occ.fillet([b[1] for b in body], e, [r * k], removeVolume=True) if n[0] == 3]
            occ.synchronize()
            v = sum(occ.getMass(3, n[1]) for n in new)
            gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
            gmsh.option.setNumber("Mesh.MeshSizeMax", 4)
            for n in new:                              # a round the mesher refuses is a broken one
                m = one_mesh(n)
                assert m.is_volume and abs(m.volume / v - 1) < 0.01 and 0.9 * v0 < v < v0, "broken solid"
            return new, round(r * k, 2)
        except Exception as err:                       # noqa: BLE001  the kernel says no
            print("round", y, round(r * k, 2), len(e), str(err)[:80], flush=True)
            gmsh.model.mesh.clear()
            occ.remove(occ.getEntities(3), recursive=True)
            occ.synchronize()
            body = [b for b in occ.importShapes(f) if b[0] == 3]
    return body, 0.0


def one_mesh(n):
    """Coarse closed mesh of one body (the only one in the model)."""
    fs = gmsh.model.getBoundary([n], oriented=False)
    gmsh.model.mesh.generate(2)
    tag, xyz, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(tag.max()) + 1, int)
    ix[tag.astype(int)] = np.arange(len(tag))
    t = np.concatenate([gmsh.model.mesh.getElementsByType(2, f[1])[1] for f in fs])
    m = trimesh.Trimesh(xyz.reshape(-1, 3), ix[t.astype(int)].reshape(-1, 3))
    gmsh.model.mesh.clear()
    m.merge_vertices()
    m.fix_normals()
    return m


def bone(s, plain=False, seam=False):
    """s 1 left, -1 right. plain: without the rounded edges (for the stress solve the sharp edge is the safe side)."""
    yi, yn, yg = D_["bone_in"], D_["bone_neck_out"], D_["bone_grip_out"]
    a = both(exact_plate(neck_segments(), yi, yn), plate(neck_reach(), yi - 1, yn + 1))
    if not plain:
        a, ROUND["bone at the neck, outer edge"] = rounded(a, yn, lambda x, z: seam or abs(math.hypot(x - P[0], z - P[1]) - D_["step_r"]) > 0.3, D_["bone_round"])      # not along the seam: there the outer wood is flush
    a = cut(a, cut(cyl(P, 4 * D_["step_r"], yg, yn + 1), cyl(P, 2 * D_["step_r"], yg - 1, yn + 2)))        # outside the step only as thick as in the grip
    g = grip_block(D_["top_z"], yi, yg)
    a, _ = occ.fuse(a, both(g, grip_loft()))
    a = cut(a, *[groove_cutter(q, yi - 1, *k) for q, k in zip(groove_strips(), ((D_["groove_front_out"], D_["groove_front_floor_r"]), (D_["groove_out"], D_["groove_floor_r"])))], plate(stud_slot(), yi - 1, yn + 1), cyl(P, D_["pivot_d"], yi - 1, yn + 1),
            cyl(at(D_["dowel_r"]), D_["dowel_d"], yi - 1, yg + 1), *[cyl(c, D_["screw_d"], yi - 1, yn + 5) for c in screw_at()], *[plate(q, yi - 1, yn + 1) for q in bone_windows()])
    return mirror(a, s)


def groove_cutter(q, y0, y, r):
    """A groove with the cutter's corner radius along its floor."""
    b = plate(q, y0, y)
    return [n for n in occ.fillet([b[0][1]], edges_at_y(b, y, lambda x, z: True), [r], removeVolume=True) if n[0] == 3]


ROUND = {}


def exact_plate(segs, y0, y1):
    """Plate from lines and tangent arcs, exact, so that its edges can be rounded."""
    q = lambda p: occ.addPoint(p[0], y0, p[1])
    pt = [q(a) for _, a, _, _ in segs]
    ln = [occ.addLine(pt[i], pt[(i + 1) % len(pt)]) if k == "line" else occ.addCircleArc(pt[i], q(m), pt[(i + 1) % len(pt)], center=False) for i, (k, _, m, _) in enumerate(segs)]
    return [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))], 0, y1 - y0, 0) if e[0] == 3]


def grip_block(z, y0, y1):
    """Everything under z and outside the step, for the oval to cut to shape."""
    b = [(3, occ.addBox(-420, y0, -200, 220, y1 - y0, 200 + z))]
    return cut(b, cyl(P, 2 * D_["step_r"] - 0.6, y0 - 1, y1 + 1))


def polys(g):
    return list(getattr(g, "geoms", [g]))


def mirror(a, s):
    if s < 0:
        occ.mirror(a, 0, 1, 0, 0)
    return a


def outer_wood(s):
    yg, yn, r = D_["bone_grip_out"], D_["bone_neck_out"], D_["step_r"]
    a = both(grip_loft(), [(3, occ.addBox(-420, yg, -200, 220, 30, 200 + D_["wood_top_z"]))])
    # flush with the bone where it starts, then swelling out at 45 degrees round the folding pin
    r0 = r + 0.3 - (yn - yg)
    a = cut(a, [(3, occ.addCone(P[0], yg - 1, P[1], 0, 16, 0, r0 - 1, r0 + 15))])
    a = cut(a, cyl(P, 2 * (r + 0.3), yg - 1, yn))
    a = cut(a, plate(window_side(), yg - 1, 30))
    c = at(D_["scoop_at_r"])                                     # thumb hollow behind the pad
    a = cut(a, [(3, occ.addSphere(c[0], D_["scoop_bottom"] + D_["scoop_r"], c[1], D_["scoop_r"]))])
    if s > 0:
        a = cut(a, *[cyl(q, D_["screw_head_d"] + 0.6, yg - 1, 30) for q in screw_at()])
    return mirror(a, s)


def core():
    """Wood between the bones, one piece: it goes round the front end of the bolt's room."""
    h = D_["core_half"]
    a = [e for g in polys(core_side(False)) if g.area > 5 for e in plate(M.biggest(g), -h, h, 0.02)]      # it fills the neck under the bolt too
    b = both(grip_block(D_["wood_top_z"], -h, h), grip_loft())
    w, _ = occ.fuse(a, b)
    return cut(w, *[plate(k, -h - 1, h + 1) for k in polys(bolt_room()) + bone_windows()], *[cyl(c, D_["screw_d"] + 0.2, -h - 1, h + 1) for c in screw_at()], cyl(at(D_["dowel_r"]), D_["dowel_d"] + 0.2, -h - 1, h + 1))


def shield():
    """Outline of the base seen square to the bow's rear face, pulled along it."""
    z0, z1 = D_["base_z"]
    f = lambda z: float((M.face_pt(z) - M.face_pt(0.0)) @ M.S)
    b, bl, r = D_["base_out"], D_["base_low_half"], D_["base_corner_r"]
    zc = z0 + 6.0 if I.LIFT else 6.0
    q = Polygon([(-b, f(z1) + 9), (b, f(z1) + 9), (b, f(zc)), (bl, f(z0) - 0.001), (-bl, f(z0) - 0.001), (-b, f(zc))]).buffer(-r, 64).buffer(r, 64)
    p, segs = M.as_arcs(q.exterior, 0.004, 0.002)
    o = M.face_pt(0.0, -3.0)
    X = lambda k: (o[0] + M.S[0] * k[1], k[0], o[1] + M.S[1] * k[1])
    pt = {i: occ.addPoint(*X(p[i])) for i, *_ in segs}
    pt[len(p) - 1] = pt[0]
    ln = [occ.addLine(pt[i], pt[j]) if m is None else occ.addCircleArc(pt[i], occ.addPoint(*X(p[m])), pt[j], center=False) for i, m, j in segs]
    return [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))], M.N[0] * 40, 0, M.N[1] * 40) if e[0] == 3]


def root_rounds(b):
    """Round where the hub runs into the plate, one chain on each side and the edge on top. R2.5 where there is room; it shrinks to R0.8
    round the plate's lower edge and up its front to z 5, where the tail of the folded bones comes to 0.2 mm of the hub and 0.5 mm of the plate."""
    occ.synchronize()
    h, big_, low = D_["hub_half"], D_["root_side_r"], D_["root_low_r"]
    n = lambda p: float((np.array([p[0], p[2]]) - M.face_pt(0.0)) @ M.N)
    tags, radii = [], []
    for _, t in gmsh.model.getEntities(1):
        x = gmsh.model.getBoundingBox(1, t)
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        a, m, c = (gmsh.model.getValue(1, t, [v]) for v in (lo[0], (lo[0] + hi[0]) / 2, hi[0]))
        side = x[4] - x[1] < 0.01 and abs(abs(m[1]) - h) < 0.01
        if x[1] < -h - 0.01 or x[4] > h + 0.01 or not 0.1 < n(m) < 12.0 or m[2] > 13 or m[2] < -8 or (not side and m[2] < 6) or float(np.linalg.norm(m[[0, 2]] - P)) < 14.5:
            continue
        r = lambda p: big_ if p[2] > 9.0 else low + (big_ - low) * max(0.0, 1.0 - n(p) / 4.0) if p[2] < 0 else low
        tags.append(t), radii.extend((r(a), r(c)) if side else (big_, big_))
        print("root", t, np.round(a, 2).tolist(), np.round(c, 2).tolist(), radii[-2:], flush=True)
    return [e for e in occ.fillet([b[0][1]], tags, radii, removeVolume=True) if e[0] == 3]


def fixed_block():
    w, o = D_["base_half"], D_["base_out"]
    b, _ = occ.fuse(plate(base_side(), -w, w), plate(base_side(True), w, o) + plate(base_side(True), -o, -w))
    b = both(b, shield())
    ts, h = D_["base_t_screws"], D_["hub_half"]
    hb = plate(M.biggest(hub_side()), -h, h)
    b, _ = occ.fuse(b, hb)
    b = root_rounds(b)
    for y in I.M6_Y:
        b = cut(b, along_face(M.face_pt(I.M6_Z, -2), y, 30, 3.3), along_face(M.face_pt(I.M6_Z, ts - 4.0), y, 30, D_["m6_head_d"] / 2))
    s = stop_point()
    for y in (-D_["stop_screw_y"], D_["stop_screw_y"]):
        b = cut(b, [(3, occ.addCylinder(s[0] + M.N[0] * 2, y, s[1] + M.N[1] * 2, -M.N[0] * 20, 0, -M.N[1] * 20, 2.5))])
    return cut(b, cyl(P, D_["pivot_d"], -h - 1, h + 1))


def rib_root(s):
    """Round between a front rib's inner side and the front of the nose; it lies in the free depth of the hub's notch."""
    k, h, r1, y1 = D_["rib_root_r"], D_["rib_front_half"], D_["nose_tip_r"], D_["bone_in"]
    n = D_["nose_half"]                                        # as wide as the nose where it leaves it, as wide as the rib in front
    b = plate(Polygon([at(r1 - k, h), at(r1, n), at(r1 + 0.5, n), at(r1 + 0.5, -n), at(r1, -n), at(r1 - k, -h)]), *sorted((s * (y1 - k), s * y1)))
    c, d = at(r1 - k, -h - 1), at(0, 1) - at(0, 0)
    return cut(b, [(3, occ.addCylinder(c[0], s * (y1 - k), c[1], d[0] * (2 * h + 2), 0, d[1] * (2 * h + 2), k))])


def bolt():
    q = bolt_side()
    h, e = D_["bone_in"], D_["rib_out"]                   # as thick as the room between the bones, so the ribs never rub on the hub
    a = plate(q, -h, h)
    for s in (1, -1):                                     # front ribs, beside the hub: they carry the pull
        y = s * D_["rib_front_out"]
        k = plate(front_rib(), *sorted((s * h, y)))
        k = [n for n in occ.fillet([k[0][1]], edges_at_y(k, y, lambda x, z: True), [D_["rib_front_round"]], removeVolume=True) if n[0] == 3]
        a, _ = occ.fuse(a, k)
        a, _ = occ.fuse(a, rib_root(s))
    for s in (1, -1):                                     # rear ribs, their edges rounded clear of the round in the groove
        k = plate(rear_rib(), *sorted((s * h, s * e)))
        outer = lambda x, z: spring_room().distance(Point(x, z)) > 0.1
        k = [n for n in occ.fillet([k[0][1]], edges_at_y(k, s * e, outer), [D_["rib_edge_r"]], removeVolume=True) if n[0] == 3]
        a, _ = occ.fuse(a, k)
    return cut(a, cyl(at(D_["stud_r"]), D_["stud_d"], -e - 1, e + 1))


def pad(s):
    y0, y1 = D_["pad_in"], D_["pad_out"]
    a = plate(pad_side(), y0, y1)
    for k in (-2.6, 0.0, 2.6):                        # three shallow grooves across the push
        c = at(D_["stud_r"] + k)
        n = [at(D_["stud_r"] + k, w) for w in (-6, 6)]
        a = cut(a, [(3, occ.addCylinder(n[0][0], y1 + 0.35, n[0][1], n[1][0] - n[0][0], 0, n[1][1] - n[0][1], 0.9))])
    return mirror(cut(a, cyl(at(D_["stud_r"]), D_["stud_d"], y0 - 1, y1 - 1.0)), s)


def mark(s):
    """Yellow paint on the bone, just behind the pad: covered only when the bolt is home."""
    q = pad_side(-0.4).intersection(folded_back(pad_side(-0.4)))
    y = D_["bone_grip_out"]
    return mirror(plate(M.biggest(q), y, y + 0.05), s)


def folded_back(q):
    from shapely import affinity
    c = at(D_["stud_r"] + D_["travel"])
    keep = q.difference(affinity.translate(q, *(DV * 4.2)))
    del c
    return keep


def screw_head(c, y0, d, h, key):
    a = cyl(c, d, y0, y0 + h)
    return cut(a, plate(Point(*c).buffer(key / math.sqrt(3), 6 // 4 + 1), y0 + h * 0.4, y0 + h + 1)) if False else cut(a, cyl(c, key, y0 + h * 0.4, y0 + h + 1))


def m6(y):
    ts = D_["base_t_screws"]
    a = along_face(M.face_pt(I.M6_Z, ts - 4.0), y, 6.0, 5.0)
    return cut(a, along_face(M.face_pt(I.M6_Z, ts - 1.0), y, 8.0, 2.8))


def clamp_screw(i):
    c, y = screw_at()[i], D_["bone_grip_out"]
    a, _ = occ.fuse(screw_head(c, y, D_["screw_head_d"], D_["screw_head_h"], 3.4), cyl(c, D_["screw_d"], -y, y))
    return a


def make(name):
    s = -1 if name.endswith("right") else 1
    k = name.rsplit(" ", 1)[0] if name.endswith(("left", "right", "middle")) else name
    if k == "stop screw":
        o = stop_point()
        return [(3, occ.addCylinder(o[0], s * D_["stop_screw_y"], o[1], -M.N[0] * 8.0, 0, -M.N[1] * 8.0, 2.5))]
    if k == "M6":
        return m6({"left": 15.0, "middle": 0.0, "right": -15.0}[name.split()[-1]])
    if name.startswith("clamp"):
        return clamp_screw(int(name[-1]) - 1)
    yn, y1 = D_["bone_neck_out"], D_["pad_out"]
    return {"base and hub": fixed_block, "folding pin": lambda: cyl(P, D_["pivot_d"], -D_["pin_len"] / 2, D_["pin_len"] / 2), "bone": lambda: bone(s), "core": core,
            "wood": lambda: outer_wood(s), "spring dowel": lambda: cyl(at(D_["dowel_r"]), D_["dowel_d"], -D_["dowel_len"] / 2, D_["dowel_len"] / 2), "mark": lambda: mark(s),
            "bolt": bolt, "stud": lambda: cyl(at(D_["stud_r"]), D_["stud_d"], -y1 + 1, y1 - 1), "pad": lambda: pad(s)}[k]()


def begin(name="o"):
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.model.add(name)


def mesh_of(body, size=5.0, curv=28, skip=0):
    """Triangles of one body, fine enough to look smooth."""
    occ.synchronize()
    for algo, c, lo in ((6, curv, 0.15), (5, curv, 0.15), (1, curv, 0.1), (6, 24, 0.1), (1, 20, 0.3))[skip:]:      # the mesher refuses some round faces
        gmsh.option.setNumber("Mesh.Algorithm", algo)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", c)
        gmsh.option.setNumber("Mesh.MeshSizeMax", size)
        gmsh.option.setNumber("Mesh.MeshSizeMin", lo)
        try:
            gmsh.model.mesh.clear()
            gmsh.model.mesh.generate(2)
            break
        except Exception as err:                       # noqa: BLE001
            f = int(str(err).split()[-1]) if str(err).split()[-1].isdigit() else None
            print("mesh", algo, c, err, f and (gmsh.model.getType(2, f), np.round(gmsh.model.getBoundingBox(2, f), 2).tolist()), flush=True)
    tag, xyz, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(tag.max()) + 1, int)
    ix[tag.astype(int)] = np.arange(len(tag))
    t = np.concatenate([gmsh.model.mesh.getElementsByType(2, f[1])[1] for f in gmsh.model.getBoundary(body, oriented=False)])
    m = trimesh.Trimesh(xyz.reshape(-1, 3), ix[t.astype(int)].reshape(-1, 3))
    m.merge_vertices()
    m.update_faces(m.nondegenerate_faces())
    m.fix_normals()
    if not m.is_volume:
        e = trimesh.grouping.group_rows(m.edges_sorted, require_count=1)
        u, k = np.unique(m.edges_sorted, axis=0, return_counts=True)
        print("shared by more than two", np.round(m.vertices[u[k > 2][:4]].reshape(-1, 3), 2).tolist())
        print("open edges", len(e), np.round(m.vertices[m.edges_sorted[e[:3]]].reshape(-1, 3), 2).tolist())
    return m


MIRROR = {"bone right": "bone left", "pad right": "pad left", "mark right": "mark left", "stop screw right": "stop screw left"}
W = I.CACHE / "opt2"


def parts_run(only=None):
    """Every part on its own: BREP piece, mesh, volume. only: just these are made again (their mirror twins follow)."""
    W.mkdir(parents=True, exist_ok=True)
    fv = W / "volumes.json"
    vol = json.loads(fv.read_text()) if fv.exists() else {}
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
        assert len(b) == 1, (n, "falls apart", v)
        occ.remove([e for e in occ.getEntities(3) if e not in b], recursive=True)
        gmsh.write(str(W / f"{n}.brep"))
        if src:
            m = trimesh.load(W / f"{src}.stl")
            m.apply_transform(np.diag([1.0, -1.0, 1.0, 1.0]))
            m.merge_vertices(digits_vertex=5)
            m.update_faces(m.nondegenerate_faces())
            m.fix_normals()
        else:
            m = mesh_of(b, *((2.0, 60, 1) if n == "wood left" else ()))      # finer: long facets on its seam reached into the bone 0.3 mm away
        gmsh.finalize()
        ok = m.is_volume and abs(m.volume / v[0] - 1) < 0.01
        m.export(W / f"{n}.stl")
        vol[n] = v[0]
        fv.write_text(json.dumps(vol))
        print(f"{n:16s} {v[0]:9.1f} mm3  {v[0] * RHO[PARTS[n][0]]:6.1f} g  mesh {len(m.faces):6d} {'ok' if ok else 'BAD ' + str(m.volume)}", flush=True)
    return vol


def assemble():
    sc = trimesh.Scene()
    for n in PARTS:
        sc.add_geometry(trimesh.load(W / f"{n}.stl"), node_name=n, geom_name=n)
    sc.export(HERE / "option2.glb")
    for deg, tag in ((0.0, "down"), (I.FOLD, "folded")):
        begin(tag)
        for n, (_, g) in PARTS.items():
            if n.startswith("mark"):
                continue
            b = [e for e in occ.importShapes(str(W / f"{n}.brep")) if e[0] == 3]
            if deg and g != "fixed":
                occ.rotate(b, P[0], 0, P[1], 0, 1, 0, math.radians(deg))
            occ.synchronize()
            gmsh.model.setEntityName(3, b[0][1], n)
        gmsh.write(str(HERE / f"option2_{tag}.step"))
        gmsh.finalize()
    ps = [{"mesh": "option2.glb", "node": n, "material": m, "group": g, **({"release": {"shift": SHIFT}} if g == "latch" else {})} for n, (m, g) in PARTS.items()]
    (HERE / "design.json").write_text(json.dumps({"title": "Option 2", "pivot": list(I.PIVOT), "fold_deg": I.FOLD, "parts": ps}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    v = parts_run(only)
    f = HERE / "numbers.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if ROUND:
        d["rounded_edges_mm"] = ROUND
    if set(v) >= set(PARTS):
        assemble()
        mass = {n: round(v[n] * RHO[PARTS[n][0]], 1) for n in PARTS}
        d["mass_g"] = {**mass, "total": round(sum(mass.values()), 0), "moving": round(sum(m for n, m in mass.items() if PARTS[n][1] != "fixed"), 0), "goes_away_today": 343}
        print(d["mass_g"]["total"], "g")
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
