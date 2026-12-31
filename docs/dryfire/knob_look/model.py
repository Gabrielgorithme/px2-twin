"""KNOB-LOOK: shapes that hold the cable without the big screw head, on his CAD's bar of 12-30 (docs/cad/TENSIONER-EDGE-CAD/Tensioner_drawn.step).

A: a post in one piece with the bar, its groove cut by his T-cutter (D6 R1.5, shaft 2.7). One body, linear.
B: a separate knob whose spigot sits in the arm's round hole; an M6 countersunk screw from below, flush, holds it down. Three bodies in contact.
Half bar (mirror plane y -0.05), frame B, mm, N, MPa; hold, cable line and rope load are docs/dryfire/parts' (tens.py `rope`: the eye presses the back of the groove).
Bodies: 0 bar, 1 knob (7075), 2 screw (steel). Simulated on assumed loads.

    python -m docs.dryfire.knob_look.model <case> ...    -> results.json"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.parts import chamfer as C
from docs.dryfire.parts import geom as G
from docs.dryfire.parts import tens as T

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.json"
STEP = "docs/cad/TENSIONER-EDGE-CAD/Tensioner_drawn.step"
S = C.S                                                          # the hole's axis, x -190.4868, y 38.5
D = np.asarray(T.D, float) / np.linalg.norm(T.D)
Z0, Z1, ZP = 9.0, 19.0, 23.0                                     # arm's underside and top, plate's top
SY, SCREW_SY = 460.0, 640.0                                      # 7075-T6; screw class 8.8
CORE = 5.06 / 2                                                  # M6 stress area 20.1 mm2


def bar(gmsh):
    return C.half(gmsh, dict(C.NOW, step=STEP))


def one(x, what):
    if len(x) != 1:
        raise RuntimeError(f"{what}: {len(x)} pieces")
    return x


def post(gmsh, floor=15.0, zg=21.0, top=23.5, foot=0.5, brk=0.3, sink=0.0, band=0.0, sha=""):
    """A. floor: groove floor's diameter; top: post's top; foot: round where the post meets the arm; brk: edge break on top; sink: a ring this deep milled in the arm's top round the post, for a lower cable; band: radius that limits the rope's height as on the separate knob (tens.py `band`)."""
    occ = gmsh.model.occ
    w = bar(gmsh)
    r, za = floor / 2 + 1.5, Z1 - sink
    if sink:
        w, _ = occ.cut(w, [(3, occ.addCylinder(*S, za, 0, 0, sink + 0.01, 13.7))])
    p = [(3, occ.addCylinder(*S, Z0, 0, 0, za - Z0, 5.9)), (3, occ.addCylinder(*S, za - 1.0, 0, 0, top - za + 1.0, r))]
    if foot:
        q, _ = occ.cut([(3, occ.addCylinder(*S, za - 1.0, 0, 0, foot + 1.0, r + foot))], [(3, occ.addTorus(*S, za + foot, r + foot, foot))])
        p += q
    w, _ = occ.fuse(w, p)
    ring, _ = occ.cut([(3, occ.addCylinder(*S, top - brk, 0, 0, brk + 0.5, r + 1.0))], [(3, occ.addCone(*S, top - brk, 0, 0, brk + 0.5, r, r - brk - 0.5))])
    w, _ = occ.cut(w, ring)
    b = T.band(r, band) if band else 1.6
    for z0, z1 in ((-b, b), (b, 2.0), (-2.0, -b)) if band else ((-2.0, 2.0),):      # sequential cuts: the band's edges stay in the mesh
        t, _ = occ.intersect([(3, occ.addTorus(*S, zg, r, 1.5))], [(3, occ.addCylinder(*S, zg + z0, 0, 0, z1 - z0, r + 3))])
        w, _ = occ.cut(w, t)
    occ.synchronize()
    return one(w, "bar with post")


def knob(gmsh, floor=15.0, zg=21.0, top=23.5, spig=5.0, deep=5.0, gap=0.02, delta=0.05, neck=0.0, long=10.0, ease=False, sha=""):
    """B. spig: spigot's radius; deep: depth of its hole from the arm's top; gap: radial play; delta: the screw's cone drawn this much too high = its pull;
    neck: the knob's thread starts at this height, bored D6.4 below it, so the screw has a free length to bend; long: screw's length; ease: the seat's sharp upper edge taken off."""
    occ = gmsh.model.occ
    w = bar(gmsh)
    zh = Z1 - deep
    w, _ = occ.fuse(w, [(3, occ.addCylinder(*S, Z0, 0, 0, Z1 - Z0, 5.9))])
    rh = spig + gap
    tool, _ = occ.fuse([(3, occ.addCylinder(*S, zh, 0, 0, deep + 1, rh))], [(3, occ.addCylinder(*S, Z0 - 1, 0, 0, deep + 6, 3.2)), (3, occ.addCone(*S, Z0 - 0.5, 0, 0, 3.7, 6.9, 3.2)),
                                                                              (3, occ.addCone(*S, Z1 - 0.6, 0, 0, 1.1, rh, rh + 1.1))])
    if ease:
        tool, _ = occ.fuse(tool, [(3, occ.addCone(*S, 11.8, 0, 0, 0.96, 3.6, 3.2))])
    corner, _ = occ.cut([(3, occ.addCylinder(*S, zh, 0, 0, 0.5, rh + 0.5))], [(3, occ.addCylinder(*S, zh - 1, 0, 0, 3, rh - 0.5)), (3, occ.addTorus(*S, zh + 0.5, rh - 0.5, 0.5))])
    corner, _ = occ.intersect(corner, [(3, occ.addCylinder(*S, zh, 0, 0, 0.5, rh))])
    tool, _ = occ.cut(tool, corner)                              # the end mill's R0.5 in the hole's floor corner
    w, _ = occ.cut(w, tool)
    one(w, "bar")
    r, rf = floor / 2 + 1.5, floor / 2 + 0.5
    zs = zh + 0.2                                                # the spigot stops 0.2 above the hole's floor, so the foot sits
    k, _ = occ.fuse([(3, occ.addCylinder(*S, Z1, 0, 0, top - Z1, r))], [(3, occ.addCylinder(*S, zs, 0, 0, Z1 - zs + 1, spig))])
    fil, _ = occ.cut([(3, occ.addCylinder(*S, Z1 - 0.4, 0, 0, 0.9, spig + 0.4))], [(3, occ.addTorus(*S, Z1 - 0.4, spig + 0.4, 0.4))])      # R0.4 where the spigot meets the foot
    fil, _ = occ.cut(fil, [(3, occ.addCylinder(*S, Z1 - 2, 0, 0, 4, spig - 0.3))])
    k, _ = occ.fuse(k, fil)
    b = T.band(r, rf)
    cuts = []
    for z0, z1 in ((-b, b), (b, 2.0), (-2.0, -b)):               # in bands: the rope's pressure stops on an edge of the mesh
        t, _ = occ.intersect([(3, occ.addTorus(*S, zg, r, 1.5))], [(3, occ.addCylinder(*S, zg + z0, 0, 0, z1 - z0, r + 3))])
        k, _ = occ.cut(k, t)
    ring, _ = occ.cut([(3, occ.addCylinder(*S, top - 0.3, 0, 0, 0.8, r + 1))], [(3, occ.addCone(*S, top - 0.3, 0, 0, 0.8, r, r - 0.8))])
    rim, _ = occ.cut([(3, occ.addCylinder(*S, Z1 - 0.5, 0, 0, zg - Z1 + 0.5, r + 1))], [(3, occ.addCylinder(*S, Z1 - 1, 0, 0, zg - Z1 + 2, rf))])
    end, _ = occ.cut([(3, occ.addCylinder(*S, zs - 0.5, 0, 0, 1.2, spig + 1))], [(3, occ.addCone(*S, zs - 0.5, 0, 0, 1.2, spig - 1.2, spig))])
    cuts += ring + rim + end
    k, _ = occ.cut(k, cuts)
    end = 9.4 + long                                             # the screw's end; the thread's hole goes 0.8 further
    k, _ = occ.cut(k, [(3, occ.addCylinder(*S, zs - 1, 0, 0, end + 0.8 - zs + 1, CORE))] + ([(3, occ.addCylinder(*S, zs - 1, 0, 0, neck - zs + 1, 3.2))] if neck else []))
    one(k, "knob")
    zc = 9.4 + delta                                             # head's face 0.4 inside the arm; cone r = 15.4 + delta - z touches the seat r = 15.4 - z
    s, _ = occ.fuse([(3, occ.addCone(*S, zc, 0, 0, 3.0, 6.0, 3.0))], [(3, occ.addCylinder(*S, zc, 0, 0, end - zc, CORE))])
    one(s, "screw")
    occ.synchronize()
    ks, m = occ.fragment(k, s)                                   # thread: knob and screw share their nodes there
    k, s = m[0], m[1]
    s = [q for q in s if q not in k]
    old = w + one(k, "knob") + one(s, "screw")
    occ.synchronize()
    if [t for _, t in old] != sorted(t for _, t in old):
        raise RuntimeError(f"body order {old}")
    if len(gmsh.model.getEntities(3)) != 3:
        raise RuntimeError(f"bodies {gmsh.model.getEntities(3)}")


PICK_B = dict(floor=16.6, spig=6.5, deep=6.0, delta=0.03, gap=0.01, neck=15.5, long=12.0, ease=True)
SPOTS = {"rear corner, top": ([-219.28, 12.73, 22.0], 2.5), "low rear edge": ([-219.9, 11.9, 17.4], 1.6), "arm's root, rear": ([-215.4, 21.32, 19.29], 2.5), "arm's root, front": ([-193.6, 21.1, 19.4], 2.5), "middle": ([-202.42, 4.7, 17.9], 2.0)}
A = dict(kind="A", geo={}, h=2.2, hk=0.7, hs=0.45)
B = dict(kind="B", geo={}, h=3.0, hk=0.8, hs=1.1)
FA, FB = dict(h=2.0, hk=0.5, hs=0.32), dict(hk=0.6, hs=0.8, front=0.3)
CASES = {"A": A, "A_flush": dict(A, geo=dict(top=23.0)), "A_low05": dict(A, geo=dict(top=22.5, zg=20.5, sink=0.5)), "A_low10": dict(A, geo=dict(top=22.0, zg=20.0, sink=1.0)), "A_big": dict(A, geo=dict(floor=17.4)),
         "A16": dict(A, geo=dict(floor=16.2)), "A16_fine": dict(A, **FA, geo=dict(floor=16.2)), "A18": dict(A, geo=dict(floor=18.6)), "A18_fine": dict(A, **FA, geo=dict(floor=18.6)), "A_fine": dict(A, **FA), "A16_flush": dict(A, geo=dict(floor=16.2, top=23.0)),
         "A166": dict(A, geo=dict(floor=16.6)), "A166_fine": dict(A, **FA, geo=dict(floor=16.6)), "A166_5350": dict(A, geo=dict(floor=16.6), Ts=5350.0), "A15_band": dict(A, geo=dict(band=8.0)), "A166_band": dict(A, geo=dict(floor=16.6, band=8.8)),
         "B2": dict(B, geo=dict(spig=6.0, delta=0.03, gap=0.01)), "B4": dict(B, geo=dict(floor=16.6, spig=6.5, deep=6.0, delta=0.03, gap=0.01)), "B5": dict(B, geo=PICK_B), "B5_fine": dict(B, **FB, geo=PICK_B), "B5_clamp": dict(B, geo=PICK_B, Ts=1.0), "B5_loose": dict(B, geo=dict(PICK_B, gap=0.03)),
         "B": B, "B_s6": dict(B, geo=dict(spig=6.0)), "B_light": dict(B, geo=dict(delta=0.02)), "B_flush": dict(B, geo=dict(top=23.0))}


def case(name):
    from tools import fe
    kw = CASES[name]
    g, Ts, mu = dict(kw["geo"]), kw.get("Ts", 5050.0), kw.get("mu", 0.2)
    zg, top, floor = g.get("zg", 21.0), g.get("top", 23.5), g.get("floor", 15.0)
    r = floor / 2 + 1.5
    sha = hashlib.sha256((G.REPO / STEP).read_bytes()).hexdigest()[:16]
    m = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": SY}
    base = T.case("x", **C.DR.BASE)
    c = dict(name="KL_" + name, h=kw["h"], curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, fix=base["fix"],
             refine=[dict(at=a, r=2.0, h=kw["hs"]) for a, _ in SPOTS.values()], peak_in={"box": [[-230, 21, 8], [-170, 53, 25]], "body": 0},
             geometry={"py": "docs.dryfire.knob_look.model:" + ("post" if kw["kind"] == "A" else "knob"), "cache_tag": kw.get("tag", "k1"), "args": g})
    c["geometry"]["args"] = dict(g, sha=sha)
    # near the post: fine in the groove and at the foot, coarser away from them
    rr = f"Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)"
    hk = kw["hk"]
    c["fields"] = [f"{hk} + 0.5*Max(0, {rr}-{r + 0.8}) + 0.35*Max(0, {r - 2.6}-{rr}) + 0.6*Max(0, {Z1 - 0.7 - g.get('sink', 0.0)}-z)"]
    if kw.get("front"):                                          # where the arm's top edge break ends at the root's front: a one-node peak on the coarse mesh
        c["refine"].append(dict(at=[-189.73, 23.06, 18.0], r=1.2, h=kw["front"]))
    if kw["kind"] == "A":
        c["material"] = dict(m)
        load = T.rope(S, r, zg, Ts, g.get("band", 0.0))
        c["loads"] = [dict(load)]
        for k in ("on", "sel", "select", "faces"):
            if k in load:
                c["loads"][0][k] = [dict(q, body=0) for q in load[k]]
        return c
    zh = Z1 - g.get("deep", 5.0)
    sp = g.get("spig", 5.0)
    gap = g.get("gap", 0.02)
    c["fields"].append(f"{1.2 * hk} + 0.6*Max(0, {rr}-{sp + 1.0}) + 0.5*Max(0, z-{Z1 + 1}) ")
    if g.get("ease"):                                            # the seat's upper edge, where the contact ends
        c["fields"].append(f"{0.7 * hk} + 0.5*Sqrt(Max(0, Abs({rr}-3.5)-0.3)^2+Max(0, Abs(z-12)-0.5)^2)")
    c["material"] = [m, dict(m), {"name": "steel 8.8", "E": 210000.0, "nu": 0.30, "Sy": SCREW_SY}]
    c["loads"] = [T.rope(S, r, zg, Ts, floor / 2 + 0.5)]
    c["first_inc"] = 0.25
    c["contacts"] = [
        fe.contact(fe.plane("z", Z1, body=1), fe.plane("z", Z1, body=0, ball=[*S, Z1, 11.0]), mu=mu, k=T.sc.KC),
        fe.contact(fe.cyl([*S, 0], [0, 0, 1], sp, body=1, tol=0.05, centroid=True, box=[[-260, 0, zh + 0.8], [-170, 60, Z1 - 0.45]]),
                   fe.cyl([*S, 0], [0, 0, 1], sp + gap, body=0, tol=0.05, centroid=True, box=[[-260, 0, zh + 0.5], [-170, 60, Z1 - 0.55]]), mu=mu, k=T.sc.KC),
        fe.contact({"box": [[-260, 0, 9.5 + g.get("delta", 0.05)], [-170, 60, 12.35]], "ball": [*S, 10.8, 6.6], "body": 2, "centroid": True},
                   {"box": [[-260, 0, 9.02], [-170, 60, 11.79 if g.get("ease") else 12.17]], "ball": [*S, 10.8, 7.2], "body": 0, "centroid": True}, mu=mu, k=T.sc.KC)]
    return c


def read(name, r):
    kw = CASES[name]
    g = kw["geo"]
    t, f = (1.0, r.fields()) if kw["kind"] == "A" else T.sc.increments(r)[-1]
    X, vm, tets, body = f["nodes"], f["vm"], f["tets"], f["body"]
    on = {b: np.isin(np.arange(len(X)), np.unique(tets[body == b])) for b in range(int(body.max()) + 1)}
    rr, z = np.linalg.norm(X[:, :2] - S, axis=1), X[:, 2]
    held = (abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224)
    o = {k: T.top(X, vm, on[0] & (np.linalg.norm(X - a, axis=1) < q), 1)[0] for k, (a, q) in SPOTS.items()}
    o["bar, away from the knob"] = T.top(X, vm, on[0] & (rr > 13) & ~held, 3, 2.5)
    za = Z1 - g.get("sink", 0.0)
    if kw["kind"] == "A":
        o["post, groove and foot"] = T.top(X, vm, on[0] & (rr < g.get("floor", 15.0) / 2 + 2.2) & (z > za - 0.01), 4)
        o["arm round the post"] = T.top(X, vm, on[0] & (rr <= 13) & (z <= za + 0.01), 3)
    else:
        o["arm round the knob"] = T.top(X, vm, on[0] & (rr <= 13), 5)
        o["knob"] = T.top(X, vm, on[1], 5)
        o["knob, groove"] = T.top(X, vm, on[1] & (abs(z - g.get("zg", 21.0)) < 1.45) & (rr > 6.5), 2)
        o["screw"] = T.top(X, vm, on[2] & ~on[1], 3)
        o["screw, all"] = T.top(X, vm, on[2], 3)
    row = dict(case=kw, key=r["key"], label="simulated", load_fraction=t, n_nodes=len(X), solve_s=r["solve_s"], equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"),
               reactions=r["reactions"], warnings=r["warnings"], spots_MPa=o, post_tip_mm=f["disp"][on[0] & (rr < 9) if kw["kind"] == "A" else on[1]].mean(0).round(4).tolist())
    if kw["kind"] == "B":
        P = X[tets[:, :4]]
        vol, q, sig = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6, P.mean(1), f["stress"][tets[:, :4]].mean(1)
        m = (body == 2) & (q[:, 2] > 12.6) & (q[:, 2] < 13.9)
        v, ar, d = vol[m] / vol[m].sum(), np.pi * CORE**2, q[m][:, :2] - S
        row["screw_section"] = dict(tension_N=round(float(v @ sig[m, 2] * ar)), shear_N=round(float(np.hypot(v @ sig[m, 4], v @ sig[m, 5]) * ar)), moment_Nmm=round(float(np.hypot(*[(v * sig[m, 2]) @ d[:, i] * ar for i in (0, 1)]))))
    return row


def main(names):
    from tools import fe
    for n in names:
        r = fe.solve(case(n), where="winder" if CASES[n]["kind"] == "B" or CASES[n]["hk"] < 0.6 else "local", timeout_s=5400, quiet=True)
        row = read(n, r)
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        d[n] = row
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, row["key"], row["n_nodes"], round(row["solve_s"]), "s", row["load_fraction"], row["equilibrium_error_pct"], row["reactions"], row["warnings"], row["post_tip_mm"], row.get("screw_section"))
        for k, v in row["spots_MPa"].items():
            print("   ", k, v)
        sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv[1:])
