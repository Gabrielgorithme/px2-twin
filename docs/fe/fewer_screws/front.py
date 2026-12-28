"""FEWER-SCREWS: the front limb holder on the riser's edge in a real joint: contact, friction, tightened screws, the cushions' push.

    python -m docs.fe.fewer_screws.front <shape>:<sides>:<preload N>:<el|ep><rubber E>:<mesh> ...     -> front_results.json
shape  a key of SHAPES (today = his CAD; the others are proposals)
sides  both | one (one cushion pushes, the other is missing)
el|ep  elastic metal | yielding metal, and then the push is let off and put on again
mesh   a | b | c (b: elements 1.5 times smaller, c: 1.35 times larger, for the half model)
Frame: the holder's own part axes: x across the riser (the cushions at +-17.5), y along the limb, z inwards from the holder's outer face
(z 0), riser seat at z 2.5. Quarter model (x, y >= 0) with both cushions, half model (y >= 0) with one; numbers printed are for whole parts. A proposal grows outwards, to z < 0.
- holder: drawn here from his CAD's sizes; check() compares it with the STEP of the 25 December export (his file still has that record's hash);
- riser: a block with his section there (13.2 wide, 5 deep, then the 5 mm web), 7075, held at the bottom;
- screw: a bar of the M4's stress area, one metal with the riser from 0.35 under the seat; head 6.6 across where it bears (a real M4's washer face);
- preload by shrinking the free shank, measured afterwards as the force under the head;
- the cushion is his part (hole closed as in the CAD since 28 December), glued to the arm, rubber E 26 (medium) or 52 MPa (hardest), nu 0.45;
  the limb is a stiff plate that comes 0.87 mm (bow at rest), then 1.10 mm (worst of full draw, shot, dry fire) into the cushion's drawn shape:
  docs/cad/FRONT-SAFE/cushion_gap.json, limb face at n 2.87 and 3.10 against the cushion's flat at n 2.00. So the push is a result: a holder
  that bends away takes less. The real cushion is about twice as stiff as the strip model behind those gaps, so E 26 here is its "50 MPa"
  and E 52 its "100 MPa" (compare stiff_N, the push on a holder that doesn't give);
Labels: geometry from the CAD; limb's place simulated, cushion stiffness assumed; friction 0.15, preload, yield curves assumed; results simulated.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder.run import contact_forces
from tools import fe
from tools.fe import ccx
from tools.fe.case import normalise, settings
from tools.fe.mesh import build_mesh, faces_or_fail

HERE = Path(__file__).resolve().parent
OUT = HERE / "front_results.json"
STEP = Path("C:/PX2work/scratch/ahead/BENCH-FRONT/solids/FrontLimbHolder.step")
SEAT, RUN, P, K, MU = 2.5, 0.35, 0.0005, 2.0e5, 0.15
AS, RS, RH, HK, RHOLE = 8.78, math.sqrt(8.78 / math.pi), 3.3, 4.0, 2.05
REST, FULL = 0.87, 1.10                                       # mm the limb stands inside the cushion's drawn shape
CUSHION = STEP.with_name("LimbCushion.step")
# dm / da: metal added outside in the middle (|x| < 10) / everywhere; dc: arms taken back inside by this, the cushion that much taller; rc: round in the two inner corners; rs: round where the thick middle starts
BASE = dict(dm=0.0, da=0.0, dc=0.0, rc=0.0, rs=1.5, ys=(4.0,), mat="6061", L=8.0)
SHAPES = {
    "today": {},
    "today_r": dict(rc=0.5),
    "flat1_two": dict(da=1.0, rc=0.5, mat="7075", L=8.0),
    "flat2_two": dict(da=2.0, rc=0.5, mat="7075", L=10.0),
    "mid2_two": dict(dm=2.0, rc=0.5, mat="7075", L=10.0),
    "mid2_one": dict(dm=2.0, rc=0.5, ys=(0.0,), mat="7075", L=10.0),
    "pock2_two": dict(da=2.0, dc=2.0, rc=0.5, mat="7075", L=10.0),
    "pock3_two": dict(da=2.0, dc=2.3, rc=0.5, mat="7075", L=10.0),
    "flat2_one": dict(da=2.0, rc=0.5, ys=(0.0,), mat="7075", L=10.0),
}
MATS = {"6061": M.AL6061, "7075": M.AL7075}
FAT = {"6061": 264.0, "7075": 338.0}
MESH = {"a": 1.0, "b": 1 / 1.5, "c": 1.35}


def shape(n):
    return {**BASE, **SHAPES[n]}


def top(s):
    return -(s["dm"] + s["da"])                                # z of the face under the heads


def holder(o, gmsh, s, half=True, x0=-40):
    bx = lambda x0, x1, z0, z1: (3, o.addBox(x0, -8.5, z0, x1 - x0, 17.0, z1 - z0))  # noqa: E731
    o.synchronize()
    body = [bx(-25, 25, -s["da"], 3.0 - s["dc"]), bx(-9.8, 9.8, -s["da"], 4.0)]
    h, _ = o.fuse(body[:1], body[1:])
    if s["dm"]:
        r = s["rs"]
        h, _ = o.fuse(h, [bx(-10, 10, top(s), 0.5)] + [bx(a, a + r, -s["da"] - r, -s["da"] + 0.2) for a in (-10 - r, 10)])
        h, _ = o.cut(h, [(3, o.addCylinder(x, -9, -s["da"] - r, 0, 18, 0, r)) for x in (-10 - r, 10 + r)])
    cut = [bx(-6.65, 6.65, SEAT, 5)]
    h, _ = o.cut(h, cut)
    if s["rc"]:                                                 # rounds in the four inner corners
        r = s["rc"]
        add = []
        for sg in (1, -1):
            for xw, d, zf in ((6.65, -1, SEAT), (9.8, 1, 3.0 - s["dc"])):      # wall at xw, open side d, floor zf
                xc = sg * (xw + d * r)
                b = o.addBox(min(sg * xw, xc), -8.5, zf - 0.2, r, 17.0, r + 0.2)
                a, _ = o.cut([(3, b)], [(3, o.addCylinder(xc, -9, zf + r, 0, 18, 0, r))])
                add += a
        h, _ = o.fuse(h, add)
    o.synchronize()
    big = (3, o.addBox(-25, -8.5, -9, 50, 17, 14))
    o.synchronize()
    ed = [c for _, c in gmsh.model.getBoundary(gmsh.model.getBoundary([big], oriented=False), combined=False, oriented=False)
          if (lambda b: abs(b[5] - b[2]) > 13 and abs(b[3] - b[0]) < 1e-3)(gmsh.model.getBoundingBox(1, c))]
    big = o.fillet([big[1]], sorted(set(ed)), [6.0])
    h, _ = o.intersect(h, big)
    holes = [(3, o.addCylinder(0, sg * y, -9, 0, 0, 20, RHOLE)) for y in s["ys"] for sg in ((1, -1) if y else (1,))]
    holes += [(3, o.addCylinder(sg * 18.0, 0, -9, 0, 0, 20, 1.55)) for sg in (1, -1)]
    h, _ = o.cut(h, holes)
    return o.intersect(h, [(3, o.addBox(x0, 0, -20, 40 - x0, 20, 40))])[0] if half else h


def build(gmsh, name, sides="one"):
    o = gmsh.model.occ
    s, x0 = shape(name), 0 if sides == "both" else -40
    part = lambda: [(3, o.addBox(x0, 0, -20, 40 - x0, 20, 60))]  # noqa: E731
    h = holder(o, gmsh, s, x0=x0)
    r, _ = o.fuse([(3, o.addBox(-6.6, 0, SEAT, 13.2, 8.6, 5.0))], [(3, o.addBox(-2.5, 0, SEAT + 4, 5.0, 8.6, 9.0))])
    if s["rc"]:                                                 # the riser's two edges broken so that they clear the holder's rounds
        c = s["rc"] + 0.1
        for sg in (1, -1):
            p = [o.addPoint(sg * 6.7, -1, SEAT - 0.1), o.addPoint(sg * (6.6 - c - 0.1), -1, SEAT - 0.1), o.addPoint(sg * 6.7, -1, SEAT + c + 0.1)]
            w = o.addPlaneSurface([o.addCurveLoop([o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)])])
            r, _ = o.cut(r, [v for v in o.extrude([(2, w)], 0, 12, 0) if v[0] == 3])
    o.translate(h, 0, 0, P)                                     # drawn 0.5 um into each other: contact from the first iteration
    r, _ = o.intersect(r, part())
    zt = top(s) + 2 * P
    allbars, thr = [], []
    for y in s["ys"]:
        cyl = lambda z0, z1, rr: (3, o.addCylinder(0, y, z0, 0, 0, z1 - z0, rr))  # noqa: E731, B023
        parts = [cyl(zt - HK, zt, RH), cyl(zt, SEAT + RUN, RS), cyl(SEAT + RUN, top(s) + s["L"], RS)]
        r, _ = o.cut(r, [cyl(SEAT - 1, SEAT + RUN, RS + 0.35)])
        parts = [o.intersect([p], part())[0][0] for p in parts]
        allbars += parts[:2]
        thr += parts[2:]
    r, _ = o.cut(r, thr, removeTool=False)
    o.fragment(r, thr + allbars)
    q = o.importShapes(str(CUSHION))
    q, _ = o.fuse(q, [(3, o.addCylinder(-0.5, 0, 0, 0, 0, 7.4, 1.25))])
    o.affineTransform(q, [-1, 0, 0, 17.5, 0, 1, 0, 0, 0, 0, 1, 3.0 + P])
    if s["dc"]:                                                 # the taller cushion: the same one on a base 15 x 17 that much higher
        low = o.copy(q)
        o.translate(low, 0, 0, -s["dc"])
        q, _ = o.fuse(q, low)
    q, _ = o.intersect(q, part())
    if s["rc"]:
        q, _ = o.cut(q, h, removeTool=False)                    # the cushion's edge makes room for the round
    o.fragment(h, q)
    o.addBox(8.5, 0, 10.5 + P / 2, 18.0, 9.5, 2.0)
    o.synchronize()


def relabel(mesh, s):
    """0 holder, 1 riser, then head, shank, thread of the screw"""
    lab = []
    for b in range(mesh.n_bodies):
        n = mesh.nodes[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        lab.append(6 if lo[2] > 10 else 5 if lo[0] > 8 else 0 if hi[0] > 20 else 1 if hi[2] > 14 else 2 if lo[2] < top(s) - 1 else 3 if hi[2] < SEAT + RUN + 0.01 else 4)
    assert sorted(lab) == list(range(7)), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]


def case(name, sides, mesh):
    s, m = shape(name), MESH[mesh]
    y0, zt = s["ys"][0], top(s)
    pl = lambda z, b, up, **k: {"plane": ["z", z], "tol": 0.004, "body": b, "normal": [0, 0, up], **k}  # noqa: E731
    con = [fe.contact(pl(SEAT, 0, 1), pl(SEAT, 1, -1), MU, K),
           fe.contact(pl(zt, 2, 1), pl(zt, 0, -1, centroid=True, box=[[-4.2, y0 - 4.2, zt - .1], [4.2, y0 + 4.2, zt + .1]]), MU, K)]
    f = [f"{1.15 * m}+0.35*Max(0,Max(Abs(x)-10.5,z-3.1))",
         f"{0.8 * m}+0.35*Max(0,Max(Abs(Sqrt(x^2+(y-{y0})^2)-3.6)-0.7,z-1.2))"]
    rc = 0.32 if s["rc"] else 0.3
    for x, z in ((6.65, SEAT), (9.8, 3.0 - s["dc"])):
        f.append(f"{rc * m * (1 if x < 9 else 1.2)}+0.4*Max(0,Sqrt((Abs(x)-{x})^2+(z-{z})^2)-0.7)")
    con.append(fe.contact({"box": [[9, -.1, 7.0], [26, 9, 10.6]], "body": 5, "normal": [0, 0, 1], "centroid": True}, {"plane": ["z", 10.5 + P / 2], "tol": 0.004, "body": 6}, 0.3, 2.0e3))
    f.append(f"{1.5 * m}+0.35*Max(0,3-z)")
    return dict(name=f"FS_{name}_{sides}_{mesh}", geometry={"py": "docs.fe.fewer_screws.front:build", "args": {"name": name, "sides": sides}}, h=2.6 * m, fields=f, curvature=10,
                high_order_optimize=0, contacts=con, first_inc=0.5,
                fix=[fe.fix(fe.plane("y", 0.0), "y")] + ([fe.fix(fe.plane("x", 0.0), "x")] if sides == "both" else []) + [
                    fe.fix({**fe.plane("z", SEAT + 13.0), "box": [[-3, -.1, 15], [3, 9, 16]]}, "xyz"), fe.fix({"box": [[8, -.1, 10.4], [27, 10, 13]], "body": 6}, "xy"),
                    fe.fix({"box": [[8, -.1, 10.4], [27, 10, 13]], "body": 6}, "z", value=-1.0)])


def deck(text, shrink, n_contacts, steps):
    """One-step deck -> tightening (the free shank shrinks), then the limb plate at each place in `steps`."""
    text = text.replace("*MATERIAL, NAME=M3\n", f"*MATERIAL, NAME=M3\n*EXPANSION, TYPE=ORTHO, ZERO=0\n0,0,{shrink:.9g}\n")
    head, step = text.split("*STEP", 1)
    head += "*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL,0\n"
    step = "*STEP" + step
    for w in ("NODE", "EL", "CONTACT"):
        step = step.replace(f"*{w} FILE\n", f"*{w} FILE, FREQUENCY=1000\n")
    step = re.sub(r"(\*NODE PRINT, NSET=\w+), TOTALS=ONLY", r"\1, TOTALS=ONLY, FREQUENCY=1000", step)
    step = step.replace("*END STEP", "".join(f"*CONTACT PRINT, SLAVE=CS{i}, MASTER=CM{i}, FREQUENCY=1000\nCF\n" for i in range(n_contacts)) + "*END STEP")
    assert step.count(",3,3,-1\n") == 1, step[:600]
    t = "*TEMPERATURE\nNALL,-1\n"
    out = head + step.replace(",3,3,-1\n", ",3,3,0\n").replace("*NODE FILE", t + "*NODE FILE", 1)
    return out + "".join(step.replace(",3,3,-1\n", f",3,3,{-f:.6g}\n") for f in steps)


def run(arg, where="winder"):
    name, sides, pre, kind, mesh = arg.split(":")
    s, pre = shape(name), float(pre)
    met = MATS[s["mat"]]
    el = {k: v for k, v in met.items() if k != "plastic"}
    kind, rub = kind[:2], float(kind[2:])
    c = normalise({**case(name, sides, mesh), "material": [met if kind == "ep" else el, {k: v for k, v in M.AL7075.items() if k != "plastic"}] + [M.STEEL] * 3 + [dict(name="rubber", E=rub, nu=0.45, Sy=None), M.STEEL]})
    msh, _ = build_mesh(c, c["h"], [])
    relabel(msh, s)
    M.straighten(msh)
    free = SEAT + RUN - top(s)
    shrink = pre / free * ((free + 1.0) / (AS * 210000) + 3.9e-6)
    steps = [REST, FULL] if kind == "el" else [REST, FULL, 0.02, FULL]
    tmp = M.ROOT / "scratch/fs"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"{c['name']}_{kind}_{int(rub)}_{int(pre)}.inp"
    ccx.write_inp(p, msh, c)
    text = deck(p.read_text(encoding="ascii"), shrink, len(c["contacts"]), steps)
    key = hashlib.sha256(text.encode()).hexdigest()[:16]
    d = settings()["cache"] / f"FS_{key}"
    d.mkdir(exist_ok=True)
    inp = d / p.name
    np.savez_compressed(d / "mesh.npz", nodes=msh.nodes, tets=msh.tets, body=msh.body)
    print(arg, d.name, len(msh.nodes), "nodes", flush=True)
    if not inp.with_suffix(".frd").exists():
        inp.write_text(text, encoding="ascii", newline="\n")
        q = ccx.run_ccx(inp, where, 5400, hint=dict(n_nodes=len(msh.nodes), nonlinear=True, expect_s=round(1.6 * len(steps) * (len(msh.nodes) / 1000) ** 1.5), peak_gb=round(4e-5 * len(msh.nodes), 1)))
        print(arg, q, flush=True)
    row = dict(key=d.name, label="simulated", nodes=len(msh.nodes), **read(d, inp, msh, s, steps, kind, sides))
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    old[arg] = row
    OUT.write_text(json.dumps(old, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", arg, json.dumps(row, default=float), flush=True)


def read(d, inp, mesh, s, steps, kind, sides):
    X, T, b = mesh.nodes, mesh.tets, mesh.body
    cf = contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    fr = frd_steps(inp.with_suffix(".frd"), len(X))
    ids = np.unique(T[b == 0])
    sy = MATS[s["mat"]]["Sy"]
    zt, y0 = top(s), s["ys"][0]
    rr = np.hypot(X[:, 0], X[:, 1] - y0)
    ax = np.abs(X[:, 0])
    corner = np.minimum(np.hypot(ax - 6.65, X[:, 2] - SEAT), np.hypot(ax - 9.8, X[:, 2] - 3.0 + s["dc"]))
    zones = {"beside the head, outer face": (rr > RH + 0.3) & (X[:, 2] < zt + 0.05) & (ax < 9.5),
             "hole wall": (rr < RHOLE + 0.02),
             "seat corner": (np.hypot(ax - 6.65, X[:, 2] - SEAT) < 0.9),
             "arm corner": (np.hypot(ax - 9.8, X[:, 2] - 3.0 + s["dc"]) < 0.9),
             "0.5 mm or more from corners and contact": (corner > 0.5) & (rr > RH + 0.5) & ~((np.abs(X[:, 2] - SEAT) < 0.02) & (ax < 6.62))}
    out = dict(material=s["mat"], yield_MPa=sy, steps=[])
    mult = (2 if y0 == 0 else 1) * (2 if sides == "both" else 1)     # a screw on a cut plane is half a screw
    for k, (f, st) in enumerate(zip([0.0] + steps, fr)):
        S = st["STRESS"]
        vm = ccx.von_mises(S)
        q = dict(limb_mm=f, push_N=round(2 * abs(cf[k + 1, 2][2])) if (k + 1, 2) in cf else 0, zones={})
        for n, m in zones.items():
            j = ids[m[ids]]
            i = j[np.argmax(vm[j])]
            q["zones"][n] = dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i] / sy), 3), at=X[i].round(2).tolist())
            if kind == "ep":
                pe = st["PE" if "PE" in st else "PEEQ"][:, 0]
                i = j[np.argmax(pe[j])]
                q["zones"][n] |= dict(strain_pct=round(100 * float(pe[i]), 3), strain_at=X[i].round(2).tolist())
        head, seat = cf.get((k + 1, 1)), cf.get((k + 1, 0))
        if head is not None:
            Fz = mult * head[2]
            My = mult * (head[4] - zt * head[0])                   # about the y direction at the head's face, x arm of the axial force
            V = mult * head[0]
            q["screw"] = dict(pull_N=round(abs(Fz)), side_N=round(V), bend_Nmm=0 if sides == "both" else round(float(abs(My))), clamp_under_holder_N=round(mult * abs(seat[2])))
        U = st["DISP"]
        tip = ids[(X[ids, 0] > 24.9)]
        edge = ids[(np.abs(X[ids, 2] - SEAT) < 0.02) & (np.abs(X[ids, 0] - 6.3) < 0.36)]
        q["arm_tip_moves_mm"] = round(float(-U[tip, 2].mean()), 4)
        q["edge_lifts_mm"] = round(float(-U[edge, 2].mean()), 4)
        out["steps"].append(q)
    return out


def check():
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        o = gmsh.model.occ
        mine = holder(o, gmsh, shape("today"), half=False)
        his = o.importShapes(str(STEP))
        v = [o.getMass(*x[0]) for x in (mine, his)]
        common, _ = o.intersect(mine, his)
        w = sum(o.getMass(*q) for q in common)
        print("volume mine, his, common:", [round(q, 3) for q in (*v, w)])
        assert max(v) - w < 0.5
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "check":
            check()
        elif a.startswith("mesh="):
            n, sd, me = a[5:].split(":")
            c = normalise({**case(n, sd, me), "material": "steel"})
            m, _ = build_mesh(c, c["h"], [])
            relabel(m, shape(n))
            print(n, len(m.nodes), "straight", M.straighten(m))
            for i, q in enumerate(c["contacts"]):
                print("contact", i, *(round(float(m.bf_area[faces_or_fail(m, q[w], w)].sum()), 2) for w in ("slave", "master")))
        else:
            run(a.removeprefix("l@"), "local" if a.startswith("l@") else "winder")
