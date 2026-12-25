"""HANDLE-DESIGN-5: solids of links.py (OpenCASCADE through gmsh) -> option5_down.step, option5_folded.step; in scratch/handle_fold/opt5: the .glb of both and
design_down.json, design_folded.json (for ../render.py), masses in numbers.json.

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option5/bodies.py [part,part]
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys

import gmsh
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon

import links as L
from links import A0, B0, A, B, D, HERE, I, M, O2, loc, near  # noqa: F401

_s = importlib.util.spec_from_file_location("o2_solids", HERE.parent / "option2" / "solids.py")
S2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S2)                                          # option 2's grip loft, plates, screws, mesher
occ, plate, cyl, cut, both, mirror, begin, mesh_of = S2.occ, S2.plate, S2.cyl, S2.cut, S2.both, S2.mirror, S2.begin, S2.mesh_of
W = I.CACHE / "opt5"
P8 = D["pin_d"]
RHO = S2.RHO
# name: (material, how it moves)
PARTS = {
    "bow piece": ("al7075", "bow"), "M6 left": ("screw", "bow"), "M6 middle": ("screw", "bow"), "M6 right": ("screw", "bow"),
    "pin A0": ("dowel", "bow"), "pin B0": ("dowel", "long"), "pin A": ("dowel", "handle"), "pin B": ("dowel", "handle"),
    "short link": ("al7075", "short"), "long link left": ("al7075", "long"), "long link right": ("al7075", "long"),
    "bone left": ("al7075", "handle"), "bone right": ("al7075", "handle"), "core": ("wood", "handle"), "wood left": ("wood", "handle"), "wood right": ("wood", "handle"),
    "key": ("al7075", "key"), "lever": ("al7075", "lever"), "crank pin": ("dowel", "lever"), "lever pin": ("dowel", "handle"), "lever screw": ("screw", "handle"),
    "clamp screw 1": ("screw", "handle"), "clamp screw 2": ("screw", "handle"), "clamp screw 3": ("screw", "handle"),
}
MIRROR = {"bone right": None, "wood right": None, "long link right": "long link left"}


def fuse(a, *bs):
    for b in bs:
        a, _ = occ.fuse(a, b)
    return a


def soften(body, pick, r, name=""):
    """Round the edges pick(bbox, midpoint) chooses; smaller when the kernel refuses."""
    occ.synchronize()
    f = str(W / "_soft.brep")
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
    b = fuse(b, plate(L.fin(), -yi, yi, 0.01))
    r = D["pocket_edge_r"]                                         # the pocket's end wall runs into the ears with a round
    room = plate(L.pocket(), -yi, yi, 0.005)
    room = soften(room, lambda k, m: k[4] - k[1] < 0.01 and abs(abs(m[1]) - yi) < 0.01 and np.hypot(m[0] - A0[0], m[2] - A0[1]) < 30, r, "pocket")
    b = cut(b, room)
    b = cut(b, plate(L.ear_window(), -yo - 1, yo + 1))
    if rounds:
        for sg in (1, -1):
            b = fuse(b, foot_bead(sg))
    ts = d["base_t_screws"]
    for y in I.M6_Y:
        b = cut(b, S2.along_face(M.face_pt(I.M6_Z, -2), y, 30, 3.3), S2.along_face(M.face_pt(I.M6_Z, ts - 4.0), y, 40, d["m6_head_d"] / 2))
    return cut(b, cyl(A0, P8, -yo - 1, yo + 1), cyl(B0, P8, -yo - 1, yo + 1))


def foot_bead(sg):
    """Round between an ear's outside and the plate, drawn as a solid: along the plate's thin part, up to the ramp."""
    r, yo, t = D["ear_foot_r"], D["plate_out"], O2.D_["base_t"] - O2.D_["stop_screw_proud"]
    a, c = M.face_pt(D["root_z"][0] + 0.9), M.face_pt(5.5)                 # from the plate's lower edge to its thicker top
    n, e = M.N, 0.4
    q = lambda p, o: tuple(np.asarray(p) + n * o)
    y0, y1 = sorted((sg * (yo - e), sg * (yo + r)))
    k = plate(Polygon([q(a, t - e), q(c, t - e), q(c, t + r), q(a, t + r)]), y0, y1)
    v = M.S * (float(np.linalg.norm(np.asarray(c) - a)) + 6)
    v = v if (np.asarray(c) - a) @ v > 0 else -v
    p = np.asarray(a) + n * (t + r - 0.03) - v / np.linalg.norm(v) * 3
    k = cut(k, [(3, occ.addCylinder(p[0], sg * (yo + r - 0.03), p[1], v[0], 0, v[1], r))])
    return k


def long_link(plain=False):
    yi, yo = D["long_in"], D["long_out"]
    seg = L.long_link_path()                                       # exact lines and arcs: the rounded edges need it
    pt = [occ.addPoint(p[0], yi, p[1]) for p, _, _ in seg]
    pt.append(pt[0])
    ln = [occ.addLine(pt[i], pt[i + 1]) if c is None else occ.addCircleArc(pt[i], occ.addPoint(c[0], yi, c[1]), pt[i + 1]) for i, (_, _, c) in enumerate(seg)]
    a = [q for q in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))], 0, yo - yi, 0) if q[0] == 3]
    # the inner edge round all along: the key bends a little and would press on a sharp one
    a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yi) < 0.01, D["cam_edge_r"], "long link, inner edge")
    if not plain:                                                  # nothing sharp near the hand
        a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yo) < 0.01, 0.8, "long link edge")
    return cut(a, cyl(B0, P8, yi - 1, yo + 1), cyl(B, P8, yi - 1, yo + 1))


def short_link():
    h = D["short_half"]
    a = soften(plate(L.short_link(), -h, h), lambda k, m: k[4] - k[1] < 0.01 and abs(abs(m[1]) - h) < 0.01, D["pocket_edge_r"], "short link edge")
    return cut(a, cyl(A0, P8, -h - 1, h + 1), cyl(A, P8, -h - 1, h + 1))


def bone(s, plain=False, slot=0.01):
    """plain: for the stress solves, without the rounded neck edge and the grip's oval (sharp edges and a flat grip, away from the peaks)."""
    yi, yo = D["plate_in"], D["plate_out"]
    q = L.bone(not plain)
    hollow = [plate(w, yi - 1, yo + 1) for w in L.bone_windows()] + [plate(L.key_slot(slot), yi - 1, yo + 1)] + ([plate(L.crank_window(), yi - 1, yo + 1, 0.01)] if s > 0 else [])
    holes = [(A, P8), (B, P8), (L.PV, D["lever_pin_d"]), *[(c, D["screw_d"]) for c in L.screw_at()]]
    a = plate(q if plain else L.bone(True, False), yi, yo, 0.01)
    if not plain:                                                  # in the grip the oval trims it; the neck stays flat
        z, out = L.neck_zone().buffer(-0.5), L.bone(True, False).exterior
        a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yo) < 0.01 and z.contains(Point(m[0], m[2])) and out.distance(Point(m[0], m[2])) < 0.05, D["neck_edge_r"], "neck edge")
        far = [(3, occ.addBox(-420, yi - 1, -200, 220, yo - yi + 2, 200 + I.CHEEK_CUT_Z + 0.5))]
        far = cut(far, plate(L.neck_zone(), yi - 2, yo + 2))
        a = cut(a, cut(far, S2.grip_loft()), cyl(A0, 2 * (D["ear_low_r"] + D["ear_gap"]), yi - 1, yo + 1))
    a = cut(a, *hollow, *[cyl(c, d, yi - 1, yo + 1) for c, d in holes])
    z = L.key_slot(slot).exterior                                  # the slot's outer edge round, for the same reason
    a = soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - yo) < 0.01 and z.distance(Point(m[0], m[2])) < 0.03, D["slot_edge_r"], "slot's outer edge")
    return mirror(a, s)


def key():
    """Cross bar and rod in one piece."""
    yi, yo, h = D["plate_in"], D["long_out"], D["rod_half"]
    a = plate(L.key_mid(), -D["long_in"], D["long_in"])
    for s in (1, -1):
        a = fuse(a, plate(L.key_end(), *sorted((s * D["long_in"], s * yo))))
    r = plate(L.rod(), -h, h)
    return fuse(a, cut(r, plate(L.crank_slot(), -h - 1, h + 1)))


def lever():
    y0, y1 = D["lever_y"]
    a = fuse(plate(L.lever(), y0, y1), plate(L.pad(), y1 - 0.1, D["pad_y"]))
    a = soften(a, lambda q, m: q[4] - q[1] < 0.01 and abs(m[1] - D["pad_y"]) < 0.01, 1.2, "pad")
    return cut(a, cyl(L.PV, D["lever_pin_d"], y0 - 1, y1 + 1), cyl(L.PC, D["crank_pin_d"], y0 - 1, y1 + 1))


def core():
    h = D["core_half"]
    a = both(plate(L.core(), -h, h, 0.02), S2.grip_loft())
    return cut(a, *[cyl(c, D["screw_d"] + 0.2, -h - 1, h + 1) for c in L.screw_at()], cyl(L.PV, D["lever_pin_d"] + 0.4, -h - 1, h + 1))


def outer_wood(s):
    yo, r = D["plate_out"], D["wood_from_B"]
    a = both(S2.grip_loft(), [(3, occ.addBox(-420, yo, -200, 220, 30, 200 + O2.D_["wood_top_z"]))])
    a = cut(a, [(3, occ.addCone(B[0], yo - 1, B[1], 0, 17, 0, r - 1, r + 16))])      # starts flush with the bone and swells at 45 degrees round pin B
    if s > 0:
        a = cut(a, plate(L.wood_line(), yo - 1, 40), *[cyl(c, D["screw_head_d"] + 0.6, yo - 1, 30) for c in L.screw_at()])
    else:
        a = cut(a, *[cyl(c, D["screw_d"] + 0.5, yo - 1, 11.2) for c in L.screw_at()])
    return mirror(a, s)


def make(n):
    s = -1 if n.endswith("right") else 1
    h1, h2 = D["pin_short_len"] / 2, D["pin_long_len"] / 2
    y1 = D["lever_y"][1]
    if n.startswith("M6"):
        return S2.m6({"left": 15.0, "middle": 0.0, "right": -15.0}[n.split()[-1]])
    if n.startswith("clamp"):
        c, y = L.screw_at()[int(n[-1]) - 1], D["plate_out"]
        return fuse(S2.screw_head(c, y, D["screw_head_d"], D["screw_head_h"], 3.4), cyl(c, D["screw_d"], y - 20.0, y))
    return {"bow piece": bow_piece, "pin A0": lambda: cyl(A0, P8, -h1, h1), "pin A": lambda: cyl(A, P8, -h1, h1), "pin B0": lambda: cyl(B0, P8, -h2, h2), "pin B": lambda: cyl(B, P8, -h2, h2),
            "short link": short_link, "long link left": long_link, "bone left": lambda: bone(1), "bone right": lambda: bone(-1), "core": core, "wood left": lambda: outer_wood(1), "wood right": lambda: outer_wood(-1),
            "key": key, "lever": lever, "crank pin": lambda: cyl(L.PC, D["crank_pin_d"], y1 - 16.0, y1), "lever pin": lambda: cyl(L.PV, D["lever_pin_d"], y1 - 22.0, y1),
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
        assert len(b) == 1, (n, "falls apart", v)
        occ.remove([e for e in occ.getEntities(3) if e not in b], recursive=True)
        gmsh.write(str(W / f"{n}.brep"))
        m = mesh_of(b, *((2.0, 48, 0) if "wood" in n or "bone" in n else ()))
        gmsh.finalize()
        ok = m.is_volume and abs(m.volume / v[0] - 1) < 0.01
        m.export(W / f"{n}.stl")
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
        sc.export(W / f"option5_{tag}.glb")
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
        gmsh.write(str(HERE / f"option5_{tag}.step"))
        gmsh.finalize()
        ps = [{"mesh": f"option5_{tag}.glb", "node": n, "material": m, "group": "fixed"} for n, (m, _) in PARTS.items()]
        (W / f"design_{tag}.json").write_text(json.dumps({"title": f"Option 5, {tag}", "pivot": list(I.PIVOT), "fold_deg": 0.0, "parts": ps}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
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
