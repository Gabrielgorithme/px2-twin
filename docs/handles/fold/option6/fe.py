"""HANDLE-DESIGN-6: CalculiX solves of the metal on the final shape, on Winder. Writes fe.json.

Load: the 400 N knock at the grip end (assumed, once, no yield), in the worst of 72 directions per part (loads.py). Halves: y = 0 is a mirror plane.
  tongue_down    bone, both links, the whole key piece, the tongue: real contact at the lip and in the bar's slot; the links hold the bone as they do
  body_down      HandleMiddle with its tongue, whole, held round its four M4 screws, the lip loaded
  lock_folded    left bone, long link, the whole key piece: real contact between cam, first bar and the bone's slot
  arm_folded     the same, largest pull on pin A
  side_*         150 N sideways at the middle of the grip: bone, links and pins
  bow_*          half the bow piece, linear: pin forces on the holes, held under the M6 heads in the mean and on the bow's face
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/fe.py [case ...] [--fine]
"""
import hashlib
import inspect
import json
import math
import sys

import gmsh
import numpy as np

import links as L
import loads as Q
import bodies as S
from links import A0, B0, A, B, D, HERE, I, M, O2, loc
from tools import fe

W = S.W
KC = 2.0e5
FINE = 0.72                                                       # every size of the second mesh, against the first
v3 = lambda p, y=0.0: [float(p[0]), float(y), float(p[1])]
STEEL = {"name": "hardened dowel", "E": 210000.0, "nu": 0.3, "Sy": 1100.0}
SY, FAT = 460.0, 338.0
P8 = D["pin_d"]
HOO = 1                                                            # 2 stops with an error on some of these meshes


def step(name, make, n):
    """STEP written once per shape (sizes and the functions that build it): its bytes are part of the solve's cache key."""
    src = hashlib.sha256((name + json.dumps(D, sort_keys=True) + "".join(inspect.getsource(q) for q in (S.bone, S.long_link, S.short_link, S.key, S.body_middle, S.bow_piece, S.foot_bead, S.grub, grip_bodies, down_bodies, anchors)) + open(L.__file__, encoding="utf-8").read()).encode()).hexdigest()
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


def alone(tag, **make):
    """each part alone in the kernel, then all of them in one model, in this order"""
    for n, g in make.items():
        S.begin(n)
        q = g()
        S.occ.synchronize()
        assert len(q) == 1, (n, len(q))
        S.occ.remove([e for e in S.occ.getEntities(3) if e not in q], recursive=True)
        gmsh.write(str(W / f"_fe_{tag}_{n}.brep"))
        gmsh.finalize()
    S.begin(tag)
    return [[e for e in S.occ.importShapes(str(W / f"_fe_{tag}_{n}.brep")) if e[0] == 3] for n in make]


bone_part = lambda: S.cut(S.bone(1, plain=True, slot=0.0), S.plate(L.O2.below(-104), 0, 20))      # below the second screw the grip carries nothing new
key_part = lambda: S.both(S.key(), half_space(0, 60))


def grip_bodies():
    """bone, long link turned to its folded notch, half the key piece, all in the lowered handle's frame"""
    b, k, e = alone("folded", bone=bone_part, link=lambda: S.long_link(True), key=key_part)
    S.occ.rotate(k, B[0], 0, B[1], 0, 1, 0, -math.radians(L.REL))
    return b + k + e


def down_bodies():
    """bone, long link, half short link, half key piece, half tongue"""
    return sum(alone("down", bone=bone_part, link=lambda: S.long_link(True), short=lambda: S.both(S.short_link(True), half_space(0, 60)), key=key_part, tongue=lambda: S.plate(L.tongue(True), 0, D["tongue_half"], 0.004)), [])


def in_handle(vec, s):
    return L.R(L.pose(s)[1]).T @ np.asarray(vec, float)


YI, YB, YL, YO = D["plate_in"], D["plate_out"], D["long_in"], D["long_out"]
YM, YK = (YI + YB) / 2, (YL + YO) / 2
hole = lambda c, d, body, y: fe.cyl(v3(c, y), [0, 1, 0], d / 2, tol=0.05, body=body)
near = lambda c, k, y0, y1, body: {**fe.box([c[0] - k, y0, c[1] - k], [c[0] + k, y1, c[1] + k], centroid=True), "body": body}
flat = lambda y, body, *cs: [fe.plane("y", y, **fe.box([c[0] - k, y - 0.1, c[1] - k], [c[0] + k, y + 0.1, c[1] + k]), body=body) for c, k in cs]
away = lambda c, to, d: np.asarray(c) + L.unit(np.asarray(to) - c) * d


def end_load(F):
    """half the knock F at the grip end, as statically equal forces on the clamp screws' holes of the bone"""
    h1, h2 = L.screw_at()[0], L.screw_at()[1]
    a = h2 - h1
    n = np.array([-a[1], a[0]]) / np.linalg.norm(a)
    pair = n * L.cr(Q.END - h2, F) / np.linalg.norm(a)
    return [fe.force(hole(h2, D["screw_d"], 0, YM), v3(F + pair)), fe.force(hole(h1, D["screw_d"], 0, YM), v3(-pair))]


def key_hold(body):
    """the springs: the key's front end may not slide along itself; it stays in the middle"""
    ux = v3(L.U)
    c = np.array(L.loc(L.UP - D["travel"] / 2, L.TR))
    return [fe.fix(fe.plane("y", 0.0, body=body), "y"), fe.fix({**near(c, 5.0, -0.1, 5.0, body), "normal": ux}, "x", rect=[ux, [0.0, 1.0, 0.0]])]


def grip_case(name, deg, size=0.6):
    """folded; the holes of pin B are tied in the mean, as a round pin does; contact at both ends of the first bar"""
    r = Q.solve(*Q.cases()[f"knock folded {deg}"])
    F = in_handle(400.0 * np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))]), 1) / 2
    b0 = B + L.R(math.radians(L.REL)) @ (B0 - B)
    hk = D["key_h"] / 2
    kc, ks = np.array(loc((D["key_tip"] + D["cam_out"]) / 2, 0)), np.array(loc(D["key_tip"] + D["key_len"] / 2, 0))
    con = [fe.contact(near(kc, 5.6, YL + 0.01, YO - 0.01, 2), near(kc, 6.0, YL + 0.01, YO - 0.01, 1), mu=0.0, k=KC),
           fe.contact(near(ks, 5.6, YI - 0.1, YB + 0.1, 2), near(ks, 6.0, YI + 0.01, YB - 0.01, 0), mu=0.0, k=KC)]
    fix = [fe.fix(hole(b0, P8, 1, YK), "x", cyl=[v3(b0), [0, 1, 0]]),
           fe.fix(flat(YO, 1, (away(b0, B, 9.5), 2.8), (away(b0, B, 14.0), 2.8), (away(B, b0, 9.0), 2.6)), "y"),
           fe.fix(flat(YI, 0, (L.screw_at()[0], 5.5), (L.screw_at()[1], 5.5), (away(B, A, -7.0), 2.0)), "y"), *key_hold(2)]
    if r["mode"] == "seat":                                        # the short link sits on its seat and the key carries nothing: the loads balance by themselves, so this only stops a free turn (its force must read about 0)
        fix.append(fe.fix(fe.plane("z", -104.0, body=0), "x"))
    return dict(name=name, geometry=step("grip_folded", grip_bodies, 3), material=["7075-T6"] * 3, ties=[fe.tie(hole(B, P8, 0, YM), hole(B, P8, 1, YK), "xz")], fix=fix,
                loads=[*end_load(F), fe.bearing(hole(A, P8, 0, YM), v3(in_handle(r["A"], 1) / 2))], contacts=con, first_inc=1.0, h=2.7 * size / 0.6, curvature=6, high_order_optimize=HOO,
                refine=[{"at": v3(loc(D["key_tip"] + 2, t), 11), "r": 4.0, "h": size} for t in (-hk, hk)] + [{"at": v3(loc(D["key_tip"] + D["key_len"] / 2, t), 8.5), "r": 4.0, "h": size} for t in (-hk, hk)] + [{"at": v3(c, YM), "r": 5.0, "h": 1.7} for c in (A, B)], converge=False)


def down_case(name, deg, size=0.6):
    """down; the links are bodies: tied to the bone's holes in the mean, turning on fixed pins of the bow; contact lip on bar and bar in the bones' slot"""
    F = 400.0 * np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))]) / 2
    h = D["tongue_half"]
    kh, kb = Q.HOOK, np.array(loc((D["bar"][0] + D["bar"][1]) / 2, (D["bar"][2] + D["bar"][3]) / 2))
    con = [fe.contact(near(kh, 3.6, -0.1, h + 0.01, 4), near(kh, 4.0, -0.1, h + 0.1, 3), mu=0.0, k=KC), fe.contact(near(kb, 7.0, YI - 0.1, YB + 0.1, 3), near(kb, 7.4, YI + 0.01, YB - 0.01, 0), mu=0.0, k=KC)]
    fix = [fe.fix(hole(B0, P8, 1, YK), "x", cyl=[v3(B0), [0, 1, 0]]), fe.fix(hole(A0, P8, 2, 2.0), "x", cyl=[v3(A0), [0, 1, 0]]),
           fe.fix(flat(YO, 1, (away(B0, B, 9.5), 2.8), (away(B0, B, 14.0), 2.8), (away(B, B0, 9.0), 2.6)), "y"), fe.fix(fe.plane("y", 0.0, body=2), "y"), fe.fix(fe.plane("y", 0.0, body=4), "y"),
           fe.fix(flat(YI, 0, (L.screw_at()[0], 5.5), (L.screw_at()[1], 5.5), (away(B, A, -7.0), 2.0)), "y"), *key_hold(3),
           fe.fix({**fe.box([-330, -1, -20.0], [-285, 5, -10], centroid=True), "body": 4}, "xyz")]
    bar = [(u, t) for u in (D["bar"][0] + 1, D["bar"][1] - 1) for t in D["bar"][2:]]
    return dict(name=name, geometry=step("grip_down", down_bodies, 5), material=["7075-T6"] * 5, ties=[fe.tie(hole(B, P8, 0, YM), hole(B, P8, 1, YK), "xz"), fe.tie(hole(A, P8, 0, YM), hole(A, P8, 2, 2.0), "xz")], fix=fix,
                loads=end_load(F), contacts=con, first_inc=1.0, h=2.7 * size / 0.6, curvature=6, high_order_optimize=HOO,
                refine=[{"at": v3(kh, 1.0), "r": 4.5, "h": size}, {"at": v3(kh, 4.0), "r": 4.5, "h": size}] + [{"at": v3(loc(*q), 6.0), "r": 3.0, "h": size} for q in bar], converge=False)


def body_case(name, size=0.6):
    """HandleMiddle: the lip pushed down by the bar at its largest pull; the four M4 screws and the parts beside it hold its holes round"""
    F = -Q.HOOK_N * Q.solve(*Q.cases()["knock down 195"])["tongue"]
    h = D["tongue_half"]
    on = {**fe.box([Q.HOOK[0] - 3, -h - 0.1, Q.HOOK[1] - 1.5], [Q.HOOK[0] + 3, h + 0.1, Q.HOOK[1] + 1.5], centroid=True), "normal": v3(Q.HOOK_N)}
    m4 = [(-304.95, -0.15), (-272.65, 4.45), (-279.25, 12.95), (-290.35, -13.25)]
    root = v3(loc(D["tongue_u"][1], D["bar"][2]), 0.0)
    return dict(name=name, geometry=step("body", S.body_middle, 1), material="7075-T6", fix=[fe.fix(fe.cyl(v3(c), [0, 1, 0], 2.05, tol=0.06), "xyz") for c in m4],
                loads=[fe.force(on, v3(F))], h=2.6 * size / 0.6, curvature=8, refine=[{"at": [root[0], y, root[2]], "r": 3.5, "h": size} for y in (-3.0, 0.0, 3.0)] + [{"at": [root[0] - 2, y, L.TOP_Z], "r": 6.0, "h": 2 * size} for y in (-3.0, 3.0)], converge=False)


def side_bodies(folded):
    """left half for a sideways push: bone with its three spacers, long link, half short link, the four half pins; in the handle's lowered frame"""
    def make():
        sp = lambda c: S.cut(S.cyl(c, D["spacer_d"], 0, YI + 1.0), S.cyl(c, D["screw_d"], -1, YI + 2))
        q = alone("side", bone=lambda: S.fuse(bone_part(), *[sp(c) for c in L.screw_at()[:2]]), link=lambda: S.long_link(True), short=lambda: S.both(S.short_link(True), half_space(0, 60)))
        pins = [S.cyl(c, P8, 0, h) for c, h in ((A, 9.0), (A0, 9.0), (B, YO), (B0, YO))]
        if folded:
            S.occ.rotate(q[1] + pins[3], B[0], 0, B[1], 0, 1, 0, -math.radians(L.REL))
            S.occ.rotate(q[2] + pins[1], A[0], 0, A[1], 0, 1, 0, -REL_A)
        return sum(q, []) + sum(pins, [])
    return make


REL_A = L.pose(1)[2] - L.pose(1)[1]                                 # the short link folded, seen from the handle


def side_case(name, folded, size=1.0):
    """150 N sideways at the second clamp screw, near the middle of the hand (assumed): left half, the other side moves the opposite way in the side
    view and the same way sideways. Pins carry the bones in the mean, the links hold their pins at two depths, the ears hold the pins round. The
    touching side faces, the tongue and the stop are left out, which is the careful side. Linear."""
    a0 = A + L.R(REL_A) @ (A0 - A) if folded else A0
    b0 = B + L.R(math.radians(L.REL)) @ (B0 - B) if folded else B0
    on = lambda c, body, y0, y1: {**fe.cyl(v3(c), [0, 1, 0], P8 / 2, tol=0.05, body=body), **fe.box([c[0] - 5, y0, c[1] - 5], [c[0] + 5, y1, c[1] + 5], centroid=True)}
    m, c1, c2, mid = (YI + 0.5, YB - 1.0), (YL + 0.4, YL + 1.8), (YO - 1.6, YO), (1.8, 3.2)      # kept apart: no node in two ties
    ties = [fe.tie(on(A, 0, *m), on(A, 3, *m), "xz"), fe.tie(on(B, 0, *m), on(B, 5, *m), "xyz"), fe.tie(on(A, 2, *mid), on(A, 3, *mid), "xyz"), fe.tie(on(a0, 2, *mid), on(a0, 4, *mid), "xyz")]
    for c, k in ((B, 5), (b0, 6)):
        ties += [fe.tie(on(c, 1, *y), on(c, k, *y), d) for y, d in ((c1, "xz"), (c2, "xyz"))]
    fix = [fe.fix(fe.plane("y", 0.0, body=k), "xyz" if k == 6 else "xz") for k in (0, 2, 3, 4, 5, 6)] + [fe.fix(on(c, k, *m), "x", cyl=[v3(c), [0, 1, 0]]) for c, k in ((a0, 4), (b0, 6))] + [fe.fix(fe.plane("y", 9.0, body=4), "y")]
    h2 = L.screw_at()[1]
    return dict(name=name, geometry=step("side_folded" if folded else "side_down", side_bodies(folded), 7), material=["7075-T6"] * 3 + [STEEL] * 4, ties=ties, fix=fix, loads=[fe.force(hole(h2, D["screw_d"], 0, YM), [0.0, 75.0, 0.0])],
                h=2.4 * size, curvature=8, high_order_optimize=HOO, refine=[{"at": v3(c, y), "r": 6.0, "h": 0.8 * size} for c in (A, a0, B, b0) for y in (4.0, 11.9)], converge=False)


def bow_half():
    return S.both(S.bow_piece(), half_space(0, 60))


def anchors():
    return S.both(S.bow_piece(), half_space(0, 60)) + [(3, S.occ.addBox(-250, y, 60, 4, 4, 4)) for y in (0.0, 15.0)]


def bow_case(name, key, size=0.8, screws=False):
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
    lo, hi = (-12, 4) if Q.foot(r) > 0 else (19, 24)              # a turn that pulls the plate's top off the bow presses its lower end on it, and the other way round
    fix.append(fe.fix({**fe.box([-326, -0.1, lo], [-296, 24, hi], centroid=True), "normal": [-q for q in n3], "body": 0}, "x", rect=[n3, [0.0, 1.0, 0.0]]))
    top = M.face_pt(D["root_z"][1] + 1.5, 12.0)
    f = max(0.8, size / 0.8)                                       # the finer mesh: 0.8 of every size (0.62 passed the memory cap)
    size = 0.8 * f
    return dict(name=name, geometry=step("bow_screws", anchors, 3) if screws else step("bow_half", bow_half, 1), material=["7075-T6", STEEL, STEEL] if screws else "7075-T6", ties=ties, fix=fix, loads=lds, h=2.6 * f, curvature=int(10 / f), high_order_optimize=HOO,
                refine=[{"at": v3(top, y), "r": 5.0, "h": 0.7 * f} for y in (2, 8)] + [{"at": v3(A0 + L.FN * 6.7, 3.7), "r": 4.0, "h": 0.5 * f}, {"at": v3(A0 + L.R(math.radians(70)) @ L.FN * 6.7, 3.7), "r": 4.0, "h": 0.6 * f}] + [{"at": v3(c, ym), "r": 6.5, "h": size} for c in (A0, B0)], converge=False)


BOW = {"bow_down": "knock down 0", "bow_down_back": "knock down 170", "bow_folded": "knock folded 35", "bow_folded_turn": "knock folded 55", "bow_folded_back": "knock folded 240"}
CASES = {"tongue_down": lambda z: down_case("o6_tongue_down", 195, 0.6 * z), "body_down": lambda z: body_case("o6_body_down", 0.6 * z), "lock_folded": lambda z: grip_case("o6_lock_folded", 135, 0.55 * z), "arm_folded": lambda z: grip_case("o6_arm_folded", 35, 0.6 * z),
         "side_down": lambda z: side_case("o6_side_down", False, z), "side_folded": lambda z: side_case("o6_side_folded", True, z),
         **{k: lambda z, k=k, v=v: bow_case(f"o6_{k}", v, 0.8 * z, True) for k, v in BOW.items()}}
PART = {"tongue": ("bone", "long link", "short link", "key", "tongue"), "body": ("body middle",), "lock": ("bone", "long link", "key"), "arm": ("bone", "long link", "key"), "bow": ("bow piece",), "side": ("bone", "long link", "short link", "pin A", "pin A0", "pin B", "pin B0")}      # the small blocks of the screw cases are left out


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


def main():
    f, fine = HERE / "fe.json", "--fine" in sys.argv
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or CASES:
        declare(*((3300.0, 6.0) if fine else (800.0, 4.0)) if n.startswith(("lock", "arm", "tongue")) else (280.0, 4.0))
        try:
            r = fe.solve(CASES[n](FINE if fine else 1.0), timeout_s=5400.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = n + ("_fine" if fine else "")
        out[k] = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "reactions_N": {k: np.round(v).tolist() for k, v in r["reactions"].items()}, "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": peaks(r, PART[n.split("_")[0]])}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(out[k]), flush=True)


if __name__ == "__main__":
    main()
