"""HANDLE-CONCEPT: CalculiX check of the metal in the three handles, where the hand calculation leaves the shape to decide
(u about 0.6 and more). Load: the 400 N knock at the grip end, in the folding direction, through the two grip screws.
  pin     12 mm bone; the lock pin is held by the left ear only, so it presses its hole unevenly (one-sided)
  rocker  one 5 mm side plate at the hook's pin
  key     one 5 mm side plate at the two dowels that carry the key
  hub     the hook's fixed hub at the foot of each notch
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


def as_arcs(ring, tol=0.004):
    """The outline as lines and true arcs: the shapes are drawn as fine polygons, whose kinks would read as stress peaks.
    Returns [(i, mid or None, j)] over the ring's points."""
    p = np.asarray(ring.simplify(0.0005).coords)[:-1]
    k = int(np.argmax(np.linalg.norm(p - np.roll(p, 1, 0), axis=1)))       # start after the longest straight
    p = np.roll(p, -k, 0)
    p = np.vstack([p, p[:1]])

    def circle(a, b, c):
        d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        if abs(d) < 1e-9:
            return None
        s = [q @ q for q in (a, b, c)]
        o = np.array([s[0] * (b[1] - c[1]) + s[1] * (c[1] - a[1]) + s[2] * (a[1] - b[1]),
                      s[0] * (c[0] - b[0]) + s[1] * (a[0] - c[0]) + s[2] * (b[0] - a[0])]) / d
        return o, np.linalg.norm(a - o)

    out, i = [], 0
    while i < len(p) - 1:
        best = (i, None, i + 1)
        for j in range(i + 3, len(p)):
            q = p[i:j + 1]
            m = (i + j) // 2
            c = circle(p[i], p[m], p[j])
            if c is None or c[1] > 80:
                break
            mids = (q[1:] + q[:-1]) / 2
            turn = np.degrees(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / c[1])
            if turn > 170 or np.abs(np.linalg.norm(q - c[0], axis=1) - c[1]).max() > tol or np.abs(np.linalg.norm(mids - c[0], axis=1) - c[1]).max() > 4 * tol:
                break
            best = (i, m, j)
        out.append(best)
        i = best[2]
    return p, out


def step(name, part):
    """STEP of the part; not written again when the shape is the same (its date would change the solve's cache key)."""
    f, tag = W / f"{name}.step", W / f"{name}.sha"
    h = hashlib.sha256(repr((part.poly.wkt, part.y0, part.y1, [tuple(map(float, q)) for q in part.holes])).encode()).hexdigest()
    if f.exists() and tag.exists() and tag.read_text() == h:
        return str(f)
    tag.write_text(h)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 0)
    occ = gmsh.model.occ
    n = 0

    def plate(ring):
        nonlocal n
        p, segs = as_arcs(ring)
        n += len(segs)
        P = {i: occ.addPoint(p[i][0], part.y0, p[i][1]) for i, *_ in segs}
        P[len(p) - 1] = P[0]
        ln = [occ.addLine(P[i], P[j]) if m is None else
              occ.addCircleArc(P[i], occ.addPoint(p[m][0], part.y0, p[m][1]), P[j], center=False) for i, m, j in segs]
        s = occ.addPlaneSurface([occ.addCurveLoop(ln)])
        return [e for e in occ.extrude([(2, s)], 0, part.y1 - part.y0, 0) if e[0] == 3]

    b = plate(part.poly.exterior)
    for r in part.poly.interiors:                         # the key's slot
        b, _ = occ.cut(b, plate(r))
    b, _ = occ.cut(b, [(3, occ.addCylinder(x, part.y0 - 1, z, 0, 40, 0, d / 2)) for x, z, d in part.holes])
    occ.remove([e for e in occ.getEntities(0)], False)
    occ.synchronize()
    print(name, n, "edges, area", round(occ.getMass(3, b[0][1]) / (part.y1 - part.y0), 2), "drawn", round(part.area().area, 2), flush=True)
    gmsh.write(str(W / f"{name}.step"))
    gmsh.finalize()
    return str(W / f"{name}.step")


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
    hb = next(q for q in M._rocker()[0] if q.name == "hub")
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
    held = fe.box([-327, -8, -8], [-300, 8, 30], centroid=True)
    name = "hc2_hub_folded" if folded else "hc2_hub_down"
    return dict(name=name, geometry=step(name, hb), material="7075-T6", fix=[fe.fix(held, "xyz")], loads=loads, h=1.6, converge=True)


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
            case("hc2_plate_key", pk, 0.5, key_dowels(k1, k2, d), slot=d), hub_case(True), hub_case(False)]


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
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
