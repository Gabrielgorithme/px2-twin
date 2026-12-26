"""MOUNT-TAKEUP: the arm with one straight slot along the cable's pull, solved with drawn.py's contact model and drawn_sub.py's arm alone.

The slot is parallel to the pull, so moving the knob does not move the line the cable pulls on, and no slot wall stands across it.
Two ways a dry fire can end at any knob place:
  slides: friction gives way, the shoulder runs to the slot's front end and stops there            -> front, front_fine
  holds:  the clamp keeps the knob where it was (friction 0.35 so that it does; clamp as torqued)  -> rear_holds, mid_holds
    python -m docs.dryfire.parts.takeup solve <case> ...      -> takeup.json
    python -m docs.dryfire.parts.takeup readin <case> ...     -> takeup.json                  finished on Winder after its script had stopped
    python -m docs.dryfire.parts.takeup places                -> takeup.json "places"        the arm alone at the slot's ends and between
    python -m docs.dryfire.parts.takeup sub <case|place/+9> -> takeup.json "sub"         the three far spots, meshed finer"""
from __future__ import annotations

import contextlib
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
HOLE = G.REPO / "docs/cad/MOUNT-TAKEUP/Tensioner_hole.step"      # proposal: a plain hole at today's knob place, the knob's size takes up the cable's length
DR.ENDS["hole"] = np.array([57.0 - 247.4868, 38.55 - 0.05])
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
DR.ENDS["cad_s"] = FRONT - 1.0 * E
TIPS |= {"tip_spacer1_hi": dict(TIP, end="cad_s", spacer=1.0), "tip_front_hi": dict(TIP, end="front")}      # the shortest piece; no piece
TIPS |= {"tip_flush_hi": dict(TIP, end="rear_s", spacer=True, low=0.0), "tip_flush_lo": dict(TIP, end="rear_s", spacer=True, low=0.0, delta=0.03, mu=0.1),
         "tip_low02_lo": dict(TIP, end="rear_s", spacer=True, low=0.02, delta=0.03, mu=0.1)}      # the piece as high as the arm, or 0.02 lower at top and bottom: it carries the foot too
HOLES = {"hole_big": dict(DR.BASE, end="hole", delta=0.06, knob_r=10.2, foot_r=9.2), "hole_small": dict(DR.BASE, end="hole", delta=0.06)}      # groove floors D17.4 and D15, 9.2 kN of clamp
HT = dict(DR.BASE, end="hole", tip=True, root=False, hr=0.0, hm=0.0, h=0.55, hk=1.3)      # the arm's end alone, on this PC: both ends of clamp and friction
HOLES["tip_hole_lo_fine_c"] = dict(HT, delta=0.03, mu=0.1, h=1.1, hk=0.8)      # second density for the knob's bore
HOLES |= {"tip_hole_lo_c": dict(HT, delta=0.03, mu=0.1), "tip_hole_hi_c": dict(HT, delta=0.06, mu=0.35), "tip_hole_big_lo_c": dict(HT, delta=0.03, mu=0.1, knob_r=10.2, foot_r=9.2), "tip_hole_big_hi_c": dict(HT, delta=0.06, mu=0.35, knob_r=10.2, foot_r=9.2)}
ED = dict(HT, delta=0.03, mu=0.1)      # low clamp and friction: hole's top edge and knob's bore both fine, two densities, both knob sizes
BIG = dict(knob_r=10.2, foot_r=9.2)
HOLES |= {"edge_small": dict(ED, h=0.5, hk=0.8), "edge_small_fine": dict(ED, h=0.36, hk=0.6), "edge_big": dict(ED, **BIG, h=0.5, hk=0.8), "edge_big_fine": dict(ED, **BIG, h=0.36, hk=0.6)}
CASES |= HOLES
TIPS |= {k + "_c": dict(v, h=0.9, hk=1.6, coarse=True) for k, v in TIPS.items()}      # coarser, for this PC: the first density
CASES |= TIPS


def spacer(gmsh, t=3.5, half=4.5, low=0.05):
    """The loose piece ahead of the shoulder: both its rounds R5.05 like the slot, 9 wide, 0.05 lower than the arm above and below."""
    occ = gmsh.model.occ
    P = FRONT - t * E
    z0, h = G.Z_BOT - 1.4 + low, G.Z_TOP + 1.0 - G.Z_BOT + 1.4 - 2 * low
    a = np.radians(42.0)
    q = [(3, occ.addBox(P[0], P[1] - half, z0, t, 2 * half, h)), (3, occ.addBox(P[0] + t, P[1] - half, z0, 8.0, 2 * half, h))]
    occ.rotate(q, *P, 0, 0, 0, 1, a)
    nose, _ = occ.intersect([q[1]], [(3, occ.addCylinder(*FRONT, z0, 0, 0, h, 5.05))])
    body, _ = occ.fuse([q[0]], nose)
    body, _ = occ.cut(body, [(3, occ.addCylinder(*P, z0 - 1, 0, 0, h + 2, 5.05))])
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


@contextlib.contextmanager
def part(step):
    old = DR.STEP
    DR.STEP = step
    try:
        yield
    finally:
        DR.STEP = old


def hole_build(gmsh, **p):
    with part(HOLE):
        DR.build(gmsh, **p)


def hole_sub(gmsh, box, sha=""):
    with part(HOLE):
        DS.build(gmsh, box)


def build(gmsh, rim=0.0, spacer_on=False, spacer_t=3.5, spacer_low=0.05, **p):
    old = DR.edges03
    if rim:
        DR.edges03 = lambda *a: rim_round(*a, rim)
    try:
        DR.build(gmsh, **p)
        if spacer_on:
            spacer(gmsh, spacer_t, low=spacer_low)
    finally:
        DR.edges03 = old


def wing_only(gmsh, sha=""):
    DR.wing(gmsh)


def sub_build(gmsh, box, sha=""):
    DS.build(gmsh, box)


def case(name):
    from tools import fe
    kw = dict(CASES[name])
    if name in HOLES:
        with part(HOLE):
            c = DR.case("MTU_" + name, **kw)
        c["geometry"] = dict(c["geometry"], py="docs.dryfire.parts.takeup:hole_build", cache_tag="t1")
        return c
    rim, sp = kw.pop("rim", 0.0), kw.pop("spacer", False)
    coarse, low = kw.pop("coarse", False), kw.pop("low", None)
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
            if sp is not True:
                c["geometry"]["args"]["spacer_t"] = sp
            c["material"].append(dict(c["material"][0]))
            c["contacts"][1]["master"]["body"] = 3
            fr = [*(FRONT + 6.0 * E), 14.0]
            arc = lambda b: fe.cyl([*FRONT, 0], [0, 0, 1], 5.05, body=b, tol=0.05, centroid=True, box=[[-260, 0, zb + 0.06], [-170, 60, zs - 0.51]], ball=[*fr, 7.4])  # noqa: E731
            c["contacts"].append(fe.contact(arc(3), arc(0), mu=kw["mu"], k=T.sc.KC))
        c["refine"].append(dict(at=[S[0], S[1], 19.0], r=8.5, h=0.6))      # the faces under the knob carry the load here
        if kw.get("tip"):
            c["refine"][-1]["h"] = 0.8
            hot = [dict(b, at=[b["at"][0] + S[0] - REAR[0], b["at"][1] + S[1] - REAR[1], 19.0]) for b in HOT] if kw["end"] == "cad_s" else HOT
            c["refine"] += hot
            if coarse:
                c["refine"] = [b for b in c["refine"] if not (b["r"] == 8.5 and b["h"] == 0.8)]
                c["refine"][-2:] = [dict(b, h=0.5) for b in hot]
            K = S + (kw["bore"] - T.M8["RS"]) * T.D
            foot = fe.box([-260, 0, 18.99], [-170, 60, 19.0 + (0.12 if rim else 0.01)])
            if low is not None:
                c["geometry"]["args"]["spacer_low"] = low
                c["contacts"] += [fe.contact(fe.plane("z", 19.0 - low, body=3), dict(foot, body=1, centroid=True), mu=kw["mu"], k=T.sc.KC),
                                  fe.contact(fe.plane("z", 9.0 + low, body=3), fe.plane("z", 9.0 + kw["delta"], body=2), mu=kw["mu"], k=T.sc.KC)]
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
        r = fe.solve(case(n), where="local" if n.endswith("_c") else "winder", timeout_s=7200, quiet=True)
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



def deck_mesh(inp):
    """The mesh a deck was solved with, read from the deck (gmsh numbers its nodes differently from one process to the next)."""
    from tools.fe.mesh import finish
    nodes, tets, body, at = [], [], [], None
    for ln in inp.read_text().splitlines():
        if ln.startswith("*"):
            at = "N" if ln.startswith("*NODE,") else int(ln.split("ELSET=B")[1]) if ln.startswith("*ELEMENT,") else None
        elif at == "N":
            nodes.append(ln.split(",")[1:])
        elif at is not None:
            v = [int(q) for q in ln.split(",")]
            tets.append(v)
            body.append(at)
    tets, body = np.array(tets), np.array(body)
    o = np.argsort(tets[:, 0])
    return finish(np.array(nodes, float), (tets[o, 1:] - 1).astype(np.int32), body[o])


def readin(names):
    """A solve that Winder finished after its waiting script had stopped: post-process its files, never solve again.
    The mesh is the solved deck's own; loads, contacts and supports are written again from this case and must equal the solved deck byte for byte."""
    import re
    import shutil

    from tools import fe
    from tools.fe import api, ccx
    for n in names:
        d = DS.CACHE / fe.case_key(case(n))
        tag, kept = "MTU_" + n, G.REPO / "scratch/mt/readin" / n
        if (d / "result.json").exists() or not (d / f"{tag}.frd").exists():
            print(n, "nothing to read in: result there already, or Winder not done", d, flush=True)
            continue
        if not kept.exists():
            shutil.copytree(d, kept)
        log = (kept / f"{tag}.log").read_text(errors="replace")
        if "Job finished" not in log or "*ERROR" in log or "too many cutbacks" in log:
            raise ccx.FEError("the solve did not finish; log: " + str(kept / f"{tag}.log"))

        def finished(inp, where="winder", timeout_s=0.0, hint=None):
            if inp.read_bytes() != (kept / inp.name).read_bytes():
                raise ccx.FEError("the deck written now is not the solved one")
            for q in kept.glob(tag + ".*"):
                shutil.copy(q, d / q.name)
            m = re.search(r"Total CalculiX Time: *([0-9.]+)", log)
            return dict(secs=float(m.group(1)) if m else 0.0, mem_GB=0.0, where="winder")
        old = ccx.run_ccx, api.build_mesh
        ccx.run_ccx, api.build_mesh = finished, lambda c, h, balls, *a, **k: (deck_mesh(kept / f"{tag}.inp"), h)
        try:
            solve([n])
        finally:
            ccx.run_ccx, api.build_mesh = old


def tips(names):
    """What the arm's end solves say where it matters: faces under the knob's foot, slot's front round, the piece and the screw."""
    for n in names:
        kw = CASES[n]
        f = np.load(DS.CACHE / load()[n]["key"] / "fields.npz")
        X, vm, tt, b = f["nodes"], f["vm"], f["tets"], f["body"]
        on = {k: np.isin(np.arange(len(X)), np.unique(tt[b == k])) for k in range(int(b.max()) + 1)}
        with DR.at(kw["end"]):
            S = G.F + T.GAP * T.D
        P = X[tt[:, :4]]
        vol, mid, q = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6, vm[tt].mean(1), P.mean(1)
        r, rf = np.linalg.norm(X[:, :2] - S, axis=1), np.linalg.norm(X[:, :2] - FRONT, axis=1)
        away = X[:, 1] > 26.0                                    # not the cut face
        near = (b == 0) & (np.linalg.norm(q[:, :2] - S, axis=1) < 13) & (q[:, 1] > 26)
        d = {"arm, top face under the foot": T.top(X, vm, on[0] & away & (X[:, 2] > 18.0) & (r < 9.5), 2), "arm, under the washer": T.top(X, vm, on[0] & away & (X[:, 2] < 9.6) & (r < 12.5), 2),
             "arm, slot's front round": T.top(X, vm, on[0] & (rf < 5.6) & (X[:, 2] > 9.6) & (X[:, 2] < 18.4) & ((X[:, :2] - FRONT) @ E > 0), 2), "arm, anywhere": T.top(X, vm, on[0] & away, 2),
             "knob": T.top(X, vm, on[1], 2), "screw core": T.top(X, vm, on[2] & (X[:, 2] < 11.7) & (np.linalg.norm(X[:, :2] - S, axis=1) < 3.3), 1)}
        if 3 in on:
            d["piece"] = T.top(X, vm, on[3], 3)
        d["arm, mm3 over 391 and 460 MPa"] = [round(float(vol[near & (mid > v)].sum()), 2) for v in (391.0, 460.0)]
        w = load()[n]["screw_sections"][-1]
        d["clamp_N"] = w["tension_N"]
        save("tips", dict(load().get("tips", {}), **{n: d}))
        print(n, json.dumps(d), flush=True)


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
            if n in HOLES and s == "front":                     # u 0.53 on the whole arm: one density is enough
                continue
            fix = [fe.fix(fe.plane(a, v), "y") if abs(v - G.Y_SYM) < 1e-9 else fe.fix_field(fe.plane(a, v), key) for a, v in DS.cuts(box)]
            row = {}
            for h in (0.25, 0.12):
                c = dict(name=f"MTU_sub_{n.replace('/', '_').replace(' ', '_').replace('+', 'u')}_{s}_{int(h * 100)}", material=T.case("x", **DR.BASE)["material"][0], fix=fix, loads=[], h=1.2, refine=[dict(at=at, r=1.5, h=h)], curvature=0,
                         peak_in={"ball": [*at, 2.5]}, converge=False, second_order_linear=1, high_order_optimize=0, geometry={"py": "docs.dryfire.parts.takeup:" + ("hole_sub" if n in HOLES else "sub_build"), "cache_tag": "t1",
                                   "args": {"box": box, "sha": hashlib.sha256(HOLE.read_bytes()).hexdigest()[:16] if n in HOLES else SHA}})
                r = fe.solve(c, timeout_s=1800, quiet=True)
                f = np.load(DS.CACHE / r["key"] / "fields.npz")
                row[f"h {h}"] = [*T.top(f["nodes"], f["vm"], np.linalg.norm(f["nodes"] - at, axis=1) < 2.5, 1)[0], r["key"], r["n_nodes"]]
            d = load().get("sub", {})
            d.setdefault(n, {})[s] = row
            save("sub", d)
            print(n, s, row, flush=True)


if __name__ == "__main__":
    {"solve": lambda a: solve(a), "readin": lambda a: readin(a), "places": lambda a: places(), "sub": lambda a: sub(a), "tips": lambda a: tips(a)}[sys.argv[1]](sys.argv[2:])
