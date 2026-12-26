"""HANDLE-DESIGN-5: CalculiX solves of the metal in both positions, on Winder, real contact at pins, key and bow. Writes fe.json.

Load: the 400 N knock at the grip end (assumed, once, no yield), in the worst of 72 directions per part (loads.py). Halves: y = 0 is a mirror plane.
  lock_down / lock_folded    left bone, left long link, half the key, half of pin B: the knock on the grip, the short link's pull on pin A's hole
  arm_folded                 the same bodies, folded, short link on its seat: largest pull on pin A
  bow_down / bow_folded ...  half the bow piece, linear: pin forces on the holes, held under the M6 heads and on the bow's face
  contact_bow_down           the same with pins A0, B0 and a block of the bow in real contact
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option5/fe.py [case ...] [--fine | --coarse]
"""
import hashlib
import inspect
import json
import math
import sys

import gmsh
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon

import links as L
import loads as Q
import bodies as S
from links import A0, B0, A, B, D, HERE, I, M, O2, loc
from tools import fe

W = S.W
KC = 2.0e5
COARSE = 1.45                                                     # for the lock: its first mesh takes 5 min on Winder with 4 threads, 13 with 2; the fine one 14
FINE = 0.72                                                       # every size of the second mesh, against the first
v3 = lambda p, y=0.0: [float(p[0]), float(y), float(p[1])]
STEEL = {"name": "hardened dowel", "E": 210000.0, "nu": 0.3, "Sy": 1100.0}
SY, FAT = 460.0, 338.0
P8 = D["pin_d"]


def step(name, make, n):
    """STEP written once per shape (outlines and the functions that build it): its bytes are part of the solve's cache key."""
    gs = [L.bone(), L.long_link(), L.key_mid(), L.key_end(), L.key_slot(0.0), L.crank_window(), *L.bone_windows()] if name.startswith("grip") else [L.ear_full(), L.fin(), L.pocket(), L.ear_window()]
    fs = [S.bone, S.long_link, grip_bodies] if name.startswith("grip") else [S.bow_piece, S.foot_bead, bow_bodies]
    src = hashlib.sha256((name + "".join(g.wkb_hex for g in gs) + "".join(inspect.getsource(q) for q in fs) + (repr([D["cam_edge_r"], D["slot_edge_r"]]) if name.startswith("grip") else "") + repr([D[k] for k in ("A", "B", "A0", "B0", "pin_d", "pin_short_len", "screws_uv", "screw_d", "lever_pin_d", "plate_in", "plate_out", "long_in", "long_out")])).encode()).hexdigest()
    f, tag = W / f"fe_{name}.step", W / f"fe_{name}.sha"
    if f.exists() and tag.exists() and tag.read_text() == src:
        return str(f)
    W.mkdir(parents=True, exist_ok=True)
    S.begin(name)
    b = make()
    S.occ.remove([e for e in S.occ.getEntities(3) if e not in b], recursive=True)
    S.occ.synchronize()
    assert len(b) == n, (name, len(b))
    gmsh.write(str(f))
    gmsh.finalize()
    tag.write_text(src)
    return str(f)


def half_space(y0, y1):
    return [(3, S.occ.addBox(-460, y0, -200, 260, y1 - y0, 300))]


def grip_bodies(folded, pin=False):
    """bone, long link, half key, half pin B, all in the lowered handle's frame; folded: the link turned to its other notch"""
    def make():
        yo, got = D["long_out"], []
        for f, g in (("bone", lambda: S.cut(S.bone(1, plain=True, slot=0.0), S.plate(L.O2.below(-104), 0, 20))), ("link", lambda: S.long_link(True))):      # each alone in the kernel; the grip below the second screw carries nothing new
            S.begin(f)
            q = g()
            S.occ.synchronize()
            assert len(q) == 1, f
            S.occ.remove([e for e in S.occ.getEntities(3) if e not in q], recursive=True)
            gmsh.write(str(W / f"_fe_{f}.brep"))
            gmsh.finalize()
        S.begin("grip")
        b, k = ([e for e in S.occ.importShapes(str(W / f"_fe_{f}.brep")) if e[0] == 3] for f in ("bone", "link"))
        if folded:
            S.occ.rotate(k, B[0], 0, B[1], 0, 1, 0, -math.radians(L.REL))     # ccw in the side view, as links.lift
        e = S.fuse(S.plate(L.key_mid(), 0, D["long_in"]), S.plate(L.key_end(), D["long_in"], yo))
        return b + k + e + (S.cyl(B, P8, 0, yo) if pin else [])
    return make


def in_handle(vec, s):
    return L.R(L.pose(s)[1]).T @ np.asarray(vec, float)


def grip_case(name, s, deg, size=0.6, pin=False):
    """pin: the round pin B as a steel body in contact (slow); without it the two holes are tied in the mean, as a pin does, and only the key is in contact."""
    r = Q.solve(*Q.cases()[f"knock {'folded' if s else 'down'} {deg}"])
    F = in_handle(400.0 * np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))]), s) / 2
    FA = in_handle(r["A"], s) / 2
    yi, yb, yl, yo = D["plate_in"], D["plate_out"], D["long_in"], D["long_out"]
    ym = (yi + yb) / 2
    h1, h2 = L.screw_at()[0], L.screw_at()[1]                     # the force at the grip end as two forces on the clamp screws
    a, e = h2 - h1, Q.END - h1
    # statically the same: F at the end = F at h2 + a couple, given as a pair square to h1-h2
    n = np.array([-a[1], a[0]]) / np.linalg.norm(a)
    m = L.cr(Q.END - h2, F)
    pair = n * m / np.linalg.norm(a)                              # +pair at h2, -pair at h1: moment cr(a, pair) = m
    hole = lambda c, d, body, y: fe.cyl(v3(c, y), [0, 1, 0], d / 2, tol=0.05, body=body)
    lds = [fe.force(hole(h2, D["screw_d"], 0, ym), v3(F + pair)), fe.force(hole(h1, D["screw_d"], 0, ym), v3(-pair)), fe.bearing(hole(A, P8, 0, ym), v3(FA))]
    turn = math.radians(L.REL) if s else 0.0
    b0 = B + L.R(turn) @ (B0 - B)
    near = lambda c, k, y0, y1, body: {**fe.box([c[0] - k, y0, c[1] - k], [c[0] + k, y1, c[1] + k], centroid=True), "body": body}
    hk = D["key_h"] / 2
    kc = np.array(loc((D["key_tip"] + D["cam_out"]) / 2, 0))
    ks = np.array(loc(D["key_tip"] + D["key_len"] / 2, 0))
    con = [fe.contact(near(kc, 7.2, yl + 0.01, yo - 0.01, 2), near(kc, 7.6, yl + 0.01, yo - 0.01, 1), mu=0.0, k=KC),
           fe.contact(near(ks, 7.2, yi - 0.5, yb + 0.5, 2), near(ks, 7.6, yi + 0.01, yb - 0.01, 0), mu=0.0, k=KC)]
    con += [] if not pin else [
           fe.contact(hole(B, P8, 0, ym), {**hole(B, P8, 3, ym), **fe.box([-400, yi - 1, -100], [-300, yb + 0.1, 0], centroid=True)}, mu=0.0, k=KC),
           fe.contact(hole(B, P8, 1, ym), {**hole(B, P8, 3, ym), **fe.box([-400, yl - 0.1, -100], [-300, yo + 0.1, 0], centroid=True)}, mu=0.0, k=KC)]
    flat = lambda y, body, *cs: [fe.plane("y", y, **fe.box([c[0] - k, y - 0.1, c[1] - k], [c[0] + k, y + 0.1, c[1] + k]), body=body) for c, k in cs]
    ux = v3(L.U)
    away = lambda c, to, d: np.asarray(c) + L.unit(np.asarray(to) - c) * d
    # the side holds stay clear of the bore: a node in both would be held round the bore as well
    fix = [fe.fix(hole(b0, P8, 1, (yl + yo) / 2), "x", cyl=[v3(b0), [0, 1, 0]]),
           fe.fix(flat(yo, 1, (away(b0, B, 8.5), 2.2), (away(b0, B, 15.0), 2.6), (away(B, b0, 8.0), 2.6)), "y"),
           fe.fix(fe.plane("y", 0.0, body=2), "y"),
           fe.fix(flat(yi, 0, (h1, 5.5), (h2, 5.5), (away(B, A, -7.5), 2.2)), "y"),
           fe.fix({**near(loc(D["key_tip"] + D["key_len"], 0), 4.6, -0.1, 3.0, 2), "normal": ux}, "x", rect=[ux, [0.0, 1.0, 0.0]]),
           *([fe.fix(fe.plane("y", 0.0, body=3), "y"), fe.stabilize(v3(B + (4, 0), 0.0), "z", body=3)] if pin else [])]                # the pin may not spin
    return dict(name=name, geometry=step(("grip_folded" if s else "grip_down") + ("_pin" if pin else ""), grip_bodies(bool(s), pin), 4 if pin else 3), material=["7075-T6"] * 3 + [STEEL] * pin, ties=[] if pin else [fe.tie(hole(B, P8, 0, ym), hole(B, P8, 1, (yl + yo) / 2), "xz")], fix=fix, loads=lds, contacts=con,
                first_inc=1.0, h=2.7, curvature=6, refine=[{"at": v3(loc(D["key_tip"] + 2, t), 11), "r": 4.0, "h": size} for t in (-hk, hk)] + [{"at": v3(loc(D["key_tip"] + D["key_len"] / 2, t), 8.5), "r": 4.0, "h": size} for t in (-hk, hk)]
                + [{"at": v3(c, ym), "r": 5.0, "h": 1.7} for c in (A, B)] + [{"at": v3(loc(D["key_tip"] - 1.4, hk - 1), ym), "r": 3.0, "h": size}], converge=False)


CUT = [-324.0, -299.0, -50.0, -15.0]                               # x and z of the cut-out round the key; no load, pin or side hold of the bone and link lies in it


def key_bodies():
    b = grip_bodies(False)()
    keep = lambda: [(3, S.occ.addBox(CUT[0], 1.0, CUT[2], CUT[1] - CUT[0], 20, CUT[3] - CUT[2]))]
    return S.both(b[:1], keep()) + S.both(b[1:2], keep()) + b[2:]


def key_case(name, whole, size, spot=False):
    """The key with the metal round it cut out of lock_down (its finished solve: whole), the cut faces moved as there; the key itself is complete and
    pushed only through its contacts. For finer meshes than the whole handle allows.
    spot: only the place where the cam presses on the key is fine."""
    g = grip_case(name, 0, 195, size)
    x0, x1, z0, z1 = CUT
    e = 1e-3
    side = lambda k, x: {**fe.box([x - e, 0, z0 - 1], [x + e, 20, z1 + 1]), "body": k}
    low = lambda k: {**fe.box([x0 - 1, 0, z0 - e], [x1 + 1, 20, z0 + e]), "body": k}
    fix = [fe.fix_field([side(0, x0), side(0, x1), low(0)], whole), fe.fix_field([side(1, x0), low(1)], whole)]
    fix += [f for f in g["fix"] if isinstance(f["on"], dict) and f["on"].get("body") == 2]
    tip = [{"at": v3(loc(D["key_tip"] + 0.6, t), 10.6), "r": 1.6, "h": size} for t in (-D["key_h"] / 2,)]
    fine = tip + [{**q, "h": 0.8} for q in g["refine"][:4]]
    if spot:
        c = np.array(loc(D["key_tip"] + 2.0, 0.6 - D["key_h"] / 2))
        fine = [{"at": v3(c, 11.0), "r": 1.0, "h": size}, {"at": v3(c, 11.2), "r": 2.2, "h": 0.6}] + [{**q, "h": 1.2} for q in g["refine"][2:4]]
    return {**g, "geometry": step("grip_key", key_bodies, 3), "ties": [], "loads": [], "fix": fix, "h": 2.2, "refine": fine}


def bow_bodies():
    d, yo = O2.D_, D["long_out"]
    b = S.both(S.bow_piece(), half_space(0, 60))
    b = b + S.cyl(A0, P8, 0, D["pin_short_len"] / 2) + S.cyl(B0, P8, 0, yo)                # in this order: the STEP keeps it
    blk = S.plate(M.biggest(O2.bow_line().intersection(Polygon([(-330, -21), (-330, 40), (-306.25, 22.2), (-294, 22.2), (-294, -21)]))), 0, 7.3, 0.005)
    return b + blk


def bow_contact_case(name, key, size=0.8):
    r = Q.solve(*Q.cases()[key])
    yi, yb, yo = D["plate_in"], D["plate_out"], D["long_out"]
    ym = (yi + yb) / 2
    pinface = lambda c, body, y0, y1: {**fe.cyl(v3(c), [0, 1, 0], P8 / 2, tol=0.05, body=body), **fe.box([c[0] - 5, y0, c[1] - 5], [c[0] + 5, y1, c[1] + 5], centroid=True)}
    bore = lambda c: fe.cyl(v3(c, ym), [0, 1, 0], P8 / 2, tol=0.05, body=0)
    lds = [fe.bearing(pinface(A0, 1, -0.1, D["short_half"]), v3(r["A0"] / 2)), fe.bearing(pinface(B0, 2, D["long_in"], yo + 0.1), v3(r["B0"] / 2))]
    if np.linalg.norm(r["seat"]) > 1:
        m, lo, hi = (L.SEAT[0] + L.SEAT[1]) / 2, np.minimum(*L.SEAT) - 0.6, np.maximum(*L.SEAT) + 0.6
        lds.append(fe.force({**fe.box([lo[0], -0.1, lo[1]], [hi[0], yi, hi[1]], centroid=True), "normal": v3(-L.FN), "body": 0}, v3(r["seat"] * -1 / 2 if r["seat"] @ L.FN < 0 else r["seat"] / 2)))
    n3 = v3(M.N)
    n_ = [-q for q in n3]
    fix = [fe.fix(fe.plane("y", 0.0, body=k), "y") for k in range(4)]
    for y in (0.0, 15.0):
        o = M.face_pt(I.M6_Z, O2.D_["base_t_screws"] - 4.0)
        fix.append(fe.fix({**fe.box([o[0] - 6, y - 5.6, o[1] - 6], [o[0] + 6, y + 5.6, o[1] + 6], centroid=True), "normal": n3, "body": 0}, "xyz"))
    fix.append(fe.fix({**fe.box([-316, -1, -20], [-285, 21, 20], centroid=True), "normal": n_, "body": 3}, "xyz"))
    face = lambda body, sg: {**fe.box([-326, -0.1, -11], [-300, 21, 23], centroid=True), "normal": [sg * q for q in n3], "body": body}
    fix += [fe.stabilize(v3(c + (4, 0), 0.0), "z", body=k) for c, k in ((A0, 1), (B0, 2))]
    con = [fe.contact(bore(A0), pinface(A0, 1, yi - 0.6, yb + 0.1), mu=0.0, k=KC), fe.contact(bore(B0), pinface(B0, 2, -0.1, yb + 0.6), mu=0.0, k=KC), fe.contact(face(0, -1), face(3, 1), mu=0.0, k=KC)]
    return dict(name=name, geometry=step("bow", bow_bodies, 4), material=["7075-T6", STEEL, STEEL, "7075-T6"], fix=fix, loads=lds, contacts=con, first_inc=1.0, h=2.8, curvature=8,
                refine=[{"at": v3(A0, ym), "r": 6.5, "h": size}, {"at": v3(B0, ym), "r": 6.5, "h": size}], converge=False)


def bow_half():
    return S.both(S.bow_piece(), half_space(0, 60))


def anchors():
    return S.both(S.bow_piece(), half_space(0, 60)) + [(3, S.occ.addBox(-250, y, 60, 4, 4, 4)) for y in (0.0, 15.0)]


def bow_case(name, key, top_tension, size=0.8, screws=False):
    """Linear: the pins' forces on the ears' holes, the plate held under the M6 heads and against the bow where it is pressed.
    screws: each head holds its seat in the mean (force spread over the seat, no moment, no rigid rim), through a small fixed block."""
    r = Q.solve(*Q.cases()[key])
    yi, yb = D["plate_in"], D["plate_out"]
    ym = (yi + yb) / 2
    bore = lambda c: fe.cyl(v3(c, ym), [0, 1, 0], P8 / 2, tol=0.05)
    lds = [fe.bearing(bore(A0), v3(r["A0"] / 2)), fe.bearing(bore(B0), v3(r["B0"] / 2))]
    if np.linalg.norm(r["seat"]) > 1:
        lo, hi = np.minimum(*L.SEAT) - 0.6, np.maximum(*L.SEAT) + 0.6
        lds.append(fe.force({**fe.box([lo[0], -0.1, lo[1]], [hi[0], yi, hi[1]], centroid=True), "normal": v3(-L.FN)}, v3(r["seat"] * -1 / 2 if r["seat"] @ L.FN < 0 else r["seat"] / 2)))
    n3 = v3(M.N)
    fix = [fe.fix(fe.plane("y", 0.0, body=0), "y")]
    ties = []
    for j, y in enumerate((0.0, 15.0)):
        o = M.face_pt(I.M6_Z, O2.D_["base_t_screws"] - 4.0)
        seat = {**fe.box([o[0] - 6, y - 5.6, o[1] - 6], [o[0] + 6, y + 5.6, o[1] + 6], centroid=True), "normal": n3, "body": 0}
        if screws:
            ties.append(fe.tie(seat, fe.plane("z", 64.0, body=j + 1), "xyz" if y else "xz"))      # y of the middle one is held by the mirror plane
            fix.append(fe.fix(fe.plane("z", 60.0, body=j + 1), "xyz"))
        else:
            fix.append(fe.fix(seat, "xyz"))
    lo, hi = (-12, 4) if top_tension else (19, 24)
    fix.append(fe.fix({**fe.box([-326, -0.1, lo], [-296, 24, hi], centroid=True), "normal": [-q for q in n3], "body": 0}, "x", rect=[n3, [0.0, 1.0, 0.0]]))
    top = M.face_pt(D["root_z"][1] + 1.5, 12.0)
    f = max(0.8, size / 0.8)                                       # the finer mesh: 0.8 of every size (0.62 passed the memory cap)
    size = 0.8 * f
    return dict(name=name, geometry=step("bow_screws", anchors, 3) if screws else step("bow_half", bow_half, 1), material=["7075-T6", STEEL, STEEL] if screws else "7075-T6", ties=ties, fix=fix, loads=lds, h=2.6 * f, curvature=int(10 / f),
                refine=[{"at": v3(top, y), "r": 5.0, "h": 0.7 * f} for y in (2, 8)] + [{"at": v3(A0 + L.FN * 6.7, 3.7), "r": 4.0, "h": 0.5 * f}, {"at": v3(A0 + L.R(math.radians(70)) @ L.FN * 6.7, 3.7), "r": 4.0, "h": 0.6 * f}] + [{"at": v3(c, ym), "r": 6.5, "h": size} for c in (A0, B0)], converge=False)


BOW = {"bow_down": ("knock down 185", True), "bow_folded": ("knock folded 35", True), "bow_folded_back": ("knock folded 240", False)}
WHOLE = "387af909b223e22d"                                          # lock_down on the present shape (its side hold took 4 % of the moment: the key's force is 3 % low)
SOFT = {"name": "7075, flat curve", "E": 71700.0, "nu": 0.33, "Sy": SY, "plastic": [[SY, 0.0], [SY + 2, 0.02]]}      # yields at 460 MPa and does not harden: the careful side
CASES = {"key_part": lambda z: key_case("o5_key_part", WHOLE, 0.5 * z), "key_part_yield": lambda z: {**key_case("o5_key_part_yield", WHOLE, 0.5 * z), "material": [SOFT] * 3}, "key_spot_yield": lambda z: {**key_case("o5_key_spot_yield", WHOLE, 0.16 * z, True), "material": [SOFT] * 3}, "key_spot": lambda z: key_case("o5_key_spot", WHOLE, 0.16 * z, True), "lock_down": lambda z: grip_case("o5_lock_down", 0, 195, 0.7 * z), "lock_folded": lambda z: grip_case("o5_lock_folded", 1, 185, 0.7 * z), "arm_folded": lambda z: grip_case("o5_arm_folded", 1, 35, 0.7 * z),
         "bow_down": lambda z: bow_case("o5_bow_down", "knock down 185", True, 0.8 * z), "bow_folded": lambda z: bow_case("o5_bow_folded", "knock folded 35", True, 0.8 * z), "bow_folded_back": lambda z: bow_case("o5_bow_folded_back", "knock folded 240", False, 0.8 * z),
         **{k + "_screws": lambda z, k=k, v=v: bow_case(f"o5_{k}_screws", *v, 0.8 * z, True) for k, v in BOW.items()},
         "contact_bow_down": lambda z: bow_contact_case("o5_bow_down", "knock down 185", 0.8 * z)}
PART = {"key": ("bone", "long link", "key"), "contact": ("bow piece", "pin A0", "pin B0", "block of the bow"), "lock": ("bone", "long link", "key", "pin B"), "arm": ("bone", "long link", "key", "pin B"), "bow": ("bow piece",)}      # the small blocks of the screw cases are left out


def peaks(r, names):
    """The highest places of every body, 2.5 mm apart."""
    q = r.fields()
    X, vm, body, out = q["nodes"], q["vm"], np.asarray(q["body"]) if "body" in q else np.zeros(len(q["tets"]), int), {}
    for i, n in enumerate(names):
        nd = np.unique(q["tets"][body == i])
        if not len(nd):                                            # no pin body in the lean lock solves
            continue
        t, far = nd[np.argsort(-vm[nd])[:1500]], []
        for j in t:
            if all(np.linalg.norm(X[j] - X[m]) > 2.5 for m in far) and len(far) < 6:
                far.append(j)
        lim = 1100.0 if n.startswith("pin") else SY
        extra = {"plastic_strain_most": float(np.nanmax(q["peeq"][nd]))} if "peeq" in q else {}
        out[n] = {**extra, "u_knock": round(float(vm[t[0]]) / lim, 3), "MPa_at_x_y_z": [[round(float(vm[j])), *np.round(X[j], 1).tolist()] for j in far]}
    return out


_run = None


def declare(secs, gb):
    """Tell Winder's queue how long the next solve takes: it picks the lane from this."""
    global _run
    from tools.fe import api
    _run = run = _run or api.ccx.run_ccx
    api.ccx.run_ccx = lambda inp, where, timeout_s, hint=None: run(inp, where, timeout_s, hint={**(hint or {}), "expect_s": secs, "peak_gb": gb})


def record(label, key, kind):
    """A finished solve by its key into fe.json (python fe.py record <label> <key> <kind of case>)."""
    f, r = HERE / "fe.json", fe.load(key)
    out = json.loads(f.read_text(encoding="utf-8"))
    out[label] = {"key": key, "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "reactions_N": {k: np.round(v).tolist() for k, v in r["reactions"].items()}, "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": peaks(r, PART[kind])}
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(label, json.dumps(out[label]))


def main():
    if sys.argv[1:2] == ["record"]:
        return record(*sys.argv[2:5])
    f, fine, coarse = HERE / "fe.json", "--fine" in sys.argv, "--coarse" in sys.argv
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or CASES:
        declare(*((3300.0, 6.0) if fine else (800.0, 4.0)) if n.startswith(("lock", "arm", "contact")) else (280.0, 4.0))      # measured with 4 threads: 14, 5 and 4 min; with 2 much longer
        try:
            r = fe.solve(CASES[n](FINE if fine else COARSE if coarse else 1.0), timeout_s=5400.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = n + ("_fine" if fine else "_coarse" if coarse else "")
        out[k] = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": peaks(r, PART[n.split("_")[0]])}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(out[k]), flush=True)


if __name__ == "__main__":
    main()
