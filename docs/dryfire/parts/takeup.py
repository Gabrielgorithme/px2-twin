"""MOUNT-TAKEUP: the arm with one straight slot along the cable's pull, solved with drawn.py's contact model and drawn_sub.py's arm alone.

The slot is parallel to the pull, so moving the knob does not move the line the cable pulls on, and no slot wall stands across it.
Two ways a dry fire can end at any knob place:
  slides: friction gives way, the shoulder runs to the slot's front end and stops there            -> front, front_fine
  holds:  the clamp keeps the knob where it was (friction 0.35 so that it does; clamp as torqued)  -> rear_holds, mid_holds
    python -m docs.dryfire.parts.takeup solve <case> ...      -> takeup.json
    python -m docs.dryfire.parts.takeup places                -> takeup.json "places"        the arm alone at the slot's ends and between
    python -m docs.dryfire.parts.takeup sub <case|place/+9> -> takeup.json "sub"         the three far spots, meshed finer"""
from __future__ import annotations

import hashlib
import json
import sys

import numpy as np

from docs.dryfire.parts import drawn as DR
from docs.dryfire.parts import drawn_sub as DS
from docs.dryfire.parts import geom as G
from docs.dryfire.parts import tens as T

OUT = DR.HERE / "takeup.json"
STEP = G.REPO / "docs/cad/MOUNT-TAKEUP/Tensioner_drawn.step"
E = np.array([np.cos(np.radians(42.0)), np.sin(np.radians(42.0))])
FRONT = np.array([57.35 - 247.4868, 38.9 - 0.05])                # Sketch_KnobSlot, in frame B
REAR, KNOB = FRONT - 3.5 * E, FRONT - 0.5 * E
DR.STEP = STEP
DR.ENDS |= {"front": FRONT, "rear_c": REAR - T.GAP * T.D, "mid_c": FRONT - 1.75 * E - T.GAP * T.D}      # held in the middle of the slot's width
SHA = hashlib.sha256(STEP.read_bytes()).hexdigest()[:16]
CASES = {"front": DR.BASE, "front_fine": dict(DR.BASE, **DR.FINE),
         "rear_holds": dict(DR.BASE, end="rear_c", delta=0.06, mu=0.35), "rear_holds_fine": dict(DR.BASE, **DR.FINE, end="rear_c", delta=0.06, mu=0.35)}


# the arm's end alone (held at y 24) with the knob at the rear end: the faces under the knob, where the foot's rim crosses the open slot
HOT = [S7 for a in (43.0, -44.0) for S7 in [dict(at=[*(REAR + 7.5 * np.array([np.cos(np.radians(42.0 + a)), np.sin(np.radians(42.0 + a))])), 19.0], r=1.2, h=0.35)]]
TIP = dict(DR.BASE, tip=True, root=False, hr=0.0, hm=0.0, h=0.7, hk=1.3, end="rear_c", mu=0.35, delta=0.06)
TIPS = {"tip_rear": TIP, "tip_rear_cl": dict(TIP, delta=0.045), "tip_rear_r08": dict(TIP, delta=0.045, rim=0.8),
        "tip_rear_cl_ep": dict(TIP, delta=0.045, ep=True)}
DR.ENDS["rear_s"] = REAR                                      # the shoulder against a loose spacer that fills the slot from there to its front end
TIPS |= {"tip_spacer_hi": dict(TIP, end="rear_s", spacer=True), "tip_spacer_lo": dict(TIP, end="rear_s", spacer=True, delta=0.03, mu=0.1)}
CASES |= TIPS


def spacer(gmsh, half=4.5, low=0.05):
    """The loose piece ahead of the shoulder: both its rounds R5.05 like the slot, 9 wide, 0.05 lower than the arm above and below."""
    occ = gmsh.model.occ
    z0, h = G.Z_BOT - 1.4 + low, G.Z_TOP + 1.0 - G.Z_BOT + 1.4 - 2 * low
    a = np.radians(42.0)
    q = [(3, occ.addBox(REAR[0], REAR[1] - half, z0, 3.5, 2 * half, h)), (3, occ.addBox(REAR[0] + 3.5, REAR[1] - half, z0, 8.0, 2 * half, h))]
    occ.rotate(q, *REAR, 0, 0, 0, 1, a)
    nose, _ = occ.intersect([q[1]], [(3, occ.addCylinder(*FRONT, z0, 0, 0, h, 5.05))])
    body, _ = occ.fuse([q[0]], nose)
    body, _ = occ.cut(body, [(3, occ.addCylinder(*REAR, z0 - 1, 0, 0, h + 2, 5.05))])
    occ.synchronize()
    G.tidy(gmsh, gmsh.model.getEntities(3))
    if len(body) != 1:
        raise RuntimeError(f"spacer in {len(body)} pieces")


def rim_round(gmsh, knob, s, zt, zs, r_top, r_foot, bore, R):
    """edges03 with a round R at the foot in place of its 0.3 x 45 deg."""
    occ = gmsh.model.occ
    k, o = s + (bore - T.M8["RS"]) * T.D, 0.5
    top, _ = occ.cut([(3, occ.addCylinder(k[0], k[1], zt - 0.3, 0, 0, 0.8, r_top + 1.0))], [(3, occ.addCone(k[0], k[1], zt - 0.3, 0, 0, 0.8, r_top, r_top - 0.8))])
    ring, _ = occ.cut([(3, occ.addCylinder(k[0], k[1], zs - o, 0, 0, R + o, r_foot + 1.0))], [(3, occ.addCylinder(k[0], k[1], zs - o, 0, 0, R + o, r_foot - R))])
    ring, _ = occ.cut(ring, [(3, occ.addTorus(k[0], k[1], zs + R, r_foot - R, R))])
    return occ.cut(knob, top + ring)[0]


def build(gmsh, rim=0.0, spacer_on=False, **p):
    old = DR.edges03
    if rim:
        DR.edges03 = lambda *a: rim_round(*a, rim)
    try:
        DR.build(gmsh, **p)
        if spacer_on:
            spacer(gmsh)
    finally:
        DR.edges03 = old


def wing_only(gmsh, sha=""):
    DR.wing(gmsh)


def sub_build(gmsh, box, sha=""):
    DS.build(gmsh, box)


def case(name):
    from tools import fe
    kw = dict(CASES[name])
    rim, sp = kw.pop("rim", 0.0), kw.pop("spacer", False)
    c = DR.case("MTU_" + name, **kw)
    if rim:
        c["geometry"]["args"]["rim"] = rim
    c["geometry"] = dict(c["geometry"], py="docs.dryfire.parts.takeup:build", cache_tag="t1")
    if kw.get("end", "front") != "front":                        # no slot end near the shoulder: all of the slot's wall round it
        with DR.at(kw["end"]):
            S = G.F + T.GAP * T.D
        zs, zb = G.Z_TOP + 1.0, G.Z_BOT - 1.4
        if not sp:
            c["contacts"][1] = fe.contact(c["contacts"][1]["slave"], {"box": [[-260, 0, zb + 0.55], [-170, 60, zs - 0.55]], "ball": [S[0], S[1], 14.0, 7.4], "body": 0, "centroid": True}, mu=kw["mu"], k=T.sc.KC)
        else:
            c["geometry"]["args"]["spacer_on"] = True
            c["material"].append(dict(c["material"][0]))
            c["contacts"][1]["master"]["body"] = 3
            fr = [*(FRONT + 6.0 * E), 14.0]
            arc = lambda b: fe.cyl([*FRONT, 0], [0, 0, 1], 5.05, body=b, tol=0.05, centroid=True, box=[[-260, 0, zb + 0.06], [-170, 60, zs - 0.51]], ball=[*fr, 7.4])  # noqa: E731
            c["contacts"].append(fe.contact(arc(3), arc(0), mu=kw["mu"], k=T.sc.KC))
            c["fix"].append(fe.stabilize([*(FRONT + 5.05 * E), zb + 0.05], "z", body=3))
        c["refine"].append(dict(at=[S[0], S[1], 19.0], r=8.5, h=0.6))      # the faces under the knob carry the load here
        if kw.get("tip"):
            c["refine"][-1]["h"] = 0.8
            c["refine"] += HOT
            K = S + (kw["bore"] - T.M8["RS"]) * T.D
            foot = fe.box([-260, 0, 18.99], [-170, 60, 19.0 + (0.12 if rim else 0.01)])
            c["contacts"][0] = fe.contact(fe.plane("z", 19.0, body=0, ball=[K[0], K[1], 19.0, 10.0]), dict(foot, body=1, centroid=True), mu=kw["mu"], k=T.sc.KC)
    return c


def load():
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def save(k, v):
    d = load()
    d[k] = v
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def solve(names):
    from tools import fe
    for n in names:
        kw = CASES[n]
        r = fe.solve(case(n), timeout_s=7200, quiet=True)
        t, g = T.sc.increments(r)[-1]
        with DR.at(kw.get("end", "front")):
            p = T.post(g, kw["zt"], G.Z_BOT - 1.4, kw["ls"], *list(T.M8.values())[:2], kw["zg"], kw["bore"], G.Z_TOP + 1.0)
        X, vm = g["nodes"], g["vm"]
        nb = np.isin(np.arange(len(X)), np.unique(g["tets"][g["body"] == 0]))
        p["spots_MPa"]["arm, anywhere"] = T.top(X, vm, nb, 8)
        for s, (at, _) in DS.SPOTS.items():
            p["spots_MPa"]["spot " + s] = T.top(X, vm, nb & (np.linalg.norm(X - at, axis=1) < 2.5), 1)
        ra = r["reaction_audit"]
        save(n, dict(case=kw, key=r["key"], label="simulated", load_fraction=t, equilibrium_error_pct=ra.get("equilibrium_error_pct"), reactions=r["reactions"], warnings=r["warnings"], solve_s=r["solve_s"], **p))
        print("DONE", n, r["key"], round(r["solve_s"]), "s", r["n_nodes"], t, r["reactions"], r["warnings"], p["knob_shift_mm"])
        for k, v in p["spots_MPa"].items():
            print("   ", k, v)
        print("   ", p["screw_sections"][-1], flush=True)


def places():
    """drawn_sub.arm_alone at the slot's ends and between, 9 N up (the cable's real climb) and 30 N down."""
    rows = {}
    for name, s in (("front", 0.0), ("knob in the CAD", 0.5), ("middle", 1.75), ("rear", 3.5)):
        for up in (9.0, -29.9):
            a = arm(name, FRONT - s * E, up)
            rows.setdefault(name, {"back_mm": s})[f"{up:+g} N"] = a
    save("places", rows)


def arm(name, S, up):
    """arm_alone with this slot: its solid() test and geometry are the new part's."""
    from tools import fe
    old_legs, old = (G.L, G.C, G.F), fe.solve
    G.L, G.C, G.F = REAR, FRONT - 1.75 * E, FRONT
    fe.solve = lambda c, **k: old(dict(c, name="MTU_" + c["name"] + f"_{'u' if up > 0 else 'd'}{abs(round(up))}", geometry={"py": "docs.dryfire.parts.takeup:wing_only", "cache_tag": "t1", "args": {"sha": SHA}}), **k)
    try:
        return DS.arm_alone(name, S, np.random.default_rng(0), up)
    finally:
        fe.solve = old
        G.L, G.C, G.F = old_legs


def sub(names):
    """names: solved cases, or places as front/+9 (the arm alone there)."""
    from tools import fe
    for n in names:
        at_place = n.split("/") if "/" in n else None
        key = load()["places"][at_place[0]][at_place[1] + " N"]["key"] if at_place else load()[n]["key"]
        for s, (at, box) in DS.SPOTS.items():
            fix = [fe.fix(fe.plane(a, v), "y") if abs(v - G.Y_SYM) < 1e-9 else fe.fix_field(fe.plane(a, v), key) for a, v in DS.cuts(box)]
            row = {}
            for h in (0.25, 0.12):
                c = dict(name=f"MTU_sub_{n.replace('/', '_').replace(' ', '_').replace('+', 'u')}_{s}_{int(h * 100)}", material=T.case("x", **DR.BASE)["material"][0], fix=fix, loads=[], h=1.2, refine=[dict(at=at, r=1.5, h=h)], curvature=0,
                         peak_in={"ball": [*at, 2.5]}, converge=False, second_order_linear=1, high_order_optimize=0, geometry={"py": "docs.dryfire.parts.takeup:sub_build", "cache_tag": "t1", "args": {"box": box, "sha": SHA}})
                r = fe.solve(c, timeout_s=1800, quiet=True)
                f = np.load(DS.CACHE / r["key"] / "fields.npz")
                row[f"h {h}"] = [*T.top(f["nodes"], f["vm"], np.linalg.norm(f["nodes"] - at, axis=1) < 2.5, 1)[0], r["key"], r["n_nodes"]]
            d = load().get("sub", {})
            d.setdefault(n, {})[s] = row
            save("sub", d)
            print(n, s, row, flush=True)


if __name__ == "__main__":
    {"solve": lambda a: solve(a), "places": lambda a: places(), "sub": lambda a: sub(a)}[sys.argv[1]](sys.argv[2:])
