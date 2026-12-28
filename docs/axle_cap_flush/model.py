"""AXLE-CAP-FLUSH: three ways to hold the cam axle with nothing sticking out, solved in contact on the one-piece clamp with LIMB-PRESS's opened pocket.

closed: no cap. The foot is one metal with the clamp, a blind 6.05 bore 8.5 deep from the cam's side, a rounded nose round it.
sunk:   the cap stays, deeper, its two M3 x 10 socket heads (5.5 x 3) sunk level with its face; 6.5 mm of free screw, which bends half as
        much as the 4.5 of an M3 x 8 (tried first: u 0.84, and 0.93 on the finer mesh); 3.5 mm of thread instead of 2.05.
keyed:  a square insert 12 wide in a channel of the foot, held by two M4 x 8 set screws lengthwise in the seams (half thread in each part), loaded in shear.
All: the foot goes 2.5 further along the axle (z -6.5, today -9), so the bore has a full 2.0 floor (drift hole 2.0, off centre) and today's R8 moves with it.

Frame, loads, supports, loose tilted axle, screw bars and how they are read: docs/dryfire/cap_screws/model.py (M) and docs/dryfire/clamp_bore/bore.py (B).

    python -m docs.axle_cap_flush.model shapes                              -> <closed|keyed|sunk>_<clamp|insert|cap>.step (part frame), shapes.json
    python -m docs.axle_cap_flush.model <closed|keyed>:<dry|shot>:<h>[:el][:round1.0][:end] ... -> results.json   (friction does not enter: one part)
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
BACK, FLOOR, NOSE, RHO = -6.5, -8.5, 7.0, 2.81e-3
BLEND, CORNER, WALL, EDGE = 5.0, 4.0, -5.55, 0.5                    # foot to wall; where the nose leaves the clamp's sides; the wall's outer face; his 0.5 x 45 edges
ZHOLD = [18.5, -5.5, -17.0]
SP = M.SPLIT
M.SHAPES["sunk"] = dict(rs=1.25, rh=2.75, k=3.0, rn=1.5, seat=0.05, L=13.0, dz=-0.3, cone=False, hole=1.6, thick=9.55)
RECESS = 3.0
MOUTH = 1.0
KEY = dict(w=6.0, y=-10.5, z0=-15.5, thick=6.5)
# Held as in M: a spot by the edge of the clamp's cam-side face, along the axle (what the leaning axle's shoulder pushes along z ends there). Cases with ":end" also press the
# 743 N (dry fire) or 127 N (shot) that AXLE-BEND gives for the axle's end on the bore's floor, the limb's edge pushing back as much: the check of the floor.
# Holding a patch at the limb's edge instead (tried) took the moment the axle has to carry and hid the marks at the bore's edge
END_N = {"dry": 743.0, "shot": 127.0}
ON_FLOOR = {"ball": [B.PX - 1.6 * float(B.D[0]), B.PY - 1.6 * float(B.D[1]), FLOOR, 0.9], "body": 0, "centroid": True}
BY_LIMB = {"box": [[4, -1.2, -15.2], [10, 1.4, -14.6]], "body": 0, "centroid": True}
LOADS = {"dry": 4750.0, "shot": 2020.0}
WHERE = os.environ.get("ACF_WHERE", "winder")


def clamp(occ, longer=True):
    """the one-piece clamp moved +0.1 as in M, screw holes filled, half bore open to z -8.5, foot carried on to z BACK with the R8 behind it"""
    c = [x for x in occ.importShapes(str(OPEN)) if x[0] == 3]
    occ.translate(c, 0, 0.1, 0)
    c, _ = occ.fuse(c, [(3, occ.addCylinder(x, SP, -13.0, 0, 4.2, 0, 1.3)) for x in M.XS])
    if not longer:
        return c
    zc = -3.77 + (BACK + 9.0)
    add, _ = occ.cut([(3, occ.addBox(0, SP, -9.5, 20, 2.0, zc + 9.5))], [(3, occ.addCylinder(-1, -13.55, zc, 22, 0, 0, 8.0))])
    c, _ = occ.fuse(c, add)
    return c


def bore(occ):
    return [(3, occ.addCylinder(B.PX, B.PY, -18.0, 0, 0, FLOOR + 18.0, B.RB)), (3, occ.addCylinder(B.PX + 1.3, B.PY - 1.0, -9.0, 0, 0, 8.0, 1.0))]


def axle(occ, gmsh):
    pin = occ.addCylinder(0, 0, B.Z_MID, 0, 0, B.Z_END - B.Z_MID, B.RP)
    occ.synchronize()
    top = [t for _, t in gmsh.model.getEntitiesInBoundingBox(-3.1, -3.1, B.Z_END - 0.01, 3.1, 3.1, B.Z_END + 0.01, 1)]
    a = occ.fillet([pin], top, [0.5], removeVolume=True)
    c = B.RB - B.RP + B.PRESS
    occ.rotate(a, 0, 0, B.Z_MOUTH, -B.D[1], B.D[0], 0, 2 * c / (B.Z_END - 0.5 - B.Z_MOUTH))
    occ.translate(a, B.PX - c * B.D[0], B.PY - c * B.D[1], 0)
    return a


def outline(occ, name, r):
    """the foot seen along the axle, a prism. closed: r round the axle, straight flanks tangent to it from the clamp's sides, those two corners rounded CORNER.
    keyed: square, its two free corners rounded 3"""
    P = lambda q: occ.addPoint(float(q[0]), float(q[1]), -18.0)  # noqa: E731
    p, up = np.array([B.PX, B.PY]), np.array([0, 1.0])

    def corner(c, u, v, k):
        """tangent points and centre of a round k between the directions u and v at c"""
        h = math.acos(u @ v) / 2
        w = (u + v) / np.hypot(*(u + v))
        return c + u * k / math.tan(h), c + v * k / math.tan(h), c + w * k / math.sin(h)
    if name == "closed":
        left, right = [], []
        for x, g, L in ((0.0, 1, left), (20.0, -1, right)):
            c = np.array([x, SP])
            d = c - p
            a = math.atan2(d[1], d[0]) + g * math.acos(r / float(np.hypot(*d)))
            t = p + r * np.array([math.cos(a), math.sin(a)])
            L += [*corner(c, up, (t - c) / np.hypot(*(t - c)), CORNER), t]
        a0, b0, c0, t0, a1, b1, c1, t1 = map(P, left + right)
        m, low = P(p), P(p - [0, r])
        k = [occ.addCircleArc(a0, c0, b0), occ.addLine(b0, t0), occ.addCircleArc(t0, m, low), occ.addCircleArc(low, m, t1), occ.addLine(t1, b1), occ.addCircleArc(b1, c1, a1)]
    else:
        y = SP - KEY["thick"]
        a0, b0, c0 = map(P, corner(np.array([0, y]), up, np.array([1.0, 0]), 3.0))
        a1, b1, c1 = map(P, corner(np.array([20, y]), up, np.array([-1.0, 0]), 3.0))
        k = [occ.addCircleArc(a0, c0, b0), occ.addLine(b0, b1), occ.addCircleArc(b1, c1, a1)]
    tl, tr = P((0, -4)), P((20, -4))
    k = [occ.addLine(tl, a0), *k, occ.addLine(a1, tr), occ.addLine(tr, tl)]
    return [x for x in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(k)]))], 0, 0, 23.0) if x[0] == 3]


def footed(occ, name, r):
    """the clamp with its whole foot drawn new: that outline, a BLEND round into the wall above, and the clamp's own 0.5 x 45 edges carried round it"""
    import gmsh
    zc = BACK + BLEND
    f, _ = occ.cut([(3, occ.addBox(0, -20, -17, 20, 16, 17 + zc))], [(3, occ.addCylinder(-1, WALL - BLEND, zc, 22, 0, 0, BLEND)), (3, occ.addBox(-1, -21, BACK, 22, 21 + WALL - BLEND, 20))])
    f, _ = occ.intersect(f, outline(occ, name, r))
    occ.synchronize()
    edge, side = [], []
    for _, t in gmsh.model.getEntities(1):
        q, near = gmsh.model.getBoundingBox(1, t), [int(x) for x in gmsh.model.getAdjacencies(1, t)[0]]
        if len(near) != 2:
            continue
        back = []
        for n in near:
            w = gmsh.model.getBoundingBox(2, n)
            back.append(w[2] > BACK - 0.05 and (w[5] < BACK + 0.05 or (gmsh.model.getType(2, n) == "Cylinder" and w[5] > zc - 0.05)))
        front = q[5] < -16.99 and q[1] < -4.01
        if front or (back[0] != back[1] and q[1] < WALL - 0.001 and not (abs(q[4] - q[1]) < 0.001 and q[3] - q[0] > 19.5)):
            edge.append(t)
            side.append(near[0])
    f = occ.chamfer([x[1] for x in f], edge, side, [EDGE] * len(edge), removeVolume=True)
    c, _ = occ.cut(clamp(occ, False), [(3, occ.addBox(-1, -20, -18, 22, 16, 18 + zc))])
    c, _ = occ.fuse(c, f)
    return c


def edge_round(occ, mouth):
    """what a round `mouth` takes off the bore's edge on the cam's side"""
    t, _ = occ.cut([(3, occ.addCylinder(B.PX, B.PY, -18, 0, 0, 1 + mouth, B.RB + mouth))], [(3, occ.addTorus(B.PX, B.PY, -17 + mouth, B.RB + mouth, mouth))])
    return [x for x in t if x[0] == 3 and occ.getCenterOfMass(*x)[2] < -17 + mouth and occ.getMass(*x) > 1]


def solids(occ, name, holes=True, mouth=0.0, r=NOSE):
    """[clamp] or [clamp, cap] in M's frame"""
    c = clamp(occ) if name == "sunk" else footed(occ, name, r)
    if name == "closed":
        c, _ = occ.cut(c, bore(occ))
        if mouth:                                              # the bore's edge on the cam's side rounded
            c, _ = occ.cut(c, edge_round(occ, mouth))
        return [c]
    if name == "keyed":                       # one body in the model: the seams are 0.04 wide slits everywhere but at the two screws
        slit = [(3, occ.addBox(10 + a * KEY["w"] - 0.02, SP - 9, -18, 0.04, 9.02, 17.5)) for a in (-1, 1)] + [(3, occ.addBox(10 - KEY["w"], SP - 0.02, -18, 2 * KEY["w"], 0.04, 17.5))]
        slit, _ = occ.cut(slit, [(3, occ.addCylinder(10 + a * KEY["w"], KEY["y"], KEY["z0"], 0, 0, 8.0, 1.77)) for a in (-1, 1)])
        c, _ = occ.cut(c, bore(occ) + slit + (edge_round(occ, mouth) if mouth else []))
        return [c]
    s = M.shape("sunk")
    top, zs, xs = SP - s["thick"], -13.0 + s["dz"], (10 - s["x"], 10 + s["x"])
    c, _ = occ.cut(c, bore(occ) + ([(3, occ.addCylinder(x, SP - 0.5, zs, 0, 4.5, 0, 1.25)) for x in xs] if holes else []))
    cut = bore(occ)
    for x in xs:
        cut += [(3, occ.addCylinder(x, top - 1, zs, 0, s["thick"] + 2, 0, s["hole"])), (3, occ.addCylinder(x, top - 1, zs, 0, 1 + s["seat"] + s["k"], 0, RECESS))]
    cap, _ = occ.cut([(3, occ.addBox(0, top, -17.0, 20, s["thick"], BACK + 17.0))], cut)
    return [c, cap]


def build(gmsh, name="closed", mouth=0.0, r=NOSE):
    occ = gmsh.model.occ
    v = solids(occ, name, holes=False, mouth=mouth, r=r)
    a = axle(occ, gmsh)
    if name != "sunk":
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


def closed_case(load, h, ep, mouth=0.0, name="closed", end=False, rad=NOSE):
    ax = {**fe.cyl([B.PX, B.PY, 0], [0, 0, 1], B.RB, tol=0.04), "body": 0, "box": [[6.5, -11, -17.01], [13.5, -4.6, FLOOR + 0.01]]}
    pin = {"box": [[5, -12, -17.8], [15, -3, B.Z_END - 0.03]], "body": 1}
    r = f"Abs(Sqrt((x-10)^2+(y+7.743)^2)-3.0)"
    sizes = [f"{0.45 * h}+0.4*Max(0,Max({r}-0.3,z+8.4))", f"{0.8 * h}+0.4*Max(0,Max(y+1.5,z+1.5))"]
    return dict(name=f"ACF_{name}_{load}_{'ep' if ep else 'el'}_h{int(100 * h)}{'_end' if end else ''}", geometry={"py": "docs.axle_cap_flush.model:build", "args": {"name": name} | ({"mouth": mouth} if mouth else {}) | ({"r": rad} if rad != NOSE else {}), "cache_tag": "acf8"},
                h=2.4 * h, fields=sizes, curvature=8, contacts=[fe.contact(ax, pin, 0.0, M.K)], high_order_optimize=0, algo3d=1,
                fix=[fe.fix({"box": [[5, -12, B.Z_MID - 0.05], [15, -3, B.Z_MID + 0.05]], "body": 1}, "xyz"),
                     fe.fix({"ball": [*ZHOLD, 0.9], "body": 0, "centroid": True}, "z"), {**fe.stabilize(B.HOLD, "x", body=0), "rect": [[*B.E, 0], [0.0, 0.0, 1.0]]}],
                loads=limb_loads(LOADS[load]) + ([fe.force(ON_FLOOR, [0, 0, END_N[load]]), fe.force(BY_LIMB, [0, 0, -END_N[load]])] if end else []), material=[EP460 if ep else "7075-T6", "steel"], allowable=[460.0, 1300.0], first_inc=0.1)


def spots(X, tets, body, S, q=None):
    """highest von Mises and first principal per region of the clamp (node values), the metal round the held spots left out"""
    n = np.unique(tets[body == 0])
    P, S = X[n], S[n]
    T = S[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    d = T - np.trace(T, axis1=1, axis2=2)[:, None, None] * np.eye(3) / 3
    vm, s1 = np.sqrt(1.5 * (d * d).sum((1, 2))), np.linalg.eigvalsh(T)[:, 2]
    x, y, z = P.T
    r = np.hypot(x - B.PX, y - B.PY)
    away = (np.linalg.norm(P - np.array(B.HOLD), axis=1) > 2) & (np.linalg.norm(P - [19.5, -7.4, -17.0], axis=1) > 2) & (np.linalg.norm(P - ZHOLD, axis=1) > 2)
    foot = (z < -7.4) & (y < -5.5) & (r < 9)
    reg = {"nose and flanks, 0.5 or more off the bore": foot & (r > B.RB + 0.5) & (y < -7.5), "nose, outer skin over the bore": foot & (y < -12.0) & (r > NOSE - 0.1),
           "bore wall, within 0.5": foot & (r <= B.RB + 0.5) & (z < FLOOR - 0.3), "floor of the bore": (z > FLOOR - 0.3) & (z < BACK + 0.01) & (r < 3.1),
           "wall by the bore, z -9 to -2": (z > -9) & (z < -2) & (y < -2.4) & (r > 3.5), "pocket face over the bore": (abs(y + 2.45) < 0.03) & (z < -6) & (z > -12.4) & (x > 4) & (x < 17.4),
           "axle-side wall beyond, z -2 to 12.5": (z >= -2) & (z < 12.5) & (y < -2.4) & (x > 4), "far wall": (y > 2.6) & (z > -12) & (z < 12.5) & (x > 4)}
    # the wall round the bore, apart from where the axle presses on it (its smallest principal stress tells)
    wall = foot & (y < -6.2) & (z < -9.5) & (abs(x - B.PX) < 5.5) & (r < 5)
    s3 = np.linalg.eigvalsh(T)[:, 0]
    reg |= {"wall of the bore, free of the axle (pressed under 50 MPa)": wall & (s3 > -50), "wall 0.3 or more off the bore, tension leading": wall & (r > B.RB + 0.3) & (s1 > -s3),
            "rim of the patch the axle presses, tension leading": wall & (s1 > -s3)}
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
    c = closed_case(q[1], float(q[2]), "el" not in q, next((float(x[5:]) for x in q if x.startswith("round")), 0.0), q[0], "end" in q, next((float(x[4:]) for x in q if x.startswith("nose")), NOSE))
    r = fe.solve(c, where=WHERE, timeout_s=5400, quiet=True)
    f = r.fields()
    save(a, dict(key=r["key"], n_nodes=r["n_nodes"], axle_N=LOADS[q[1]], solve_s=r["solve_s"], warnings=r["warnings"], reactions=r["reactions"], equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"],
                 spots=spots(f["nodes"], f["tets"], f["body"], f["stress"], f.get("peeq") if hasattr(f, "get") else (f["peeq"] if "peeq" in f else None))))


def sunk_case(name, mu, F, h):
    c = M.case(name, mu, F, True, h)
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
    if q[0] in ("closed", "keyed"):
        c = normalise(closed_case(q[1], float(q[2]), "ep" in q, next((float(x[5:]) for x in q if x.startswith("round")), 0.0), q[0], "end" in q, next((float(x[4:]) for x in q if x.startswith("nose")), NOSE)))
        mesh, _ = build_mesh(c, c["h"], [])
        ccx.write_inp(p, mesh, c)
        return p
    s, pre = M.shape(q[0]), float(q[2])
    c = normalise({**sunk_case(q[0], float(q[1]), float(q[3]), float(q[4][1:])), "material": [EP460, "steel", EP460] + [M.STEEL] * 6 if "ep" in q else ["7075-T6", "steel", "7075-T6"] + [M.STEEL] * 6, "first_inc": 0.5})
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


def parts(occ, name):
    """the pieces as they are made, {name: solid}, M's frame; closed and keyed with the bore's edge rounded MOUTH"""
    if name == "closed":
        return {"clamp": solids(occ, name, mouth=MOUTH)[0]}
    if name == "sunk":
        return dict(zip(("clamp", "cap"), solids(occ, name)))
    w, t, L = KEY["w"], KEY["thick"], BACK + BLEND + 17
    whole = footed(occ, name, NOSE)
    holes = lambda: [(3, occ.addCylinder(10 + a * w, KEY["y"], -18, 0, 0, 14, 2.0)) for a in (-1, 1)]  # noqa: E731
    i, _ = occ.cut(occ.intersect(occ.copy(whole), [(3, occ.addBox(10 - w, SP - t - 1, -18, 2 * w, t + 1, L + 2))])[0], bore(occ) + holes() + edge_round(occ, MOUTH))
    c, _ = occ.cut(whole, bore(occ) + holes() + edge_round(occ, MOUTH) + [(3, occ.addBox(10 - w, SP - t - 1, -18, 2 * w, t + 1, L + 2))])
    return {"clamp": c, "insert": i}


def shapes():
    import gmsh
    out = {"label": "geometry", "density_g_mm3": RHO}
    for name in ("closed", "sunk", "keyed"):
        for part in ("clamp", "cap", "insert"):
            gmsh.initialize()
            gmsh.option.setNumber("General.Terminal", 0)
            occ = gmsh.model.occ
            v = parts(occ, name)
            if part in v:
                t = v.pop(part)
                assert len(t) == 1, (name, part, t)
                for q in v.values():
                    occ.remove(q, recursive=True)
                occ.translate(t, 0, -0.1, 0)
                occ.synchronize()
                m = occ.getMass(*t[0])
                out[f"{name} {part}"] = dict(mm3=round(m, 1), grams=round(m * RHO, 2), box=[round(x, 2) for x in occ.getBoundingBox(*t[0])])
                gmsh.write(str(HERE / f"{name}_{part}.step"))
            gmsh.finalize()
    (HERE / "shapes.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


def mesh_only(name, h):
    from tools.fe.case import normalise
    from tools.fe.mesh import build_mesh, faces_or_fail
    c = normalise(closed_case("dry", h, True) if name in ("closed", "keyed") else {**sunk_case(name, 0.1, 4750.0, h), "material": "steel"})
    m, _ = build_mesh(c, c["h"], [])
    if name not in ("closed", "keyed"):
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
        elif a.startswith(("closed", "keyed")):
            run_closed(a)
        else:
            run_sunk(a)
