"""HANDLE-CONCEPT: CalculiX check of the metal in the three handles, where the hand calculation leaves the shape to decide
(u about 0.6 and more). Load: the 400 N knock at the grip end, in the folding direction, through the two grip screws.
  pin     12 mm bone; the lock pin is held by the left ear only, so it presses its hole unevenly (one-sided)
  rocker  one 5 mm side plate at the hook's pin
  key     one 5 mm side plate at the two dowels that carry the key
  hub     the hook's and the key's fixed hub, lowered and folded
  ear     the button's left ear, lowered and folded: it carries the lock pin alone
Hub and ears: with the round relief at the bow's lower corner, one piece with the base plate, held above z -5.
The part is linear, so the folded handle (same holes, load the other way) sees the same stresses at the same load.
Two meshes each. Runs on Winder; writes fe_check.json.
"""
import hashlib
import json
import math
import sys
import time

import gmsh
import numpy as np

import interface as I
import mechanisms as M
from tools import fe

STEP = I.ROOT / "scratch" / "handle_fold"
W = STEP


def step(name, part):
    """STEP of the part; not written again when the shape is the same (its date would change the solve's cache key)."""
    f, tag = W / f"{name}.step", W / f"{name}.sha"
    shape = (part.poly.wkt, part.y0, part.y1, [tuple(map(float, q)) for q in part.holes])
    if part.cuts or part.cones:
        shape += (*((q.wkt, a, b) for q, a, b in part.cuts), repr(part.cones), repr(part.ramp))
    h = hashlib.sha256(repr(shape).encode()).hexdigest()
    if f.exists() and tag.exists() and tag.read_text() == h:
        return str(f)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 0)
    occ = gmsh.model.occ
    b = M.occ_part(occ, part)
    occ.remove([e for e in occ.getEntities(0)], False)
    occ.synchronize()
    v, want = sum(occ.getMass(3, e[1]) for e in b), part.volume()
    assert len(b) == 1 and abs(v - want) < 0.005 * want, (name, len(b), v, want)
    gmsh.write(str(f))
    gmsh.finalize()
    tag.write_text(h)
    return str(f)


cross = lambda r, q: r[0] * q[1] - r[1] * q[0]
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def knock(share):
    end = np.array(I.g(I.U_END, 21))
    v = end - M.P
    f = 400.0 * share * np.array([v[1], -v[0]]) / np.linalg.norm(v)      # folding direction (rearward)
    h1, h2 = (np.array(h[:2]) for h in M.GRIP_HOLES)
    k = np.linalg.norm(end - h1) / np.linalg.norm(h2 - h1)
    return [(h2, 8.0, f * k), (h1, 8.0, -f * (k - 1))]


def case(name, part, share, lock, e=0.0, slot=None):
    """lock(grip loads) -> [(centre, hole diameter, force)] that balances the turning load about the folding pin.
    e: height of the ear's force off the middle of the part. The pin is taken as rigid, so its pressure runs in a
    straight line over the thickness (sum F, moment F e); it is put on in four bands."""
    grip = knock(share)
    locks = lock(grip)
    ym, t = (part.y0 + part.y1) / 2, part.y1 - part.y0
    loads = [fe.force(fe.cyl([c[0], ym, c[1]], [0, 1, 0], d / 2, tol=0.05), [q[0], 0, q[1]]) for c, d, q in grip]
    n = 4 if e else 1
    for c, d, F in locks:
        for i in range(n):
            y0, y1 = -t / 2 + t * i / n, -t / 2 + t * (i + 1) / n
            w = (y1 - y0) / t + 12 * e / t ** 3 * (y1 ** 2 - y0 ** 2) / 2
            sel = {**fe.cyl([c[0], ym, c[1]], [0, 1, 0], d / 2, tol=0.1, centroid=True),
                   **fe.box([c[0] - d, ym + y0, c[1] - d], [c[0] + d, ym + y1, c[1] + d])}
            loads.append(fe.bearing(sel, [F[0] * w, 0, F[1] * w]))
    P = M.P
    tip, mid = np.array(I.g(90, 21)), np.array(I.g(45, 12))
    if slot is None:
        fix = [fe.fix(fe.cyl([P[0], ym, P[1]], [0, 1, 0], 4.0, tol=0.05), "x", cyl=[[P[0], ym, P[1]], [0, 1, 0]]),
               fe.stabilize([tip[0], ym, tip[1]], "x")]           # the loads balance: this one carries nothing
    else:                                                 # the folding pin presses one wall of the slot, 5 mm of it
        F = -sum(np.asarray(q) for *_, q in grip) - sum(np.asarray(q) for *_, q in locks)
        w = P + unit(F) * 4.02
        loads.append(fe.force(fe.box([w[0] - 1.2, part.y0 + 0.01, w[1] - 2.5], [w[0] + 1.2, part.y1 - 0.01, w[1] + 2.5], centroid=True), [F[0], 0, F[1]]))
        fix = [fe.stabilize([tip[0], ym, tip[1]], "xz"), fe.stabilize([mid[0], ym, mid[1]], "x")]
    # sideways: the ears or the hub hold the flat faces beside the hole (not its rim, whose nodes have the pin's axes)
    faces = [fe.plane("y", y, **fe.box([P[0] + x0, y - 0.1, P[1] - 10], [P[0] + x0 + 5.5, y + 0.1, P[1] + 10]))
             for y in (part.y0, part.y1) for x0 in (-10.5, 5.0)]
    fix.append(fe.fix(faces, "y"))
    return dict(name=name, geometry=step(name, part), material="7075-T6", fix=fix, loads=loads, h=1.6, converge=True)


def at_hole(c, d, line=None):
    """One lock hole; the force is square to pivot - hole, or along `line` (a hook that pulls)."""
    def f(grip):
        n = unit([-(c - M.P)[1], (c - M.P)[0]]) if line is None else unit(line)
        return [(c, d, -sum(cross(h - M.P, q) for h, _, q in grip) / cross(c - M.P, n) * n)]
    return f


def key_dowels(k1, k2, d):
    """Key force at r 16.7 (square to the slot, plus what the slot does not hold), shared by two dowels as a bolt group."""
    K = M.P + d * 16.7
    px = np.array([d[1], -d[0]])

    def f(grip):
        F = -d * sum(float(q @ d) for *_, q in grip)
        F = F + px * (-(sum(cross(h - M.P, q) for h, _, q in grip) + cross(K - M.P, F)) / cross(K - M.P, px))
        m, s = (k1 + k2) / 2, k1 - k2
        T = cross(K - m, F) / float(s @ s) * np.array([-s[1], s[0]])
        return [(k1, 5.0, F / 2 + T), (k2, 5.0, F / 2 - T)]
    return f


def hub_case(folded):
    """The hook's hub: the tooth presses one wall of a notch, the folding pin its hole, together the 400 N knock.
    Held where it joins the base plate."""
    hb = whole("rocker", "hub")
    q, t, e, up, fl = M.hook_geometry()
    f = fl["near" if folded else "far"]
    end = np.array(I.g(I.U_END, 21))
    v = end - M.P
    ext = (-1 if folded else 1) * 400.0 * np.array([v[1], -v[0]]) / np.linalg.norm(v)     # unfolding when folded, folding when down
    n = (f["k"] - f["c"]) / f["rho"]
    onto = -cross(v, ext) / cross(f["k"] - M.P, n) * n                 # what the hub gives the tooth
    a = -math.radians(I.FOLD if folded else 0.0)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    k, c = M.P + R @ (f["k"] - M.P), M.P + R @ (f["c"] - M.P)
    tooth, ext = R @ -onto, R @ ext
    pin = ext - tooth
    wall = {**fe.cyl([c[0], 0, c[1]], [0, 1, 0], f["rho"], tol=0.05), **fe.box([k[0] - 3, -8, k[1] - 3], [k[0] + 3, 8, k[1] + 3], centroid=True)}
    loads = [fe.force(wall, [tooth[0], 0, tooth[1]]),
             fe.bearing(fe.cyl([M.P[0], 0, M.P[1]], [0, 1, 0], 4.0, tol=0.05), [pin[0], 0, pin[1]])]
    return held("hc3_hub_folded" if folded else "hc3_hub_down", hb, loads)


def whole(name, part):
    p = next(q for q in M.BUILD[name]()[0] if q.name == part)
    p.poly, p.whole = p.whole, None
    return p


def held(name, part, loads):
    box = fe.box([-327, part.y0 - 1, -5], [-300, part.y1 + 1, 30], centroid=True)
    return dict(name=name, geometry=step(name, part), material="7075-T6", fix=[fe.fix(box, "xyz")], loads=loads, h=1.6, converge=True)


def flat(k, n, y0, y1, half=3.0):
    """The flat (or nearly) wall through k with normal n, as a cylinder of 600 mm radius."""
    c = np.asarray(k) - n * 600.0
    return {**fe.cyl([c[0], 0, c[1]], [0, 1, 0], 600.0, tol=0.03),
            **fe.box([k[0] - half, y0, k[1] - half], [k[0] + half, y1, k[1] + half], centroid=True)}


def on_hub(folded, r):
    """Knock at the grip end as the fixed part feels it: force (bow frame) and place of the lock at r mm, square to it."""
    v = np.array(I.g(I.U_END, 21)) - M.P
    return (-1 if folded else 1) * 400.0 * np.linalg.norm(v) / r


def turned(p, folded):
    a = -math.radians(I.FOLD if folded else 0.0)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ np.asarray(p, float)


def key_hub(folded):
    """The key presses one flank of its slot (the folding way when down, the unfolding way when folded)."""
    hb = whole("key", "hub")
    d = np.array([math.cos(math.radians(M.KEY_DIR)), math.sin(math.radians(M.KEY_DIR))])
    side = -1.0 if folded else 1.0                # folding moves a point below the pin rearward
    px = np.array([d[1], -d[0]]) * side
    w = math.radians(M.WEDGE)
    n = px * math.cos(w) - d * math.sin(w)        # into the hub, square to the flank
    r = 16.7
    k = M.P + d * r + px * (5.0 + 3.5 * M.TAPER)
    f = abs(on_hub(folded, r)) * n
    kn, nn = M.P + turned(k - M.P, folded), turned(n, folded)
    f, ext = turned(f, folded), turned(px * 400.0, folded)
    pin = ext - f
    loads = [fe.force(flat(kn, nn, -8, 8, 4.5), [f[0], 0, f[1]]),
             fe.bearing(fe.cyl([M.P[0], 0, M.P[1]], [0, 1, 0], 4.0, tol=0.05), [pin[0], 0, pin[1]])]
    return held("hc3_keyhub_folded" if folded else "hc3_keyhub_down", hb, loads)


def ear_case(folded):
    """The lock pin presses the outer 3 mm of the ear's tapered hole. The folding pin's force, mostly on this ear
    too (yaw balance) and against the lock's, is left out here: the result is on the high side.
    The force is spread over the 120 deg of wall that faces it (a cone's pressure alone would also push sideways)."""
    p = whole("pin", "ear left")
    x, z, d0, d1 = p.cones[1 if folded else 0]
    v = np.array([x, z]) - M.P
    r = np.linalg.norm(v)
    f = on_hub(folded, r) * np.array([v[1], -v[0]]) / r
    y1 = p.y0 + M.ENGAGED
    dm = d0 + (d1 - d0) * M.ENGAGED / 2 / (p.y1 - p.y0)
    sel = {**fe.cyl([x, 0, z], [0, 1, 0], dm / 2, tol=0.45, centroid=True, normal=[-f[0] / np.linalg.norm(f), 0.0, -f[1] / np.linalg.norm(f)]), **fe.box([x - 6, p.y0 - 0.1, z - 6], [x + 6, y1, z + 6])}
    return held("hc3_ear_folded" if folded else "hc3_ear_down", p, [fe.force(sel, [f[0], 0, f[1]])])


def cases():
    p, _ = M._pin()
    bone = next(q for q in p if q.name == "bone")
    c1 = np.array(bone.holes[1][:2])
    r_, _ = M._rocker()
    pr = next(q for q in r_ if q.name == "plate right")
    qx, t, e, up, fl = M.hook_geometry()
    k_, _ = M._key()
    pk = next(q for q in k_ if q.name == "plate right")
    d = np.array([math.cos(math.radians(M.KEY_DIR)), math.sin(math.radians(M.KEY_DIR))])
    k1, k2 = (np.array(h[:2]) for h in pk.holes[:2])
    far = fl["far"]
    return [case("hc2_bone_pin", bone, 1.0, at_hole(c1, 8.0), e=M.EAR0 + M.ENGAGED / 2),
            case("hc2_plate_rocker", pr, 0.5, at_hole(qx, 6.0, far["k"] - far["c"])),
            case("hc3_plate_key", pk, 0.5, key_dowels(k1, k2, d), slot=d), hub_case(True), hub_case(False),
            key_hub(False), key_hub(True), ear_case(False), ear_case(True)]


def main():
    f = I.HERE / "fe_check.json"
    out = json.loads(f.read_text(encoding="utf-8")) if len(sys.argv) > 1 else {}          # names given: only those
    for c in cases():
        if len(sys.argv) > 1 and c["name"] not in sys.argv[1:]:
            continue
        for left in (2, 1, 0):
            try:
                r = fe.solve(c)
                break
            except fe.FEError as err:                     # the queue folder is briefly locked now and then
                if not left or "Permission denied" not in str(err):
                    raise
                time.sleep(10)
        out[c["name"]] = {"key": r["key"], "peak_vm_MPa": round(float(r.peak_vm), 1), "u_yield_460": round(float(r.peak_vm) / 460, 3),
                          "peak_at_B": [round(float(v), 1) for v in r.peak_at], "converged": bool(r.converged),
                          "change_pct": round(float(r["change_pct"]), 1), "max_disp_mm": round(float(r["max_disp"]), 3),
                          "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        print(out[c["name"]], flush=True)
        print(str(r)[:1500], flush=True)
        if len(sys.argv) > 1:                             # two runs side by side: keep what the other one wrote
            out = {**json.loads(f.read_text(encoding="utf-8")), c["name"]: out[c["name"]]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
