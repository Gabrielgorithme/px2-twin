"""FRONT-SAFE: the axle cap's two screws in a real joint: cap, clamp, axle and screws are separate bodies that touch, slide and part.

Frame: the clamp's own part frame moved +0.1 in y, as docs/dryfire/clamp_bore/bore.py: axle on (10, -7.743), split face y -7.5, cap y -13.5 to -7.5,
z -17 (mouth, cam side) to -9. Limb loads and the axle's place are bore.py's (loose tilted axle held at the cam's middle).
What is different from bore.py: the cap is loose and held by two screws; the axle may also bear on the clamp's own bore wall at the mouth (bore.py
let each half touch at one end only, which put all of the sideways load on the cap).
- a screw is a plain bar of 2.5 mm (area 4.91, an M3's stress area is 5.03), one metal with the clamp from 0.35 under the split face (thread run-out)
  to its tip, a 90 degree head that pushes on the cap's cone, 8 mm long over all, head rim 5.5 as his CAD's screw;
- the head stops where its cone meets the cap's: his CAD draws it 0.9 deeper, 14 mm3 inside the cap's metal, so the real thread is 2.05 mm, not 2.9;
- preload by shrinking the free shank; the step after it puts the load on.
Labels: geometry from the CAD, loads simulated, friction, preload assumed, results simulated, all metal elastic (the axle's crushing at the bore's
blind end is clamp_bore's subject; elastic metal keeps the cap's screws loaded).

    python -m docs.dryfire.cap_screws.model <shape>:<mu>:<preload N>:<load N>[:one] ...   -> joint.json   (one: LIMBCLAMP-ONE's one-piece clamp,
    clamp_one.step = docs/limbclamp_one/clamp_new.step of its branch, 12-27)
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore import bore as B
from docs.dryfire.gains import cases as G
from docs.dryfire.holder import model as H
from docs.dryfire.holder.run import contact_forces
from docs.fe.crosscheck.fe_bow import clamp_split
from tools import fe
from tools.fe import ccx
from tools.fe.case import normalise, settings
from tools.fe.memgate import wait_for_memory
from tools.fe.mesh import build_mesh, finish

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "joint.json"
XS, SPLIT, K, PRESS = (3.493, 16.507), -7.5, 3.0e5, 0.0005
STEEL = {"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": None}
# rs, rh: screw bar and head rim radius; seat: depth of the head's top under the cap's face; L: length over all; dz: screws moved in z (- = to the mouth);
# cone: 90 degree head; plain: a sunk head sits in one deeper cone; else a flat-seated head hk high; hole: clearance hole radius; zi: how far the cap and its seat go inwards (z of the inner face)
BASE = dict(rs=1.25, rh=2.75, rim=0.4, k=1.65, rn=1.5, seat=0.05, L=8.0, dz=0.0, cone=True, hole=1.55, x=6.507, plain=False, thick=6.0)
# m4: M4 x 10 socket head (7 x 4) standing on a plain cap 6.5 thick, 3.5 mm of thread; the bar has an M4's stress area
SHAPES = {"today": {}, "sunk": dict(seat=0.90), "sunk12": dict(seat=1.20), "c22": dict(seat=0.60, plain=True),
          "m4": dict(rs=1.65, rh=3.5, k=4.0, rn=2.0, seat=-4.0, L=14.0, cone=False, hole=2.15, thick=6.5)}


def shape(name):
    return {**BASE, **SHAPES[name]}


def screw(occ, s, x, z, y0):
    """[head, free shank, thread] of one screw; y0 = the head's top"""
    cyl = lambda y, h, r: (3, occ.addCylinder(x, y, z, 0, h, 0, r))  # noqa: E731
    if s["cone"]:
        head, _ = occ.fuse([cyl(y0, s["rim"], s["rh"])], [(3, occ.addCone(x, y0 + s["rim"], z, 0, s["k"] - s["rim"], 0, s["rh"], s["rn"]))])
    else:
        head = [cyl(y0, s["k"], s["rh"])]
    a, b, c = y0 + s["k"], SPLIT + 0.35, y0 + s["L"]
    return head, [cyl(a, b - a, s["rs"])], [cyl(b, c - b, s["rs"])]


def build(gmsh, name="today", one=False):
    occ = gmsh.model.occ
    s = shape(name)
    TOP = SPLIT - s["thick"]
    part = occ.importShapes(str(HERE / "clamp_one.step" if one else G.step("clamp", "s31")))
    if one:
        clamp = part
    else:
        clamp, _ = occ.fuse(part, [(3, occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8))])
    occ.translate(clamp, 0, 0.1, 0)
    plug = [(3, occ.addCylinder(x, SPLIT, -13.0, 0, 4.2, 0, 1.3)) for x in XS]       # his tapped holes filled, then drawn again where the screws are
    clamp, _ = occ.fuse(clamp, plug)
    zs, xs = -13.0 + s["dz"], (10 - s["x"], 10 + s["x"])
    # axle, as bore.build
    zc = B.Z_END - 0.5
    pin = occ.addCylinder(0, 0, B.Z_MID, 0, 0, B.Z_END - B.Z_MID, B.RP)
    occ.synchronize()
    top = [t for _, t in gmsh.model.getEntitiesInBoundingBox(-3.1, -3.1, B.Z_END - 0.01, 3.1, 3.1, B.Z_END + 0.01, 1)]
    axle = occ.fillet([pin], top, [0.5], removeVolume=True)
    c = B.RB - B.RP + B.PRESS
    occ.rotate(axle, 0, 0, B.Z_MOUTH, -B.D[1], B.D[0], 0, 2 * c / (zc - B.Z_MOUTH))
    occ.translate(axle, B.PX - c * B.D[0], B.PY - c * B.D[1], 0)
    # cap
    cut = [(3, occ.addCylinder(B.PX, B.PY, -17.5, 0, 0, 9.0, B.RB))]
    for x in xs:
        cut.append((3, occ.addCylinder(x, TOP - 1, zs, 0, 8, 0, s["hole"])))
        ys = TOP + s["seat"]                                                          # the head's top
        if s["cone"]:
            r1 = s["rh"] + 0.25 if s["seat"] > 0.4 and not s["plain"] else s["rh"] + s["rim"] + s["seat"]   # sunk: a straight wall 0.25 round the head, then the cone
            y1 = ys + s["rim"] - (r1 - s["rh"])
            cut.append((3, occ.addCone(x, y1, zs, 0, r1 - s["hole"], 0, r1, s["hole"])))
        else:
            r1, y1 = 0, TOP
        if y1 > TOP + 1e-6:
            cut.append((3, occ.addCylinder(x, TOP - 1, zs, 0, y1 - TOP + 1, 0, r1)))
    cap, _ = occ.cut([(3, occ.addBox(0.0, TOP, -17.0, 20.0, SPLIT - TOP, 8.0))], cut)
    occ.translate(cap, 0, PRESS, 0)
    bars, tops = [], []
    for x in xs:
        clamp, _ = occ.cut(clamp, [(3, occ.addCylinder(x, SPLIT - 0.5, zs, 0, 0.85, 0, s["rn"] + 0.05))])
        h, f, t = screw(occ, s, x, zs, TOP + s["seat"] + 2 * PRESS)
        tops += h + f
        bars += t
    clamp, _ = occ.cut(clamp, bars, removeTool=False)
    occ.fragment(clamp, bars + tops)
    occ.synchronize()


def order(mesh):
    """0 clamp, 1 axle, 2 cap, then per screw head, shank, thread"""
    X, lab = mesh.nodes, []
    for b in range(mesh.n_bodies):
        n = X[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        i = 0 if hi[0] < 10 else 1
        lab.append(0 if hi[2] > 5 else 1 if lo[2] < -20 else 2 if hi[0] - lo[0] > 15 else 3 + 3 * i + (2 if hi[1] > SPLIT + 0.4 else 1 if hi[1] > SPLIT else 0))
    assert sorted(lab) == list(range(9)), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]


def case(name, mu, F, one=False, h=1.0):
    s = shape(name)
    TOP = SPLIT - s["thick"]
    zs, xs = -13.0 + s["dz"], (10 - s["x"], 10 + s["x"])
    Re, Rf, n = clamp_split("brace")
    ax = lambda **k: {**fe.cyl([B.PX, B.PY, 0], [0, 0, 1], B.RB, tol=0.04), **k}  # noqa: E731
    pin = {"box": [[5, -12, -17.8], [15, -3, B.Z_END - 0.03]], "body": 1}
    face = {"plane": ["y", SPLIT], "tol": 0.01}
    con = [fe.contact(ax(body=0, box=[[6.5, -7.6, -17.01], [13.5, -4.6, -8.99]]), pin, 0.0, K),
           fe.contact(ax(body=2), pin, 0.0, K),
           fe.contact({**face, "body": 2, "normal": [0, 1, 0]}, {**face, "body": 0, "normal": [0, -1, 0]}, mu, K)]
    ys = TOP + s["seat"]
    for i, x in enumerate(xs):
        r = s["rh"]
        if s["cone"]:
            box = [[x - r - .2, ys + s["rim"] - 0.02, zs - r - .2], [x + r + .2, ys + s["k"] + 0.05, zs + r + .2]]
            on = dict(box=box, centroid=True)
        else:
            box = [[x - r - .1, ys + s["k"] - 0.02, zs - r - .1], [x + r + .1, ys + s["k"] + 0.02, zs + r + .1]]
            on = dict(box=box, centroid=True)
        nrm = [0, 1, 0]
        under = on if s["cone"] else dict(box=[[x - r - 1, ys + s["k"] - 0.02, zs - 4.1], [x + r + 1, ys + s["k"] + 0.02, zs + 4.1]], centroid=True)
        con.append(fe.contact({**on, "normal": nrm, "body": 3 + 3 * i}, {**under, "normal": [0, -1, 0], "body": 2}, mu, K))
    sizes = [f"{0.5 * h}+0.35*Max(0,Max(Sqrt((x-({x}))^2+(z-({zs}))^2)-{s['rh'] + 0.2},y-({SPLIT + 3.0})))" for x in xs]
    sizes += [f"{0.8 * h}+0.4*Max(0,Max(Max(-16.0-y+2,y-({SPLIT + 0.5})),z+8.5))", f"{0.55 * h}+0.4*Max(0,Max(Abs(Sqrt((x-10)^2+(y+7.743)^2)-3.0)-0.2,z+8.6))"]
    lim = 12.5 if one else 14.5
    c = dict(name=f"CT_{name}_{'one' if one else 'now'}_{int(100 * mu):02d}_{int(F)}_h{int(100 * h)}",
             geometry={"py": "docs.dryfire.cap_screws.model:build", "args": {"name": name, "one": one, "shape": s}}, h=2.4 * h, fields=sizes, curvature=8,
             contacts=con, high_order_optimize=0, algo3d=1,
             fix=[fe.fix({"box": [[5, -12, B.Z_MID - 0.05], [15, -3, B.Z_MID + 0.05]], "body": 1}, "xyz"),
                  fe.fix({"ball": [19.5, -7.4, -17.0, 0.9], "body": 0, "centroid": True}, "z"),          # where bore.py stops the clamp along the axle
                  {**fe.stabilize(B.HOLD, "x", body=0), "rect": [[*B.E, 0], [0.0, 0.0, 1.0]]}],
             loads=[fe.force({"box": [[17.4, -2.6, -12.55], [20.1, -2.3, lim + .1]], "normal": [0, 1, 0], "body": 0, "centroid": True}, [0, -Re * F, 0]),
                    fe.force({"box": [[2.9, -2.6, -12.55], [4.6, -2.3, lim + .1]], "normal": [0, 1, 0], "body": 0, "centroid": True}, [0, -Rf * F, 0]),
                    fe.force({"box": [[2.88, -2.5, -15.1], [3.12, 2.7, 14.0]], "normal": [1, 0, 0], "body": 0, "centroid": True}, [-n * F, 0, 0])])
    c["geometry"]["args"].pop("shape")
    c["geometry"]["cache_tag"] = hashlib.sha256(json.dumps(s, sort_keys=True).encode()).hexdigest()[:12]
    return c


def deck(text, shrink, n_contacts):
    for b in (4, 7):
        text = text.replace(f"*MATERIAL, NAME=M{b}\n", f"*MATERIAL, NAME=M{b}\n*EXPANSION, TYPE=ORTHO, ZERO=0\n0,{shrink:.9g},0\n")
    head, step = text.split("*STEP", 1)
    head += "*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL,0\n"
    step = "*STEP" + step
    for w in ("NODE", "EL", "CONTACT"):
        step = step.replace(f"*{w} FILE\n", f"*{w} FILE, FREQUENCY=1000\n")
    step = re.sub(r"(\*NODE PRINT, NSET=\w+), TOTALS=ONLY", r"\1, TOTALS=ONLY, FREQUENCY=1000", step)
    step = step.replace("*END STEP", "".join(f"*CONTACT PRINT, SLAVE=CS{i}, MASTER=CM{i}, FREQUENCY=1000\nCF\n" for i in range(n_contacts)) + "*END STEP")
    i = step.index("*CLOAD\n")
    j = step.index("*", i + 7)
    rows = [r.split(",") for r in step[i + 7:j].strip().splitlines()]
    out = head
    for k, t in ((0.03, "*TEMPERATURE\nNALL,-1\n"), (1.0, "")):
        out += step[:i] + "*CLOAD\n" + "".join(f"{n},{d},{float(v) * k:.9g}\n" for n, d, v in rows) + t + step[j:]
    return out


def frd_steps(path, n):
    from docs.dryfire.holder_share.run import frd_steps as f
    return f(path, n)


def section(X, T, S, x, z, y, r):
    """force and moment of the bar r about its axis over the plane y (what the +y side puts on the -y side)"""
    P = X[T]
    k = (P[..., 1].min(1) < y) & (P[..., 1].max(1) > y)
    T, P = T[k], P[k]
    h = r / 25
    g = np.arange(-r, r, h) + h / 2
    q = np.array([[x + a, y, z + b] for a in g for b in g if math.hypot(a, b) < r])
    done, tau = np.zeros(len(q), bool), np.zeros((len(q), 3))
    for t, p in zip(T, P):
        w = np.c_[q, np.ones(len(q))] @ np.linalg.inv(np.vstack([p.T, np.ones(4)])).T
        m = ~done & (w > -1e-9).all(1)
        if m.any():
            done |= m
            tr = (w[m] @ S[t]).reshape(-1, 3, 3)[:, :, 1] * math.pi * r * r / len(q)
            tau[m] = tr
    from scipy.spatial import cKDTree                          # points between the flat element edges and the round: the nearest point's stress
    tau[~done] = tau[done][cKDTree(q[done]).query(q[~done])[1]]
    return tau.sum(0), np.cross(q - [x, y, z], tau).sum(0), done.mean()


PAIRS = ("axle on clamp", "axle on cap", "cap face", "inner head", "outer head")
CLASS = {"10.9": (940, 1040), "12.9": (1100, 1220)}


def read(d, inp, mesh, s, mu, pre_want, c):
    fr = frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))
    X, T, b = mesh.nodes, mesh.tets[:, :4], mesh.body
    TOP = SPLIT - s["thick"]
    zs, xs = -13.0 + s["dz"], (10 - s["x"], 10 + s["x"])
    y0 = TOP + s["seat"]
    As = {1.25: 5.03, 1.65: 8.78}[s["rs"]]
    ds, d2 = math.sqrt(4 * As / math.pi), {1.25: 2.675, 1.65: 3.545}[s["rs"]]
    p = 0.5 if s["rs"] == 1.25 else 0.7
    cf = contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    out = {}
    for name, f in zip(("tightened", "load"), fr):
        S = f["STRESS"][:, [0, 3, 5, 3, 1, 4, 5, 4, 2]]
        rows = {}
        for i, x in enumerate(xs):
            k = np.isin(b, (4 + 3 * i, 5 + 3 * i))
            a, e = y0 + s["k"], SPLIT + 0.35
            best = None
            for y in np.linspace(a + 0.25, e - 0.05, 6):
                F, M, cov = section(X, T[k], S, x, zs, y, s["rs"])
                N, V, Mb = F[1], math.hypot(F[0], F[2]), math.hypot(M[0], M[2])
                ax, be, sh = N / As, Mb / (math.pi * ds**3 / 32), V / As
                tw = pre_want * (p / 2 / math.pi + 0.58 * d2 * mu) / (math.pi * ds**3 / 16)
                # half of the tightening twist stays in the screw (VDI 2230)
                q = dict(y=round(y, 2), pull_N=round(N), side_N=round(V), bend_Nmm=round(Mb), pull_MPa=round(ax), bend_MPa=round(be), vm_pull_MPa=round(math.sqrt(ax**2 + 3 * (sh + tw / 2) ** 2)),
                         vm_MPa=round(math.sqrt((ax + be) ** 2 + 3 * (sh + tw / 2) ** 2)), cover=round(cov, 2))
                if best is None or q["vm_MPa"] > best["vm_MPa"]:
                    best = q
            best["u"] = {c: round(best["vm_MPa"] / v[0], 2) for c, v in CLASS.items()}
            rows["inner" if x < 10 else "outer"] = best
        U = f["DISP"]
        vm, nd = ccx.von_mises(f["STRESS"]), np.unique(T[b == 0])
        far = min(-4.5, TOP + s["seat"] + s["L"] - 0.6)
        behind = nd[(X[nd, 1] > far) & (np.min([np.hypot(X[nd, 0] - x, X[nd, 2] - zs) for x in xs], 0) < 4.0) & (X[nd, 0] > 0.6) & (X[nd, 0] < 19.4)]
        j = behind[np.argmax(vm[behind])]
        rows["clamp_behind_screws"] = dict(vm_MPa=round(float(vm[j])), at=X[j].round(1).tolist())                # wall between the holes and the limb slot
        for n, bod in (("cap", 2), ("clamp", 0)):
            nd = np.unique(T[b == bod])
            vm = ccx.von_mises(f["STRESS"])
            m = nd[(X[nd, 2] < -8.8) & (X[nd, 1] < SPLIT + 4.5)]
            j = m[np.argmax(vm[m])]
            rows[n + "_peak"] = dict(vm_MPa=round(float(vm[j])), at=X[j].round(1).tolist())
        fc = np.unique(T[b == 2])
        fc = fc[np.abs(X[fc, 1] - SPLIT) < 0.01]
        cl = np.unique(T[b == 0])
        cl = cl[np.abs(X[cl, 1] - SPLIT) < 0.01]
        P = lambda n: np.c_[np.ones(len(n)), X[n, 0] - 10, X[n, 2] + 13]  # noqa: E731
        m = np.linalg.lstsq(P(fc), U[fc], rcond=None)[0] - np.linalg.lstsq(P(cl), U[cl], rcond=None)[0]   # cap's face against the clamp's, each as a plane
        rows["cap_slides_um"] = [round(1000 * float(v), 1) for v in m[0][[0, 2]]]
        rows["cap_leans_mrad"] = [round(1000 * float(v), 2) for v in (m[2, 1], m[1, 1])]                  # about x (mouth against inner end), about z
        k = 1 if name == "tightened" else 2
        if (k, 0) in cf:                                                    # the solver's own total of each contact pair, on its slave face
            rows["contact_N"] = {n: [round(float(v)) for v in cf[k, i][:3]] for i, n in enumerate(PAIRS)}
        out[name] = rows
    return out


def run(arg, where="local"):
    q = arg.split(":")
    name, mu, pre, F = q[0], float(q[1]), float(q[2]), float(q[3])
    one, h = "one" in q, next((float(v[1:]) for v in q[4:] if v[0] == "h"), 1.0)
    s = shape(name)
    TOP = SPLIT - s["thick"]
    c = normalise({**case(name, mu, F, one, h), "material": ["7075-T6", "steel", "7075-T6"] + [STEEL] * 6, "first_inc": 0.5})
    mesh, _ = build_mesh(c, c["h"], [])
    order(mesh)
    ns = H.straighten(mesh)
    free = (SPLIT + 0.35) - (TOP + s["seat"] + s["k"])
    A, Ls = math.pi * s["rs"] ** 2, free + 1.2
    shrink = pre / free * (Ls / (A * 210000) + CAL[s["rs"]])                        # screw stretch plus the squeezed cap
    tmp = ROOT / "scratch" / "cap_screws"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"{c['name']}.inp"
    ccx.write_inp(p, mesh, c)
    text = deck(p.read_text(encoding="ascii"), shrink, len(c["contacts"]))
    key = hashlib.sha256(text.encode()).hexdigest()[:16]
    d = settings()["cache"] / f"CS_{key}"
    d.mkdir(exist_ok=True)
    inp = d / f"{c['name']}.inp"
    np.savez_compressed(d / "mesh.npz", nodes=mesh.nodes, tets=mesh.tets, body=mesh.body)
    print(arg, key, len(mesh.nodes), "nodes, straightened", ns, flush=True)
    if not inp.with_suffix(".frd").exists():
        inp.write_text(text, encoding="ascii", newline="\n")
        print("gate", wait_for_memory(2.0, hold_s=10), flush=True)
        print(arg, ccx.run_ccx(inp, where, 3600, hint=dict(n_nodes=len(mesh.nodes), nonlinear=True, expect_s=240)), flush=True)
    r = dict(key=f"CS_{key}", label="simulated", nodes=len(mesh.nodes), mesh_factor=h, friction=mu, preload_asked_N=pre, axle_N=F, clamp="one-piece" if one else "today", shape=s, **read(d, inp, mesh, s, mu, pre, c))
    o = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    o[arg] = r
    OUT.write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", arg, json.dumps({k: r[k] for k in ("tightened", "load")}, default=float), flush=True)


def reread(arg, folder):
    q = arg.split(":")
    h = next((float(v[1:]) for v in q[4:] if v[0] == "h"), 1.0)
    c = normalise({**case(q[0], float(q[1]), float(q[3]), "one" in q, h), "material": "steel"})
    d = settings()["cache"] / folder
    z = np.load(d / "mesh.npz")
    mesh = finish(z["nodes"], z["tets"], z["body"])
    print(arg, json.dumps(read(d, d / f"{c['name']}.inp", mesh, shape(q[0]), float(q[1]), float(q[2]), c), default=float))


CAL = {1.25: 5.6e-6, 1.65: 4.57e-6}     # mm per N: give of the head, the cap's metal and the thread, set from the first solve of each size

if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a.startswith("read="):                                       # read=<shape:mu:preload:load...>@<cache folder>: numbers again from a finished solve
            reread(*a[5:].split("@"))
        elif a.startswith("mesh="):
            name, *o = a[5:].split(":")
            c = normalise({**case(name, 0.1, 4750.0, "one" in o), "material": "steel"})
            m, _ = build_mesh(c, c["h"], [])
            order(m)
            print(name, len(m.nodes), "straight", H.straighten(m))
            for b in range(9):
                n = m.nodes[np.unique(m.tets[m.body == b])]
                print(b, len(n), n.min(0).round(3), n.max(0).round(3))
            from tools.fe.mesh import faces_or_fail
            for i, q in enumerate(c["contacts"]):
                print("contact", i, *(round(float(m.bf_area[faces_or_fail(m, q[w], w)].sum()), 2) for w in ("slave", "master")))
            for q in c["loads"]:
                print("load", round(float(m.bf_area[faces_or_fail(m, q["on"], "l")].sum()), 2), q["force"])
        else:
            run(a.removeprefix("w@"), "winder" if a.startswith("w@") else "local")
