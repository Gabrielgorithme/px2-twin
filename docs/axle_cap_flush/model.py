"""AXLE-CAP-FLUSH: two ways to hold the cam axle with nothing sticking out, solved in contact on the one-piece clamp with LIMB-PRESS's opened pocket.

closed: no cap. The foot is one metal with the clamp, a blind 6.05 bore 8.5 deep from the cam's side, a rounded nose round it.
sunk:   the cap stays, deeper, its two M3 x 10 socket heads (5.5 x 3) sunk level with its face; 6.5 mm of free screw, which bends half as
        much as the 4.5 of an M3 x 8 (tried first: u 0.84, and 0.93 on the finer mesh); 3.5 mm of thread instead of 2.05.
Both: the foot goes 1.5 further along the axle (z -7.5, today -9), so the bore has a full 1.0 floor (drift hole 2.0, 1.2 off centre, away from the wall) and today's R8 moves with it.

Frame, loads, supports, loose tilted axle, screw bars and how they are read: docs/dryfire/cap_screws/model.py (M) and docs/dryfire/clamp_bore/bore.py (B).

    python -m docs.axle_cap_flush.model shapes                              -> closed.step, sunk_clamp.step, sunk_cap.step (part frame), shapes.json
    python -m docs.axle_cap_flush.model closed:<dry|shot>:<h>[:el] ...       -> results.json   (friction does not enter: one part)
    python -m docs.axle_cap_flush.model sunk:<mu>:<preload N>:<load N>:h<h> ... -> results.json
    python -m docs.axle_cap_flush.model today:...                            as sunk, his M3 today (check of the method)
    mesh=<closed|sunk>                                                      mesh only
Simulated; friction, preload and limb load direction assumed as in the two models above."""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.cap_screws import model as M
from docs.dryfire.clamp_bore import bore as B
from docs.dryfire.gains.clamp_ep import EP460
from tools import fe

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.json"
OPEN = HERE.parents[1] / "docs/limb_press/clamp_open.step"
BACK, FLOOR, NOSE, RHO = -7.5, -8.5, 6.25, 2.81e-3
SP = M.SPLIT
M.SHAPES["sunk"] = dict(rs=1.25, rh=2.75, k=3.0, rn=1.5, seat=0.05, L=13.0, dz=-0.3, cone=False, hole=1.6, thick=9.55)
RECESS = 3.0
# what stops the clamp from sliding on to the cam is the 26.1 axle's end on the bore's floor (AXLE-BEND). bore.py and M hold a corner of the clamp's face
# instead, where a 25 axle let it touch the cam: about 750 N that yield that corner in the model only. closed: the floor; sunk: M's corner, or :floor
ON_FLOOR = {"ball": [10.0, -6.7, FLOOR, 1.2], "body": 0, "centroid": True}
LOADS = {"dry": 4750.0, "shot": 2020.0}
WHERE = os.environ.get("ACF_WHERE", "winder")


def clamp(occ):
    """the one-piece clamp moved +0.1 as in M, screw holes filled, half bore open to z -8.5, foot carried on to z BACK with the R8 behind it"""
    c = [x for x in occ.importShapes(str(OPEN)) if x[0] == 3]
    occ.translate(c, 0, 0.1, 0)
    c, _ = occ.fuse(c, [(3, occ.addCylinder(x, SP, -13.0, 0, 4.2, 0, 1.3)) for x in M.XS])
    zc = -3.77 + (BACK + 9.0)
    add, _ = occ.cut([(3, occ.addBox(0, SP, -9.5, 20, 2.0, zc + 9.5))], [(3, occ.addCylinder(-1, -13.55, zc, 22, 0, 0, 8.0))])
    c, _ = occ.fuse(c, add)
    return c


def bore(occ):
    return [(3, occ.addCylinder(B.PX, B.PY, -18.0, 0, 0, FLOOR + 18.0, B.RB)), (3, occ.addCylinder(B.PX, B.PY - 1.2, -9.0, 0, 0, 8.0, 1.0))]


def axle(occ, gmsh):
    pin = occ.addCylinder(0, 0, B.Z_MID, 0, 0, B.Z_END - B.Z_MID, B.RP)
    occ.synchronize()
    top = [t for _, t in gmsh.model.getEntitiesInBoundingBox(-3.1, -3.1, B.Z_END - 0.01, 3.1, 3.1, B.Z_END + 0.01, 1)]
    a = occ.fillet([pin], top, [0.5], removeVolume=True)
    c = B.RB - B.RP + B.PRESS
    occ.rotate(a, 0, 0, B.Z_MOUTH, -B.D[1], B.D[0], 0, 2 * c / (B.Z_END - 0.5 - B.Z_MOUTH))
    occ.translate(a, B.PX - c * B.D[0], B.PY - c * B.D[1], 0)
    return a


def nose(occ):
    """seen along the axle: a circle NOSE round the axle and straight flanks from the clamp's two corners at the old split face, tangent to it"""
    p, r = np.array([B.PX, B.PY]), NOSE
    pts = []
    for x, s in ((0.0, 1), (20.0, -1)):
        d = np.array([x, SP]) - p
        L = float(np.hypot(*d))
        a = math.atan2(d[1], d[0]) + s * math.acos(r / L)
        pts.append(p + r * np.array([math.cos(a), math.sin(a)]))
    P = lambda x, y: occ.addPoint(x, y, -17.0)  # noqa: E731
    a, b, t0, t1 = P(0, SP), P(20, SP), P(*pts[0]), P(*pts[1])
    m, low = P(*p), P(p[0], p[1] - r)
    k = [occ.addLine(a, t0), occ.addCircleArc(t0, m, low), occ.addCircleArc(low, m, t1), occ.addLine(t1, b), occ.addLine(b, a)]
    v = occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(k)]))], 0, 0, BACK + 17.0)
    return [x for x in v if x[0] == 3]


def solids(occ, name, holes=True, mouth=0.0):
    """[clamp] or [clamp, cap] in M's frame"""
    c = clamp(occ)
    if name == "closed":
        c, _ = occ.fuse(c, nose(occ))
        c, _ = occ.cut(c, bore(occ))
        if mouth:                                              # the bore's edge on the cam's side rounded
            occ.synchronize()
            e = [t for _, t in occ.getEntitiesInBoundingBox(B.PX - 3.1, B.PY - 3.1, -17.01, B.PX + 3.1, B.PY + 3.1, -16.99, 1)]
            c = [x for x in occ.fillet([c[0][1]], e, [mouth]) if x[0] == 3]
        return [c]
    s = M.shape("sunk")
    top, zs, xs = SP - s["thick"], -13.0 + s["dz"], (10 - s["x"], 10 + s["x"])
    c, _ = occ.cut(c, bore(occ) + ([(3, occ.addCylinder(x, SP - 0.5, zs, 0, 4.5, 0, 1.25)) for x in xs] if holes else []))
    cut = bore(occ)
    for x in xs:
        cut += [(3, occ.addCylinder(x, top - 1, zs, 0, s["thick"] + 2, 0, s["hole"])), (3, occ.addCylinder(x, top - 1, zs, 0, 1 + s["seat"] + s["k"], 0, RECESS))]
    cap, _ = occ.cut([(3, occ.addBox(0, top, -17.0, 20, s["thick"], BACK + 17.0))], cut)
    return [c, cap]


def build(gmsh, name="closed", mouth=0.0):
    occ = gmsh.model.occ
    v = solids(occ, name, holes=False, mouth=mouth)
    a = axle(occ, gmsh)
    if name == "closed":
        occ.synchronize()
        return
    s = M.shape(name)
    top, zs, xs = SP - s["thick"], -13.0 + s["dz"], (10 - s["x"], 10 + s["x"])
    c, cap = v
    occ.translate(cap, 0, M.PRESS, 0)
    bars, tops = [], []
    for x in xs:
        c, _ = occ.cut(c, [(3, occ.addCylinder(x, SP - 0.5, zs, 0, 0.85, 0, s["rn"] + 0.05))])
        h, f, t = M.screw(occ, s, x, zs, top + s["seat"] + 2 * M.PRESS)
        tops += h + f
        bars += t
    c, _ = occ.cut(c, bars, removeTool=False)
    occ.fragment(c, bars + tops)
    occ.synchronize()
    del a


def limb_loads(F):
    from docs.fe.crosscheck.fe_bow import clamp_split
    Re, Rf, n = clamp_split("brace")
    return [fe.force({"box": [[17.4, -2.6, -12.55], [20.1, -2.3, 12.6]], "normal": [0, 1, 0], "body": 0, "centroid": True}, [0, -Re * F, 0]),
            fe.force({"box": [[2.9, -2.6, -12.55], [4.6, -2.3, 12.6]], "normal": [0, 1, 0], "body": 0, "centroid": True}, [0, -Rf * F, 0]),
            fe.force({"box": [[2.88, -2.5, -15.1], [3.12, 2.7, 14.0]], "normal": [1, 0, 0], "body": 0, "centroid": True}, [-n * F, 0, 0])]


def closed_case(load, h, ep, mouth=0.0):
    ax = {**fe.cyl([B.PX, B.PY, 0], [0, 0, 1], B.RB, tol=0.04), "body": 0, "box": [[6.5, -11, -17.01], [13.5, -4.6, FLOOR + 0.01]]}
    pin = {"box": [[5, -12, -17.8], [15, -3, B.Z_END - 0.03]], "body": 1}
    r = f"Abs(Sqrt((x-10)^2+(y+7.743)^2)-3.0)"
    sizes = [f"{0.45 * h}+0.4*Max(0,Max({r}-0.3,z+8.4))", f"{0.8 * h}+0.4*Max(0,Max(y+1.5,z+1.5))"]
    return dict(name=f"ACF_closed_{load}_{'ep' if ep else 'el'}_h{int(100 * h)}", geometry={"py": "docs.axle_cap_flush.model:build", "args": {"name": "closed"} | ({"mouth": mouth} if mouth else {}), "cache_tag": "acf4"},
                h=2.4 * h, fields=sizes, curvature=8, contacts=[fe.contact(ax, pin, 0.0, M.K)], high_order_optimize=0, algo3d=1,
                fix=[fe.fix({"box": [[5, -12, B.Z_MID - 0.05], [15, -3, B.Z_MID + 0.05]], "body": 1}, "xyz"),
                     fe.fix(ON_FLOOR, "z"), {**fe.stabilize(B.HOLD, "x", body=0), "rect": [[*B.E, 0], [0.0, 0.0, 1.0]]}],
                loads=limb_loads(LOADS[load]), material=[EP460 if ep else "7075-T6", "steel"], allowable=[460.0, 1300.0], first_inc=0.1)


def spots(X, tets, body, S, q=None):
    """highest von Mises and first principal per region of the clamp (node values), the metal round the held spots left out"""
    n = np.unique(tets[body == 0])
    P, S = X[n], S[n]
    T = S[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    d = T - np.trace(T, axis1=1, axis2=2)[:, None, None] * np.eye(3) / 3
    vm, s1 = np.sqrt(1.5 * (d * d).sum((1, 2))), np.linalg.eigvalsh(T)[:, 2]
    x, y, z = P.T
    r = np.hypot(x - B.PX, y - B.PY)
    away = (np.linalg.norm(P - np.array(B.HOLD), axis=1) > 2) & (np.linalg.norm(P - [19.5, -7.4, -17.0], axis=1) > 2) & (np.linalg.norm(P - ON_FLOOR["ball"][:3], axis=1) > 1.6)
    foot = (z < -7.4) & (y < -5.5) & (r < 9)
    reg = {"nose and flanks, 0.5 or more off the bore": foot & (r > B.RB + 0.5) & (y < -7.5), "nose, outer skin over the bore": foot & (y < -12.0) & (r > NOSE - 0.1),
           "bore wall, within 0.5": foot & (r <= B.RB + 0.5), "floor of the bore": (z > FLOOR - 0.01) & (z < BACK + 0.01) & (r < 3.1),
           "wall by the bore, z -9 to -2": (z > -9) & (z < -2) & (y < -2.4) & (r > 3.5), "pocket face over the bore": (abs(y + 2.45) < 0.03) & (z < -6) & (z > -12.4) & (x > 4) & (x < 17.4),
           "axle-side wall beyond, z -2 to 12.5": (z >= -2) & (z < 12.5) & (y < -2.4) & (x > 4), "far wall": (y > 2.6) & (z > -12) & (z < 12.5) & (x > 4)}
    out = {}
    for k, m in reg.items():
        m = m & away
        if m.any():
            i, j = np.argmax(np.where(m, vm, -1)), np.argmax(np.where(m, s1, -1e9))
            out[k] = dict(vm_MPa=round(float(vm[i])), at=P[i].round(1).tolist(), tension_MPa=round(float(s1[j])), tension_at=P[j].round(1).tolist())
            if q is not None:
                out[k]["plastic_pct"] = round(100 * float(q[n][m].max()), 3)
    return out


def save(key, r):
    o = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated"}
    o[key] = r
    OUT.write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", key, json.dumps(r, default=float), flush=True)


def run_closed(a):
    q = a.split(":")
    c = closed_case(q[1], float(q[2]), "el" not in q)
    r = fe.solve(c, where=WHERE, timeout_s=5400, quiet=True)
    f = r.fields()
    save(a, dict(key=r["key"], n_nodes=r["n_nodes"], axle_N=LOADS[q[1]], solve_s=r["solve_s"], warnings=r["warnings"], reactions=r["reactions"], equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"],
                 spots=spots(f["nodes"], f["tets"], f["body"], f["stress"], f.get("peeq") if hasattr(f, "get") else (f["peeq"] if "peeq" in f else None))))


def sunk_case(name, mu, F, h, floor=False):
    c = M.case(name, mu, F, True, h)
    if floor:
        c["fix"][1] = fe.fix(ON_FLOOR, "z")
        c["name"] += "_floor"
    if name == "sunk":
        tag = c["geometry"]["cache_tag"]
        c["name"] = "ACF_" + c["name"]
        c["geometry"] = {"py": "docs.axle_cap_flush.model:build", "args": {"name": "sunk"}, "cache_tag": "acf2" + tag}
        c["contacts"][0]["slave"]["box"][1][2] = FLOOR + 0.01
    return c


def write_deck(a):
    """the CalculiX deck of a case in scratch/axle_cap_flush/decks, for quick.py"""
    from tools.fe import ccx
    from tools.fe.case import normalise
    from tools.fe.mesh import build_mesh
    from docs.dryfire.holder import model as H
    q, tmp = a.split(":"), HERE.parents[1] / "scratch/axle_cap_flush/decks"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / (a.replace(":", "_") + ".inp")
    if q[0] == "closed":
        c = normalise(closed_case(q[1], float(q[2]), "ep" in q, 0.6 if "round" in q else 0.0))
        mesh, _ = build_mesh(c, c["h"], [])
        ccx.write_inp(p, mesh, c)
        return p
    s, pre = M.shape(q[0]), float(q[2])
    c = normalise({**sunk_case(q[0], float(q[1]), float(q[3]), float(q[4][1:]), "floor" in q), "material": [EP460, "steel", EP460] + [M.STEEL] * 6 if "ep" in q else ["7075-T6", "steel", "7075-T6"] + [M.STEEL] * 6, "first_inc": 0.5})
    mesh, _ = build_mesh(c, c["h"], [])
    M.order(mesh)
    H.straighten(mesh)
    ccx.write_inp(p, mesh, c)
    p.write_text(M.deck(p.read_text(encoding="ascii"), shrink_of(s, pre), len(c["contacts"])), encoding="ascii", newline="\n")
    return p


def shrink_of(s, pre):
    free = (SP + 0.35) - (SP - s["thick"] + s["seat"] + s["k"])
    return pre / free * ((free + 1.2) / (math.pi * s["rs"] ** 2 * 210000) + M.CAL[s["rs"]])


def run_sunk(a):
    from tools.fe import ccx
    from tools.fe.case import normalise, settings
    from tools.fe.mesh import build_mesh
    from docs.dryfire.holder import model as H
    q = a.split(":")
    name, mu, pre, F, h = q[0], float(q[1]), float(q[2]), float(q[3]), float(q[4][1:])
    s = M.shape(name)
    c = normalise({**sunk_case(name, mu, F, h), "material": ["7075-T6", "steel", "7075-T6"] + [M.STEEL] * 6, "first_inc": 0.5})
    mesh, _ = build_mesh(c, c["h"], [])
    M.order(mesh)
    H.straighten(mesh)
    shrink = shrink_of(s, pre)
    tmp = HERE.parents[1] / "scratch/axle_cap_flush"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"{c['name']}.inp"
    ccx.write_inp(p, mesh, c)
    text = M.deck(p.read_text(encoding="ascii"), shrink, len(c["contacts"]))
    key = "CS_" + hashlib.sha256(text.encode()).hexdigest()[:16]
    d = settings()["cache"] / key
    d.mkdir(exist_ok=True)
    inp = d / f"{c['name']}.inp"
    np.savez_compressed(d / "mesh.npz", nodes=mesh.nodes, tets=mesh.tets, body=mesh.body)
    print(a, key, len(mesh.nodes), "nodes", flush=True)
    if not inp.with_suffix(".frd").exists():
        inp.write_text(text, encoding="ascii", newline="\n")
        print(a, ccx.run_ccx(inp, WHERE, 5400, hint=dict(n_nodes=len(mesh.nodes), nonlinear=True, expect_s=600)), flush=True)
    r = M.read(d, inp, mesh, s, mu, pre, c)
    fr = M.frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))
    save(a, dict(key=key, nodes=len(mesh.nodes), friction=mu, preload_asked_N=pre, axle_N=F, shape=s, **r, clamp_spots=spots(mesh.nodes, mesh.tets, mesh.body, fr[-1]["STRESS"])))


def shapes():
    import gmsh
    out = {"label": "geometry", "density_g_mm3": RHO}
    for name in ("closed", "sunk"):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        v = solids(occ, name)
        for part, t in zip(("clamp", "cap"), v):
            assert len(t) == 1, (name, part, t)
            occ.translate(t, 0, -0.1, 0)
            occ.synchronize()
            m = occ.getMass(*t[0])
            out[f"{name} {part}"] = dict(mm3=round(m, 1), grams=round(m * RHO, 2), box=[round(x, 2) for x in occ.getBoundingBox(*t[0])])
        for part, t, o in zip(("clamp", "cap"), v, v[::-1]):
            gmsh.write(str(HERE / f"{name}.step")) if name == "closed" else None
            if name == "sunk":
                gmsh.clear()
                w = solids(occ, name)
                occ.remove(w[1] if part == "clamp" else w[0], recursive=True)
                occ.translate(w[0] if part == "clamp" else w[1], 0, -0.1, 0)
                occ.synchronize()
                gmsh.write(str(HERE / f"sunk_{part}.step"))
        gmsh.finalize()
    (HERE / "shapes.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


def mesh_only(name, h):
    from tools.fe.case import normalise
    from tools.fe.mesh import build_mesh, faces_or_fail
    c = normalise(closed_case("dry", h, True) if name == "closed" else {**sunk_case(name, 0.1, 4750.0, h), "material": "steel"})
    m, _ = build_mesh(c, c["h"], [])
    if name != "closed":
        M.order(m)
    print(name, h, len(m.nodes))
    for b in range(m.n_bodies):
        n = m.nodes[np.unique(m.tets[m.body == b])]
        print(b, len(n), n.min(0).round(2), n.max(0).round(2))
    for i, q in enumerate(c["contacts"]):
        print("contact", i, *(round(float(m.bf_area[faces_or_fail(m, q[w], w)].sum()), 1) for w in ("slave", "master")))
    for q in c["loads"]:
        print("load", round(float(m.bf_area[faces_or_fail(m, q["on"], "l")].sum()), 1), q["force"])


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "shapes":
            shapes()
        elif a.startswith("mesh="):
            n, h = a[5:].split(":")
            mesh_only(n, float(h))
        elif a.startswith("closed"):
            run_closed(a)
        else:
            run_sunk(a)
