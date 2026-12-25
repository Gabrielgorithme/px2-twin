"""DRYFIRE-PARTS: Tensioner, knob and shoulder screw in one contact solve (CalculiX, `simulated`), at the settled dry-fire load.

TENSIONER-SLOT-CONTACT's model (docs/tens_resolve/slot_contact/cases.py: half part, handle clamp, washer drawn too high for the
preload, friction 0.2 `assumed`) with the new joint: ISO 7379 screw, shoulder d 8 x 12, thread M6, head d 13 x 5.5; the knob is a plain ring
with an 8.1 bore, LOOSE on the shoulder (contact at its bore and under the head). The thread is a bar of its core diameter, 4.77.
Bodies: 0 wing 7075, 1 knob 7075, 2 screw + washer + nut, steel.
Elastic unless ep: then the wing and knob follow slot_contact's curve (460 MPa, 530 at 8 %).

    python -m docs.dryfire.parts.tens <case> ...      -> tens.json
    python -m docs.dryfire.parts.tens ring <knob> ... -> ring.json   (the knob alone, quick)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.parts import geom as G
from docs.tens_resolve.slot_contact import cases as sc

HERE = Path(__file__).resolve().parent
D = sc.D
GAP = 0.05
RS, RC, DK, K_HEAD = SCREW = 4.0, 2.387, 6.5, 5.5                       # ls: shoulder's length, 12 or 16
T = np.array([-D[1], D[0]])
TIP = 24.0


M8 = dict(RS=5.0, RC=3.23, DK=8.0, K_HEAD=7.0)                 # shoulder d 10, thread M8 (core 6.47), head d 16 x 7


def band(R, foot_r):
    """Half height of the groove where both its sides are there."""
    return float(np.sqrt(1.5**2 - (R - foot_r) ** 2))


def joint(gmsh, zt, zb, delta, knob_r=7.5, bore=4.05, kc=0.0, ls=12.0, zg=20.0, m8=False, kr=0.0, zs=18.0, foot_r=0.0, wash=()):
    """Knob and screw. zt: knob's top face, zb: wing's underside. m8: the next size of shoulder screw. kr: round at the bore's lower end, in place of kc there. zs: the wing's top, the knob's seat.
    foot_r: knob's radius below the groove, when smaller than knob_r: no thin lip under the cable; the groove is then cut in two
    bands, so that the rope's pressure stops on an edge of the mesh. wash: washer's radius and thickness, in place of 8 (6 for M6) x 1.5."""
    RS, RC, DK, K_HEAD = M8.values() if m8 else SCREW
    occ = gmsh.model.occ
    s = G.F + GAP * D
    k = s + (bore - RS) * D
    knob, _ = occ.cut([(3, occ.addCylinder(k[0], k[1], zs, 0, 0, zt - zs, knob_r))],
                      [(3, occ.addCylinder(k[0], k[1], zs - 1.0, 0, 0, 12.0, bore)), *([] if foot_r else [(3, occ.addTorus(k[0], k[1], zg, knob_r, 1.5))])])
    if foot_r:
        b = band(knob_r, foot_r)
        for z0, z1 in ((-b, b), (b, 2.0), (-2.0, -b)):
            t, _ = occ.intersect([(3, occ.addTorus(k[0], k[1], zg, knob_r, 1.5))], [(3, occ.addCylinder(k[0], k[1], zg + z0, 0, 0, z1 - z0, knob_r + 3.0))])
            knob, _ = occ.cut(knob, t)
    if kc:                                                       # kc x 45 deg at both ends of the knob's bore
        o = 0.2
        if not kr:
            low = [(3, occ.addCone(k[0], k[1], zs - o, 0, 0, kc + o, bore + kc + o, bore))]
        else:                                                    # a ring kr x kr less a torus, so the round meets the bore and the foot smoothly
            low, _ = occ.cut([(3, occ.addCylinder(k[0], k[1], zs - o, 0, 0, kr + o, bore + kr))], [(3, occ.addTorus(k[0], k[1], zs + kr, bore + kr, kr))])
        knob, _ = occ.cut(knob, low + [(3, occ.addCone(k[0], k[1], zt - kc, 0, 0, kc + o, bore, bore + kc + o))])
    if foot_r:
        rim, _ = occ.cut([(3, occ.addCylinder(k[0], k[1], zs - 1.0, 0, 0, zg - zs + 1.0, knob_r + 1.0))], [(3, occ.addCylinder(k[0], k[1], zs - 1.0, 0, 0, zg - zs + 1.0, foot_r))])
        knob, _ = occ.cut(knob, rim)
    x, y = s
    rw, tw = wash or (8.0 if m8 else 6.0, 1.5)
    ze = zt - ls
    if ze < zb + 0.05:
        raise RuntimeError(f"the shoulder (ends z {ze}) would bottom on the washer (z {zb})")
    parts = [(3, occ.addCylinder(x, y, ze, 0, 0, ls, RS)), (3, occ.addCylinder(x, y, zt, 0, 0, K_HEAD, DK)),
             (3, occ.addCylinder(x, y, zb - 5.0 - tw, 0, 0, ze - zb + 5.0 + tw, RC)), (3, occ.addCylinder(x, y, zb - 5.0 - tw, 0, 0, 5.0, RC + 2.613))]
    ring, _ = occ.cut([(3, occ.addCylinder(x, y, zb - tw, 0, 0, tw + delta, rw))], [(3, occ.addCylinder(x, y, zb - tw, 0, 0, tw + 0.5, RC + 0.813))])
    steel, _ = occ.fuse(parts[:1], parts[1:] + ring)
    return knob, steel


def build(gmsh, zt=22.0, delta=0.03, bore=4.05, kc=0.0, ls=12.0, knob_r=7.5, zg=20.0, tip=False, m8=False, kr=0.0, foot_r=0.0, wash=(), **p):
    occ = gmsh.model.occ
    w = G.wing(gmsh, **p)
    if tip:                                                      # the wing's end alone, held at y 24: to compare knobs and slot edges
        w, _ = occ.intersect(w, [(3, occ.addBox(-260, TIP, 0, 90, 60, 40))])
    knob, steel = joint(gmsh, zt, G.Z_BOT - p.get("drop", 0.0), delta, bore=bore, kc=kc, ls=ls, knob_r=knob_r, zg=zg, m8=m8, kr=kr, zs=G.Z_TOP + p.get("rise", 0.0), foot_r=foot_r, wash=wash)
    occ.synchronize()
    if len(knob) != 1 or len(steel) != 1:
        raise RuntimeError(f"joint bodies {knob} {steel}")
    # bodies are numbered by tag: copies, in order
    old = w + knob + steel
    new = [occ.copy([q])[0] for q in old]
    occ.remove(old, recursive=True)
    occ.synchronize()
    if [t for _, t in new] != sorted(t for _, t in new):
        raise RuntimeError(f"body order {new}")


def rope(K, R, zg, Ts, foot_r=0.0):
    """The eye round the back half of the groove: a rope pulled at both ends without friction presses the same all round, so
    pressure = Ts / (projected area). Selected by balls strung along the groove's centre line: a half space takes in the bore too.
    foot_r: the groove's lower side then ends at that radius. The rope presses on the same height above and below its middle (a pressure on the
    whole of an uneven groove would lift the knob, 3250 N in the first w10, thrown away), so the same pull presses harder on a narrower band."""
    from tools import fe
    a0 = np.arctan2(-D[1], -D[0])
    at = [K + R * np.array([np.cos(a0 + t), np.sin(a0 + t)]) for t in np.radians(np.arange(-84, 85, 4))]
    area = 2 * (R * 2.948 - (1.5**2 * np.arcsin(1.474 / 1.5) + 1.474 * np.sqrt(1.5**2 - 1.474**2)))
    if foot_r:
        a, seg = np.sqrt(1.5**2 - (R - foot_r) ** 2), lambda z: 0.5 * (z * np.sqrt(1.5**2 - z * z) + 1.5**2 * np.arcsin(z / 1.5))
        area = 4 * (R * a - seg(a))
    b = band(R, foot_r) if foot_r else 1.49
    box = [[-260, 0, zg - b], [-170, 60, zg + b]]
    return fe.pressure([{"ball": [q[0], q[1], zg, 1.62], "box": box, "body": 1, "centroid": True} for q in at], Ts / area)


def ring_build(gmsh, foot=False, **p):
    """The knob and a bare shoulder alone. foot: a plate with the slot's width of hole and its R1 edge under it, in place of the loose block."""
    occ = gmsh.model.occ
    k, s = joint(gmsh, zb=6.4, delta=0.0, ls=16.0, **p)
    occ.synchronize()
    s, _ = occ.intersect(s, [(3, occ.addBox(-260, 0, 16.0, 90, 60, p["zt"] - 16.0))])
    box = occ.addBox(-200, 30, 0, 1, 1, 1)                       # body 0 of the full model: a loose block, held
    b = [(3, box)]
    if foot:
        occ.remove(b, recursive=True)
        x, y = G.F
        b, _ = occ.cut([(3, occ.addCylinder(x, y, 14.0, 0, 0, 4.0, 12.0))], [(3, occ.addCylinder(x, y, 13.0, 0, 0, 6.0, 6.05 if p.get("m8") else 5.05))])
    old = b + k + s
    new = [occ.copy([q])[0] for q in old]
    occ.remove(old, recursive=True)
    occ.synchronize()
    if [t for _, t in new] != sorted(t for _, t in new):
        raise RuntimeError(f"body order {new}")


def ring(name, wrap, knob_r=7.5, bore=4.05, kc=0.5, zt=23.0, zg=20.0, h=0.6, Ts=5050.0, tag="r1", foot=False, kr=0.0, m8=False, foot_r=0.0):
    """Quick comparison of knobs: the knob pressed on a held steel shoulder, its foot free to slide. Contact at the bore only."""
    from tools import fe
    RS = M8["RS"] if m8 else SCREW[0]
    S = G.F + GAP * D
    K = S + (bore - RS) * D
    m = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}
    c = dict(name=name, h=1.4, curvature=0, converge=False, first_inc=1.0, second_order_linear=1, high_order_optimize=0, refine=[dict(at=[K[0], K[1], 20.0], r=knob_r + 0.2, h=h)],
             geometry={"py": "docs.dryfire.parts.tens:ring_build", "cache_tag": tag, "args": dict(zt=zt, zg=zg, bore=bore, kc=kc, knob_r=knob_r, **(dict(foot=True) if foot else {}), **(dict(kr=kr) if kr else {}), **(dict(m8=True) if m8 else {}), **(dict(foot_r=foot_r) if foot_r else {}))},
             material=[m, dict(m), {"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": 1080.0}])
    c["fix"] = [fe.fix(fe.plane("z", 0.0, body=0)), fe.fix(fe.plane("z", 16.0, body=2)), fe.fix(fe.plane("z", 18.0, body=1), "z"),
                fe.stabilize([K[0] + knob_r * T[0], K[1] + knob_r * T[1], 18.0], "x", body=1)]
    g = K - (knob_r - 1.0) * D
    groove = {"box": [[-260, 0, zg - 1.49], [-170, 60, zg + 1.49]], "body": 1, "centroid": True}
    c["loads"] = [rope(K, knob_r, zg, Ts, foot_r) if wrap else fe.bearing({**groove, "ball": [g[0], g[1], zg, 7.0]}, [Ts * D[0], Ts * D[1], 0.0])]
    r9 = [S[0] - 10 * D[0], S[1] - 10 * D[1], 20.0, 9.6]
    c["contacts"] = [fe.contact(fe.cyl([K[0], K[1], 0], [0, 0, 1], bore, body=1, tol=0.05, centroid=True, box=[[-260, 0, 17.9], [-170, 60, zt + 0.1]], ball=r9),
                                fe.cyl([S[0], S[1], 0], [0, 0, 1], RS, body=2, tol=0.05, centroid=True, box=[[-260, 0, 16.5], [-170, 60, zt + 0.1]], ball=r9), mu=0.0, k=sc.KC)]
    if foot:                                                     # the knob may lift off: only its front top edge, under the head, is held in z
        q = K + 6.0 * D
        c["fix"] = [fe.fix(fe.plane("z", 14.0, body=0)), fe.fix(fe.plane("z", 16.0, body=2)), fe.stabilize([K[0] + knob_r * T[0], K[1] + knob_r * T[1], 18.0], "x", body=1),
                    fe.fix(fe.plane("z", zt, body=1, ball=[q[0], q[1], zt, 1.5]), "z")]
        c["contacts"].append(fe.contact(fe.plane("z", 18.0, body=1), fe.plane("z", 18.0, body=0), mu=0.0, k=sc.KC))
    return c


def rings(names):
    """-> ring.json"""
    from tools import fe
    out = HERE / "ring.json"
    for n in names:
        kw = RINGS[n]
        r = fe.solve(ring("DPK_" + n, **kw), where="winder" if kw.get("m8") else "local", quiet=True, timeout_s=1800)
        g = r.fields()
        X, vm, nb = g["nodes"], g["vm"], np.unique(g["tets"][g["body"] == 1])
        m = np.isin(np.arange(len(X)), nb)
        z, zg = X[:, 2], kw.get("zg", 20.0)
        R = np.hypot(*(X[:, :2] - G.F - (GAP + kw.get("bore", 4.05) - (M8["RS"] if kw.get("m8") else RS)) * D).T)
        o = {"knob": top(X, vm, m), "groove": top(X, vm, m & (abs(z - zg) < 1.45) & (R > 5)), "bore": top(X, vm, m & (R < (5.7 if kw.get("m8") else 4.7)))}
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[n] = dict(case=kw, key=r["key"], label="simulated, one density, knob alone", n_nodes=len(X), applied_N=r["reaction_audit"]["applied_mag_N"], solve_s=r["solve_s"], spots_MPa=o)
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, r["key"], len(X), round(r["solve_s"]), r.get("mem_GB"), d[n]["applied_N"], o, r["warnings"], flush=True)


def case(name, shape, Ts=5050.0, zt=22.0, delta=0.03, h=0.4, hc=0.35, mu=0.2, ep=False, inc=1.0, wrap=False, hk=0.9, bore=4.05, kc=0.0, tag="v1", root=False, ls=12.0, knob_r=7.5, zg=20.0, tip=False, m8=False, kr=0.0, lean=False, hr=0.0, hm=0.0, foot_r=0.0, wash=()):
    """hr: size at the front edge where the wing leaves the root (0.9 otherwise). hm: size at the pocket corner and the M2 hole in the plate's middle. lean: the screw's head and the knob's unloaded front half meshed coarser, to keep the solve under Winder's 12 GB. h: slot edge; hc: rear corner; hk: knob. wrap: the cord presses the same all round the back half of the groove, else cos law."""
    from tools import fe
    zb, zs = G.Z_BOT - shape.get("drop", 0.0), G.Z_TOP + shape.get("rise", 0.0)
    up = zs - 18.0
    RS = M8["RS"] if m8 else SCREW[0]
    S = G.F + GAP * D
    K = S + (bore - RS) * D
    r = f"Sqrt((x-({G.F[0]}))^2+(y-({G.F[1]}))^2)"
    back = f"Max(0, -((x-({G.F[0]}))*{D[0]:.5f}+(y-({G.F[1]}))*{D[1]:.5f})-0.8)"
    fields = [f"{h} + 0.45*Max(0, {r}-{RS+0.3}) + (0.35+1.0*Max(0, {RS-0.1}-{r}))*Step({RS+0.02}-{r}) + 0.6*{back} + 1.0*Max(0, {zb}-z) + 1.0*Max(0, z-{zs:g})"]
    balls = [dict(at=[K[0], K[1], 14.2], r=9.0, h=1.4), dict(at=[K[0], K[1], 20.0 + up], r=knob_r + 0.1, h=hk),
             dict(at=[G.F[0] + (RS + 0.05) * D[0], G.F[1] + (RS + 0.05) * D[1], 14.0], r=0.3, h=h), dict(at=[-218.9, 12.5, 18.6], r=2.5, h=hc),
             dict(at=[-216.0, 13.0, 17.5], r=6.0, h=1.0)]
    if lean:
        del balls[1]
        fields.append(f"{hk} + 1.5*Max(0, z-{zt}) + 1.5*Max(0, {zs:g}-z) + 0.5*Max(0, {r}-{knob_r}) + 0.35*Max(0, (x-({K[0]}))*{D[0]:.5f}+(y-({K[1]}))*{D[1]:.5f}-1.0)")
    if root:                                                     # wing's root: the top round's rear and front ends, the front edge's round
        balls += [dict(at=[-215.8, 20.8, 18.4], r=2.5, h=0.8), dict(at=[-192.5, 21.0, 18.0], r=3.0, h=0.9), dict(at=[-190.5, 24.0, 12.5], r=5.0, h=1.2)]
    if hr:
        balls.append(dict(at=[-190.2, 23.0, 17.55 + up], r=1.8, h=hr))
    if hm:
        balls += [dict(at=[-202.7, 3.4, 18.85], r=1.0, h=hm), dict(at=[-204.7, G.Y_SYM, 19.3], r=0.7, h=hm)]
    wing = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}
    if ep:
        wing["plastic"] = sc.PLASTIC
    c = dict(name=name, h=2.5, curvature=0, clamp_skip=1.4, converge=False, second_order_linear=1, high_order_optimize=0, fields=fields, refine=balls,
             peak_in={"box": [[-230, 21, 9], [-170, 53, zs + 1.0]], "body": 0}, first_inc=inc,
             geometry={"py": "docs.dryfire.parts.tens:build", "cache_tag": tag, "args": dict(zt=zt, delta=delta, bore=bore, **(dict(kc=kc) if kc else {}), **(dict(ls=ls) if ls != 12.0 else {}), **(dict(knob_r=knob_r) if knob_r != 7.5 else {}), **(dict(zg=zg) if zg != 20.0 else {}), **(dict(tip=True) if tip else {}), **(dict(m8=True) if m8 else {}), **(dict(kr=kr) if kr else {}), **(dict(foot_r=foot_r) if foot_r else {}), **(dict(wash=list(wash)) if wash else {}), **shape)})
    c["material"] = [wing, dict(wing), {"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": 1080.0}]
    c["fix"] = [fe.fix(fe.plane("y", G.Y_SYM, body=0), "y", label="mirror plane"),
                fe.fix({"plane": ["y", 10.5], "box": [[-251, 10.4, 13.0], [-224.5, 10.6, 23.5]], "body": 0}, label="handle clamp")]
    if tip:
        c["fix"] = [fe.fix(fe.plane("y", TIP, body=0), label="cut face")]
    groove = {"box": [[-260, 0, zg - 1.49], [-170, 60, zg + 1.49]], "body": 1, "centroid": True}
    if wrap:
        c["loads"] = [rope(K, knob_r, zg, Ts, foot_r)]
    else:
        g = K - (knob_r - 1.0) * D
        c["loads"] = [fe.bearing({**groove, "ball": [g[0], g[1], zg, 7.0]}, [Ts * D[0], Ts * D[1], 0.0])]
    fr = [S[0] + 10 * D[0], S[1] + 10 * D[1], 14.2]
    rear = [S[0] - 10 * D[0], S[1] - 10 * D[1], 20.0 + up]
    c["contacts"] = [
        fe.contact(fe.plane("z", zs, body=0, ball=[K[0], K[1], zs, 9.0]), fe.plane("z", zs, body=1), mu=mu, k=sc.KC),
        fe.contact(fe.cyl([S[0], S[1], 0], [0, 0, 1], RS, body=2, tol=0.05, centroid=True, box=[[-260, 0, zb - 0.1], [-170, 60, zs - 0.6]], ball=[*fr, 9.6 if not m8 else 9.4]),
                   {"cyl": [[G.F[0], G.F[1], 0], [0, 0, 1], RS + 0.05], "tol": 0.05, "box": [[-260, 0, zb], [-170, 60, zs - 0.4]], "ball": [*fr, 9.6 if not m8 else 9.4], "body": 0, "centroid": True}, mu=mu, k=sc.KC),
        fe.contact(fe.plane("z", zb, body=0, ball=[K[0], K[1], zb, wash[0] - 0.3 if wash else 7.5]), fe.plane("z", zb + delta, body=2), mu=mu, k=sc.KC),
        fe.contact(fe.plane("z", zt, body=1), fe.plane("z", zt, body=2), mu=mu, k=sc.KC),
        fe.contact(fe.cyl([K[0], K[1], 0], [0, 0, 1], bore, body=1, tol=0.05, centroid=True, box=[[-260, 0, zs - 0.1], [-170, 60, zt + 0.1]], ball=[*rear, 9.6 if not m8 else 9.4]),
                   fe.cyl([S[0], S[1], 0], [0, 0, 1], RS, body=2, tol=0.05, centroid=True, box=[[-260, 0, zs - 0.5], [-170, 60, zt + 0.1]], ball=[*rear, 9.6 if not m8 else 9.4]), mu=mu, k=sc.KC)]
    return c


def top(X, v, m, n=3, apart=1.5):
    out, i = [], np.flatnonzero(m)
    i = i[np.argsort(-v[i])]
    while len(i) and len(out) < n:
        out.append([round(float(v[i[0]]), 1), X[i[0]].round(2).tolist()])
        i = i[np.linalg.norm(X[i] - X[i[0]], axis=1) > apart]
    return out


def post(f, zt=22.0, zb=10.4, ls=12.0, RS=4.0, RC=2.387, zg=20.0, bore=4.05, zs=18.0):
    X, tets, body, vm = f["nodes"], f["tets"], f["body"], f["vm"]
    nb = {b: np.isin(np.arange(len(X)), np.unique(tets[body == b])) for b in (0, 1, 2)}
    S = G.F + GAP * D
    r = np.hypot(*(X[:, :2] - G.F).T)
    rk = np.hypot(*(X[:, :2] - S).T)
    y, z = X[:, 1], X[:, 2]
    o = {"slot wall and rims (not the clamped faces)": top(X, vm, nb[0] & (r < RS + 0.75) & (z < zs - 0.05) & (z > zb + 0.05)),
         "wing beyond 4.8 mm of F": top(X, vm, nb[0] & (r > RS + 0.8) & (y > 21) & (z < zs - 0.05) & (z > zb + 0.05)),
         "clamped faces": top(X, vm, nb[0] & (r < 9) & ((z >= zs - 0.05) | (z <= zb + 0.05))),
         "rear corner": top(X, vm, nb[0] & (X[:, 0] > -223.5) & (X[:, 0] < -215) & (y > 10.3) & (y < 18) & (z > 14.5)),
         "wing's root, y 18 to 24": top(X, vm, nb[0] & (y > 18) & (y < 24)),
         "root front": top(X, vm, nb[0] & (X[:, 0] > -214) & (y > 7) & (y < 21)),
         "plate's middle, y under 7": top(X, vm, nb[0] & (y < 7) & (X[:, 0] > -214)),
         "knob": top(X, vm, nb[1], 5), "knob, groove": top(X, vm, nb[1] & (abs(z - zg) < 1.45) & (np.hypot(*(X[:, :2] - S - (bore - RS) * D).T) > bore + 1.0)),
         "knob, bore": top(X, vm, nb[1] & (np.hypot(*(X[:, :2] - S - (bore - RS) * D).T) < bore + 0.7)),
         "screw, shoulder": top(X, vm, nb[2] & (z > zt - ls + 0.4) & (z < zt - 0.05)), "screw, thread core": top(X, vm, nb[2] & (z < zt - ls - 0.3) & (z > zb - 1.4) & (rk < RC + 0.06))}
    s = dict(n_nodes=len(X), spots_MPa=o)
    P = X[tets[:, :4]]
    vol = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
    q, sig = P.mean(1), f["stress"][tets[:, :4]].mean(1)

    def cut(z0, z1, rr):
        m = (body == 2) & (q[:, 2] > z0) & (q[:, 2] < z1) & (np.hypot(*(q[:, :2] - S).T) < rr)
        v, A, I = vol[m] / vol[m].sum(), np.pi * rr**2, np.pi * rr**4 / 4
        d = q[m][:, :2] - S
        return dict(z=[z0, z1], tension_N=round(float(v @ sig[m, 2] * A)), shear_N=round(float(np.hypot(v @ sig[m, 4], v @ sig[m, 5]) * A)),
                    moment_Nmm=round(float(np.hypot(*[(v * sig[m, 2]) @ d[:, i] * A for i in (0, 1)]) * 1.0)))
    s["screw_sections"] = [cut(a, a + 1.0, RS) for a in np.arange(zt - ls + 0.5, zt - 1, 1.0)] + [cut(zb - 1.4, zb - 0.1, RC)]
    if "cpress" in f:
        cp = np.nan_to_num(f["cpress"])
        s["pressure_MPa"] = {"shoulder": top(X, cp, nb[2] & (z < zt - 0.05) & (z > zb + 0.05), 2)}
    if "peeq" in f:
        pe = np.nan_to_num(f["peeq"])
        s["max_plastic_strain"] = {b: [round(float(pe[nb[b]].max()), 6), X[np.flatnonzero(nb[b])[np.argmax(pe[nb[b]])]].round(2).tolist()] for b in (0, 1)}
    s["knob_shift_mm"] = f["disp"][nb[1]].mean(0).round(4).tolist()
    return s


W = lambda rn, drop=0.0, R=4.25, dip=0.0, **k: dict(rs=4.05, rn=rn, drop=drop, corner=dict(R=R, dip=dip), **k)  # noqa: E731
CASES = {
    "n12_d1": dict(shape=W(12.0, 1.0)),
    "n12_d1_clamp": dict(shape=W(12.0, 1.0), Ts=1.0, h=0.7),
    "n12_k5": dict(shape=W(12.0), zt=23.0),
    "n13_d2": dict(shape=W(13.0, 2.0, R=6.0, dip=0.3)),
    "n14_d3": dict(shape=W(14.0, 3.0, R=7.0, dip=0.4)),
}
PICKED = dict(shape=dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, relief=0.6, top_r=4.0,
                         corner=dict(R=6.0, dip=0.5, r_edge=1.0, under=dict(slope=0.5, Rc=4.0, rise=0.35, zt=17.88))), zt=23.0, ls=16.0, kc=0.5, tag="v5", root=True)
CASES |= {"pick": dict(PICKED, hk=0.75), "pick_fine": dict(PICKED, h=0.3, hc=0.26, hk=0.65), "pick_5350": dict(PICKED, hk=0.75, Ts=5350.0), "pick_wrap": dict(PICKED, hk=0.75, wrap=True)}
NEW = dict(PICKED, shape=dict(PICKED["shape"], rtop=1.0, corner=dict(PICKED["shape"]["corner"], r_edge=0)), hk=0.75, tag="v7")
TIP_ = lambda **k: dict(NEW, tip=True, root=False, shape={a: b for a, b in NEW["shape"].items() if a != "corner"}, **k)  # noqa: E731
FIT = dict(NEW, wrap=True, knob_r=9.0, bore=4.025, zt=24.0, tag="v8")
CASES |= {"fit": FIT, "fit_fine": dict(FIT, h=0.3, hc=0.26, hk=0.65), "fit_5350": dict(FIT, Ts=5350.0)}
# session 4: groove 1.5 mm above the knob's foot, R1 at the bore's lower end, 45 deg edge at the slot's top again, R8 / 1.0 at the rear corner
S4 = lambda rn=14.0, rs=4.05, blend=8.0, rc=10.0, chamb=0.0, relief_y=0.0, topc=True, mid_r=0.0, nohole=False, **k: dict(dict(PICKED, wrap=True, knob_r=9.0, bore=4.025, zt=25.0, zg=21.0, kr=1.0, hk=0.75, tag="v9"), **k,  # noqa: E731
                                        shape=dict(PICKED["shape"], rn=rn, rs=rs, rc=rc, blend=blend, **(dict(chamb=chamb) if chamb else {}), **(dict(relief_y=relief_y) if relief_y else {}), **({} if topc else dict(topc=False)), **(dict(mid_r=mid_r) if mid_r else {}), **(dict(nohole=True) if nohole else {}), corner=dict(R=8.0, dip=1.0, r_edge=0, under=dict(slope=0.5, Rc=4.0, rise=0.35, zt=17.88))))
TP = lambda **k: (lambda c: dict(c, tip=True, root=False, shape={a: b for a, b in c["shape"].items() if a != "corner"}))(S4(**k))  # noqa: E731
CASES |= {"t_a": TP(), "t_b": TP(rn=15.0, blend=5.0, rc=12.0), "t_c": TP(rn=15.0, blend=5.0, rc=12.0, rs=5.05, m8=True, bore=5.025, knob_r=10.0)}
CASES |= {"s4": S4(lean=True), "s4_fine": S4(lean=True, h=0.3, hc=0.26, hk=0.6), "s4_5350": S4(lean=True, Ts=5350.0)}
M10 = dict(rn=15.0, blend=5.0, rc=12.0, rs=5.05, m8=True, bore=5.025, knob_r=10.0, lean=True)      # shoulder d 10, thread M8
CASES |= {"s5": S4(**M10), "s5_5350": S4(**M10, Ts=5350.0), "s5_fine": S4(**M10, h=0.3, hc=0.7, hk=0.9), "s5_knob": S4(**M10, h=0.6, hc=0.7, hk=0.58)}
# s6 = s5 with a 0.5 x 45 deg edge at the slot's lower end
CASES |= {"s6": S4(**M10, chamb=0.5), "s6_5350": S4(**M10, chamb=0.5, Ts=5350.0), "s6_fine": S4(**M10, chamb=0.5, h=0.3, hc=0.7, hk=0.9), "s6_knob": S4(**M10, chamb=0.5, h=0.6, hc=0.7, hk=0.58)}
# s7 = s6 with the pocket over the SafetyBolt 2.5 longer: pushed past Safe, the bolt's far end reaches y 20.05 (SAFE-NEW: 2.55 past)
S7 = dict(M10, chamb=0.5, relief_y=21.0)
CASES |= {"s7_fine": S4(**S7, h=0.3, hc=0.7, hk=0.9, hr=0.42), "s7_knob": S4(**S7, h=0.6, hc=0.7, hk=0.58), "s7_5350": S4(**S7, Ts=5350.0)}
# s8 = s7 without the 45 deg edge round the wing's top (its end at the root is a notch) and with R0.75 in the plate's middle pocket
S8 = dict(S7, topc=False, mid_r=0.75, hr=0.45, hm=0.4)
CASES |= {"s8": S4(**S8, h=0.4, hc=0.7, hk=0.62), "s8_5350": S4(**S8, h=0.4, hc=0.7, Ts=5350.0)}
# s9 = s8 without the empty 1.6 mm hole in the plate's middle, whose edge reads 396 to 418 MPa at 5050 N depending on the mesh
CASES |= {"s9": S4(**dict(S8, nohole=True, hm=0.3), h=0.4, hc=0.7)}
# DRYFIRE-PARTS-SLIM: underside at z 8.5, so the whole part is 14.5 high, no pocket over the SafetyBolt; the wing's top raised by rise
def SL(rise=1.0, tip=False, shape=None, **k):
    b = CASES["s9"]
    q = {a: v for a, v in b["shape"].items() if a not in ("relief", "relief_y")} | dict(drop=1.9, rise=rise) | (shape or {})
    if tip:
        q.pop("corner")
    return dict(b, tag="w1", shape=q) | k | (dict(tip=True, root=False, hr=0.0, hm=0.0) if tip else {})


CASES |= {"t9": dict(TP(**dict(S8, nohole=True), h=0.4, hc=0.7), hr=0.0, hm=0.0), "u0": SL(0.0, True), "u1": SL(1.0, True), "u1k11": SL(1.0, True, knob_r=11.0), "u05": SL(0.5, True)}
CASES |= {"w10": SL(foot_r=9.0), "w10_fine": SL(foot_r=9.0, h=0.32, hk=0.62, hr=0.36), "w10_5350": SL(foot_r=9.0, Ts=5350.0)}
# w11: thrown away, its load leaned 81 N downwards (see rope)
# w12 = w11 with the groove cut so that the load is level, and a large M8 washer (d 24 x 2, ISO 7093) under the nut
W12 = dict(foot_r=9.0, zt=24.0, ls=12.0, wash=(12.0, 2.0), tag="w2")
CASES |= {"w12": SL(**W12), "w12_fine": SL(**W12, h=0.32, hk=0.68, hr=0.36), "w12_5350": SL(**W12, Ts=5350.0)}
# w13 = w12 made slimmer again: underside at z 9.0 (14.0 high), nose R14, knob d 18
W13 = dict(W12, knob_r=9.0, foot_r=8.0, shape=dict(drop=1.4, rn=14.0, blend=8.0, rc=11.0))
CASES |= {"w13": SL(**W13), "w13_fine": SL(**W13, h=0.32, hk=0.62, hr=0.36), "w13_5350": SL(**W13, Ts=5350.0)}
# w11 = w10 with a 5 mm knob and a 12 mm shoulder, so the screw head stands 1 mm lower. Ts is what is asked: the band of whole faces gives 1.6 % less, so 5135 is 5050 N on the cable and 5440 is 5350
CASES |= {"w11": SL(foot_r=9.0, zt=24.0, ls=12.0, Ts=5135.0), "w11_fine": SL(foot_r=9.0, zt=24.0, ls=12.0, h=0.32, hk=0.62, hr=0.36), "w11_5350": SL(foot_r=9.0, zt=24.0, ls=12.0, Ts=5440.0)}
PICK = "s9"
F_ = lambda zg, zt, **k: dict(wrap=True, knob_r=9.0, bore=4.025, zt=zt, zg=zg, foot=True, **k)  # noqa: E731
RINGS = {"f20": F_(20.0, 24.0), "f205": F_(20.5, 24.0), "f21": F_(21.0, 25.0), "f21r": F_(21.0, 25.0, kr=1.0), "f21r_f": F_(21.0, 25.0, kr=1.0, h=0.45), "d15_cos": dict(wrap=False), "d15_rope": dict(wrap=True), "d16_rope": dict(wrap=True, knob_r=8.0), "d16_cos": dict(wrap=False, knob_r=8.0),
         "d17_rope": dict(wrap=True, knob_r=8.5),
         "d16_b805": dict(wrap=True, knob_r=8.0, bore=4.025), "d17_b805": dict(wrap=True, knob_r=8.5, bore=4.025), "d18_b805": dict(wrap=True, knob_r=9.0, bore=4.025),
         "d17_b805_cos": dict(wrap=False, knob_r=8.5, bore=4.025), "d17_b805_z6": dict(wrap=True, knob_r=8.5, bore=4.025, zt=24.0, zg=20.5), "d18": dict(wrap=True, knob_r=9.0, bore=4.025, zt=24.0), "d18_f": dict(wrap=True, knob_r=9.0, bore=4.025, zt=24.0, h=0.42), "d18_cos": dict(wrap=False, knob_r=9.0, bore=4.025, zt=24.0), "d18_b805_z6": dict(wrap=True, knob_r=9.0, bore=4.025, zt=24.0, zg=20.5),
         "d17_b805_f": dict(wrap=True, knob_r=8.5, bore=4.025, h=0.4)}
K10 = lambda zg, zt, knob_r=10.0, **k: dict(wrap=True, knob_r=knob_r, bore=5.025, zt=zt, zg=zg, foot=True, kr=1.0, m8=True, **k)  # noqa: E731   DRYFIRE-PARTS-SLIM: groove 3, 2 or 2.5 above the foot
RINGS |= {"k3": K10(21.0, 25.0), "k2": K10(20.0, 24.0), "k2r11": K10(20.0, 24.0, 11.0), "k25": K10(20.5, 24.5), "k2f9": K10(20.0, 24.0, foot_r=9.0, h=0.7), "k2f9z5": K10(20.0, 23.0, foot_r=9.0, h=0.7), "k2f925": K10(20.0, 24.0, foot_r=9.25, h=0.7), "k2kr05": dict(K10(20.0, 24.0), kr=0.5)}


def main():
    from tools import fe
    if sys.argv[1] == "ring":
        return rings(sys.argv[2:])
    out = HERE / "tens.json"
    for n in sys.argv[1:]:
        kw = CASES[n]
        c = case("DP_" + n, **kw)
        r = fe.solve(c, timeout_s=7200, quiet=True)
        t, g = sc.increments(r)[-1]
        ra = r["reaction_audit"]
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[n] = dict(case=kw, key=r["key"], label="simulated", equilibrium_error_pct=ra.get("equilibrium_error_pct"), reactions=r["reactions"], load_fraction=t, warnings=r["warnings"],
                    solve_s=r["solve_s"], **post(g, kw.get("zt", 22.0), G.Z_BOT - kw["shape"].get("drop", 0.0), kw.get("ls", 12.0), *(list(M8.values()) if kw.get("m8") else SCREW)[:2], kw.get("zg", 20.0), kw.get("bore", 4.05), G.Z_TOP + kw["shape"].get("rise", 0.0)))
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, r["key"], round(r["solve_s"]), "s", r["n_nodes"], r.get("mem_GB"), ra.get("equilibrium_error_pct"), r["reactions"], r["warnings"])
        for k, v in d[n]["spots_MPa"].items():
            print("   ", k, v)
        print("   ", d[n]["screw_sections"], d[n].get("pressure_MPa"), d[n].get("max_plastic_strain"), flush=True)


if __name__ == "__main__":
    main()
