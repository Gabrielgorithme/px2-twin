"""RISER-FLAT: the rear limb holder on the riser, three ways, in one model, so old and new compare like for like.

**Only `pin` has a result (rear.json). No shoulder case has settled (12-27).**

    python -m docs.riser_flat.rear <kind>:<load>:<preload kN>:<mesh> ...      -> rear.json
kind  pin     today's CAD (HOLDER-PINHOLE): 10 mm pin glued in the riser, two M4 in the riser's thread
      tooth   a block on the holder against a shoulder in the riser instead of the pin; two M4 in the riser's thread stay, the front one 5.5 mm further back
      slots   the same shoulder; two M4 through slots open to one flat side, nuts and 8 mm washers in the rear window
      prop    the milling review's own notch (scratch/mill_all/frame/design/build2.py) with those slots: for comparison
load  dry (3920 N on the two limb ends) | shot (1608 N, 154 gr, E 40), then let off to 2 %
mesh  s | t | c | d  (0.7, 0.45, 0.6, 0.4 mm at the judged rounds; s and t are coarse elsewhere, for the short queue)
Half model cut on the riser's mid plane z 0. "holes": the slots as plain 4.3 holes, so more metal than a slot leaves: the best case for the shoulder. "slots" cuts the bar right through in this half model and never settled: not a result; a true slot needs the whole width.
Frame: limb root axes, x = s (forward along the edge), y = n (out of the edge), z = B z - 23.4 (docs/dryfire/holder/model.py). Riser kept from n -40 out and held there.
Forces printed are for the whole holder and whole screws. Loads simulated; friction 0.1 (0.05 under the heads), preload, yield curves assumed; results simulated."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from tools import fe
from tools.fe import ccx
from tools.fe.case import normalise, settings
from tools.fe.mesh import build_mesh

HERE = Path(__file__).resolve().parent
OUT = HERE / "rear.json"
HOLDER = M.ROOT / "docs/cad/HOLDER-PINHOLE/RearLimbHolder_new.step"
PIN_S, PIN_R, PLAY, P = -44.5, 5.0, 0.0045, M.PRESS
SEAT, JOINT, CUT, WIN = 7.5, 4.0, -40.0, -3.5
KIND = {
    "pin": dict(screws=(-31.5, -54.5), nut=False, wall=None),
    "tooth": dict(screws=(-37.0, -54.5), nut=False, wall=dict(s=-28.0, floor=-1.0, r=2.0, w=5.4, thick=4.8, end=-0.4)),
    "slots": dict(screws=(-36.2, -45.0), nut=True, wall=dict(s=-28.0, floor=-1.0, r=2.0, w=5.4, thick=4.8, end=-0.4)),
    "holes": dict(screws=(-36.2, -45.0), nut=True, wall=dict(s=-28.0, floor=-1.0, r=2.0, w=5.4, thick=4.8, end=-0.4)),
    "prop": dict(screws=(-36.0, -44.8), nut=True, wall=dict(s=-30.1, floor=-0.7, r=2.1, w=5.2, thick=5.0, end=1.1)),
}
MESH = {"q": dict(fine=0.75, near=3.7, h=9.0, curv=3, g=0.6), "s": dict(fine=0.7, near=2.8, h=6.0, curv=3), "t": dict(fine=0.45, near=2.8, h=6.0, curv=3), "c": dict(fine=0.6, near=1.9, h=4.0), "d": dict(fine=0.4, near=1.3, h=3.5)}
ALPHA = {False: 0.00275 / 2.69, True: 0.00163 / 2.69}          # shrink of the free shank per kN of pull, threaded or with a nut


def box(o, x0, x1, y0, y1, z0=0.0, z1=7.5):
    return (3, o.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0))


def ycyl(o, x, y0, y1, r):
    return (3, o.addCylinder(x, y0, 0, 0, y1 - y0, 0, r))


def half(o, vols):
    return o.intersect(vols, [(3, o.addBox(-80, -60, 0, 160, 120, 60))])[0]


def zcyl(o, x, y, r, z0=-1.0, z1=8.5):
    return (3, o.addCylinder(x, y, z0, 0, 0, z1 - z0, r))


def riser(o, kind):
    k = KIND[kind]
    r = o.importShapes(str(M.RISER))
    M.to_local(o, r)
    r, _ = o.intersect(r, [(3, o.addBox(-80, CUT, 0, 160, 80, 60))])
    r = sorted(r, key=lambda v: -o.getMass(*v))
    o.remove(r[1:], recursive=True)
    r = r[:1]
    win, _ = o.fuse([zcyl(o, -31.7, -6.5, 3.0)], [box(o, -46, -31.7, -9, WIN, -1, 9)])
    plug, _ = o.fuse([ycyl(o, -54.5, -4.6, JOINT + 0.5, 1.75)], [ycyl(o, x, -4.4, JOINT + 0.5, 1.75) for x in (-31.5, -43.0)])
    plug, _ = o.cut(half(o, plug), win)
    r, _ = o.fuse(r, plug)
    cut = [box(o, -60, -27.9, JOINT - 0.0005, JOINT + 2, -1, 9)]                      # one clean seat face (his plane lies 1.6 um out in these axes)
    w = k["wall"]
    if w:
        s, q, f, e = w["s"], w["r"], w["floor"], w["s"] + w["w"]
        cut += [box(o, s, e, f + q, 6, -1, 9), box(o, s + q, e - q, f, 6, -1, 9), zcyl(o, s + q, f + q, q), zcyl(o, e - q, f + q, q)]
        edge, _ = o.cut([box(o, s - 1.0, s + 0.1, JOINT - 1.0, JOINT + 1, -1, 9)], [zcyl(o, s - 1.0, JOINT - 1.0, 1.0, -2, 10)])          # R1 on the shoulder's top edge
        cut += edge
    if k["nut"]:
        for x in k["screws"]:
            cut += [ycyl(o, x, WIN - 1, JOINT + 1, 2.15)] if kind == "holes" else [box(o, x - 2.15, x + 2.15, WIN - 1, JOINT + 1, -1, 9)]
    if kind == "pin":
        cut += [ycyl(o, PIN_S + PLAY, WIN - 1, JOINT + 1, PIN_R)]
    if cut:
        r, _ = o.cut(r, cut)
    r = sorted(r, key=lambda v: -o.getMass(*v))
    o.remove(r[1:], recursive=True)
    return r[:1]


def holder(o, kind):
    k = KIND[kind]
    h = o.importShapes(str(HOLDER))
    o.affineTransform(h, [-1, 0, 0, -28.0, 0, 1, 0, 4.0, 0, 0, -1, 0])
    h = half(o, h)
    if kind == "pin":
        h, _ = o.cut(h, [ycyl(o, PIN_S, 3, 10, PIN_R + PLAY)])
    else:
        w = k["wall"]
        s, q, tip = w["s"], w["r"], w["s"] + w["thick"]
        fill = [ycyl(o, PIN_S, JOINT, 8.5, PIN_R + 0.2)]
        if k["nut"]:
            fill += [ycyl(o, x, JOINT, SEAT + 0.5, 2.4) for x in (-31.5, -54.5)] + [ycyl(o, x, SEAT - 0.01, 8.5, 3.9) for x in (-54.5,)] + [box(o, -35.6, -27.5, JOINT, 8.5, -1, 5.0)]
        body = [box(o, s - 2.0, tip, JOINT, 8.5, -1, 6.4), box(o, s, tip, max(w["floor"] + q, w["end"] + 0.4), JOINT + 1, -1, 6.4)]
        rr = min(1.4, q - 0.6)
        y0 = w["floor"] + q
        if w["end"] < y0 - 0.3:                                                    # nose of the block: R1.4 behind, so the flat ends without an edge
            body += [box(o, s + rr, tip, w["end"], y0 + 0.1, -1, 6.4), zcyl(o, s + rr, y0, rr, -1, 6.4)]
        neck, _ = o.cut([box(o, s - 0.8, s + 0.1, JOINT - 0.8, JOINT + 0.1, -1, 6.4)], [zcyl(o, s - 0.8, JOINT - 0.8, 0.8, -2, 7)])         # R0.8 between block and joint face
        h, _ = o.fuse(h, half(o, fill + body + neck))
        cuts = []
        if k["nut"]:
            cuts = [ycyl(o, x, 3, 10, 2.15) for x in k["screws"]] + [ycyl(o, x, SEAT, 10, 3.75) for x in k["screws"]]
        else:
            cuts = [ycyl(o, x, 3, 10, 2.15) for x in k["screws"]] + [ycyl(o, x, SEAT, 10, 3.75) for x in k["screws"]]
        h, _ = o.cut(h, cuts)
        h = sorted(h, key=lambda v: -o.getMass(*v))
        o.remove(h[1:], recursive=True)
        h = h[:1]
    o.translate(h, -TOUCH if k["wall"] else 0, -P, 0)
    return h


def build(gmsh, kind, sha):
    o = gmsh.model.occ
    k = KIND[kind]
    r, h = riser(o, kind), holder(o, kind)
    glued, free = [], []
    for x in k["screws"]:
        if k["nut"]:
            a = half(o, [ycyl(o, x, WIN, SEAT - 2 * P, 2.0)]) + half(o, [ycyl(o, x, SEAT - 2 * P, SEAT + 4, 3.5)]) + half(o, [ycyl(o, x, WIN - 4.0, WIN, 4.0)])
            free.append(a)
        else:
            r, _ = o.cut(r, [ycyl(o, x, M.THREAD0, 5, 2.2)])
            bar = half(o, [ycyl(o, x, -0.5, M.THREAD0, 2.0)])
            r, _ = o.cut(r, bar, removeTool=False)
            glued += bar + half(o, [ycyl(o, x, M.THREAD0, SEAT - 2 * P, 2.0)]) + half(o, [ycyl(o, x, SEAT - 2 * P, SEAT + 4, 3.5)])
    if kind == "pin":
        pin = half(o, [ycyl(o, PIN_S + PLAY, -1.0, 9.0, PIN_R)])
        r, _ = o.cut(r, pin, removeTool=False)
        glued += pin
    if glued:
        o.fragment(r, glued)
    if free:
        o.fragment(r, [v for a in free for v in a])                              # nut and washer held to the window roof: they carry 2 kN and more, so they stick
    o.synchronize()
    want = 2 + 3 * len(k["screws"]) + (kind == "pin")
    got = gmsh.model.getEntities(3)
    assert len(got) == want, [(v, [round(q, 1) for q in o.getBoundingBox(*v)]) for v in got]


def order(mesh, kind):
    k, lab = KIND[kind], []
    for b in range(mesh.n_bodies):
        n = mesh.nodes[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        x = 0.5 * (lo[0] + hi[0])
        if hi[2] > 20:
            lab.append(0)
        elif hi[0] - lo[0] > 30:
            lab.append(1)
        elif kind == "pin" and abs(x - PIN_S) < 0.5 and hi[0] - lo[0] > 9:
            lab.append(2 + 3 * len(k["screws"]))
        else:
            i = int(np.argmin([abs(x - v) for v in k["screws"]]))
            lab.append(2 + 3 * i + (1 if lo[1] > 7 else 2 if hi[1] < 3.7 else 0))
    assert sorted(lab) == list(range(mesh.n_bodies)), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]
    return mesh


def case(kind, load, mesh):
    k, m = KIND[kind], MESH[mesh]
    lc = M.FT.holder_load(R.LOADS[load])
    sl = m.get("g", 0.38)
    pl = lambda y, b, up, **kw: {"plane": ["y", y], "tol": 0.01, "body": b, "normal": [0, up, 0], **kw}  # noqa: E731
    con = [fe.contact(pl(JOINT, 0, -1), pl(JOINT, 1, 1), 0.1, M.K if k["wall"] is None else KS)]
    ball = lambda x, y, r, h, g=None: f"{h}+{g or sl}*Max(0,Sqrt((x-({x}))^2+(y-({y}))^2)-{r})"  # noqa: E731
    fields = [f"{m['near']}+{sl}*Max(0,Max(Abs(y-4)-0.4,Max(z-6.8,x+22)))"]
    for i, x in enumerate(k["screws"]):
        near = [[x - 4.1, 3.9, -0.1], [x + 4.1, SEAT + 0.1, 4.2]]
        con.append(fe.contact(pl(SEAT, 3 + 3 * i, -1, box=near), pl(SEAT, 0, 1, box=near), 0.05, M.K if k["wall"] is None else KS))
        fields.append(f"{min(m['near'], 1.9)}+{sl}*Max(0,Max(Sqrt((x-({x}))^2+z^2)-3.5,Max({WIN if k['nut'] else 1.0}-y,y-7.7)))")
    w = k["wall"]
    if w:
        y0, y1, s = w["floor"] + w["r"], JOINT - 1.0, w["s"]
        z = [[s - 0.1, y0 - 0.9, -0.1], [s + 0.6, y1 + 0.6, 7]]
        con.append(fe.contact({"plane": ["x", s], "tol": 0.03, "body": 0, "box": z}, {"plane": ["x", s], "tol": 0.03, "body": 1, "box": z}, 0.1, 2e4))                # softer: 4 um at a full dry fire
        fields += [ball(s + w["r"] - 1.2, w["floor"] + w["r"] - 1.2, 1.2, m["fine"]), ball(s + w["w"] - w["r"] + 1.2, w["floor"] + w["r"] - 1.2, 1.0, 1.3 * m["fine"]), ball(s, JOINT - 0.2, 0.9, 0.75 * m["fine"]), ball(s, 2.0, 1.2, m["fine"])]
    if kind == "pin":
        nb = lambda b, r, x: {"cyl": [[x, 0, 0], [0, 1, 0], r], "tol": 0.004, "body": b, "box": [[PIN_S - 6, 4.0, -0.1], [PIN_S + 6, 8.45, 6]]}  # noqa: E731
        con.append(fe.contact(nb(0, PIN_R + PLAY, PIN_S), nb(2 + 3 * len(k["screws"]), PIN_R, PIN_S + PLAY), 0.1, M.K if k["wall"] is None else KS))
        fields.append(f"{m['fine']}+{sl}*Max(0,Max(Abs(Sqrt((x-({PIN_S}))^2+z^2)-5)-0.4,Max(3.4-y,y-5)))")
        fields.append(f"{m['near']}+{sl}*Max(0,Max(Sqrt((x-({PIN_S}))^2+z^2)-5.4,Max(-3.6-y,y-8.6)))")
    fields += [ball(-29.6, -4.6, 1.2, 1.2 * m["fine"]), ball(-23.2, -5.2, 1.2, 1.2 * m["fine"]), ball(-51.0, -5.0, 1.5, 1.6 * m["fine"])]                # window corners each side of the leg under the seat's front end
    return dict(name=f"RF_{kind}_{load}_{mesh}", geometry={"py": "docs.riser_flat.rear:build", "args": {"kind": kind, "sha": hashlib.sha256(HOLDER.read_bytes()).hexdigest()[:12]}},
                h=m["h"], fields=fields, curvature=m.get("curv", 5), high_order_optimize=0, contacts=con,
                fix=[fe.fix(fe.plane("z", 0.0), "z"), fe.fix(fe.plane("y", CUT), "xyz")],
                loads=[fe.force({"plane": ["x", -58.0], "tol": 0.02, "body": 0, "normal": [1, 0, 0], "box": [[-59, -3, 6.6], [-57, 5, 33.3]]}, [-lc["axial_N"], 0, 0]),
                       fe.force({"plane": ["y", 2.5], "tol": 0.02, "body": 0, "normal": [0, -1, 0], "box": [[-57, 2, 9.0], [-42, 3, 33.3]]}, [0, lc["rear_N"], 0]),
                       fe.force({"cyl": [[15.34, -7.0, 0], [0, 0, 1], 5.0], "tol": 0.05, "body": 1}, [0, -lc["crown_N"], 0])])


def deck(text, alphas, n_contacts, steps, seat=0.0):
    """One-step deck -> preload (the free shanks shrink along y; `seat`: share of the load that holds the parts against their stop meanwhile), then the load factors in `steps`."""
    for b, a in alphas.items():
        text = text.replace(f"*MATERIAL, NAME=M{b}\n", f"*MATERIAL, NAME=M{b}\n*EXPANSION, TYPE=ORTHO, ZERO=0\n{','.join(a)}\n")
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
    push = "*CLOAD\n" + "".join(f"{n},{d},{float(v) * seat:.9g}\n" for n, d, v in rows) if seat else ""
    out = head + step[:i] + push + "*TEMPERATURE\nNALL,-1\n" + step[j:]
    for f in steps:
        out += step[:i] + "*CLOAD\n" + "".join(f"{n},{d},{float(v) * f:.9g}\n" for n, d, v in rows) + step[j:]
    return out


def solve(c, mats, alphas, steps, relabel, prefix="RF", timeout=6600, inc=(0.5, 0.5), seat=0.0, stick=None):
    """Mesh, deck, Winder, cache under a hash of the deck (gmsh is not repeatable: a re-run solves again)."""
    c = normalise({**c, "material": mats, "first_inc": 0.5})
    for k in (0, 1, 2, 3):                                               # gmsh sometimes fails on coarse rounds: a little finer then
        try:
            mesh, _ = build_mesh({**c, "curvature": c["curvature"] + k}, c["h"] * (1 - 0.06 * k), [])
            break
        except fe.FEError as e:
            print(c["name"], "mesh try", k, str(e)[-90:], flush=True)
    relabel(mesh)
    bent = M.straighten(mesh)
    print(c["name"], len(mesh.nodes), "nodes, straightened", bent, flush=True)
    tmp = M.ROOT / "scratch/rf"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"{c['name']}.inp"
    ccx.write_inp(p, mesh, c)
    text = deck(p.read_text(encoding="ascii"), alphas, len(c["contacts"]), steps, seat)
    if inc != (0.5, 0.5):                                                # first increment of the preload step and of the load steps
        a, *b = text.split("SOLVER=PARDISO\n0.5,1.0")
        text = a + f"SOLVER=PARDISO\n{inc[0]},1.0" + f"SOLVER=PARDISO\n{inc[1]},1.0".join(b)
    for i, v in enumerate(stick or ()):                                  # softer sticking friction (MPa/mm) where the default (k/10) never settles
        a, b = text.split(f"NAME=SI{i}\n", 1)
        text = a + f"NAME=SI{i}\n" + re.sub(r"(\*FRICTION\n[\d.]+),[\d.e+]+", rf"\g<1>,{v:g}", b, count=1)
    key = hashlib.sha256(text.encode()).hexdigest()[:16]
    d = settings()["cache"] / f"{prefix}_{key}"
    d.mkdir(exist_ok=True)
    inp = d / f"{c['name']}.inp"
    np.savez_compressed(d / "mesh.npz", nodes=mesh.nodes, tets=mesh.tets, body=mesh.body)
    print(c["name"], d.name, flush=True)
    if not inp.with_suffix(".frd").exists():
        inp.write_text(text, encoding="ascii", newline="\n")
        q = ccx.run_ccx(inp, "winder", timeout, hint=dict(n_nodes=len(mesh.nodes), nonlinear=True, expect_s=round(SEC_PER_MB * len(text) / 1e6), peak_gb=round(4.6e-5 * len(mesh.nodes), 1)))
        (d / "done.json").write_text(json.dumps(q), encoding="utf-8", newline="\n")
    return d, inp, SimpleNamespace(nodes=mesh.nodes, tets=mesh.tets, body=mesh.body)


def scan(X, vm, pe, ids, sy, n=10, gap=2.0, floor=0.2):
    left, rows = ids[np.argsort(-vm[ids])], []
    while len(left) and vm[left[0]] > floor * sy and len(rows) < n:
        i = left[0]
        rows.append(dict(at=X[i].round(2).tolist(), MPa=float(vm[i]), u=float(vm[i] / sy), strain_pct=100 * float(pe[i])))
        left = left[np.linalg.norm(X[left] - X[i], axis=1) >= gap]
    return rows


def fatigue(fire, after, ids, X, n=6, gap=2.0):
    s0, su = 338.0, 529.0
    sar = (s0 / 2) / (1 - s0 / 2 / su)
    u = ccx.von_mises(fire - after) / 2 / sar + ccx.von_mises(0.5 * (fire + after)) / su
    left, rows = ids[np.argsort(-u[ids])], []
    while len(left) and len(rows) < n:
        i = left[0]
        rows.append(dict(at=X[i].round(2).tolist(), u=float(u[i])))
        left = left[np.linalg.norm(X[left] - X[i], axis=1) >= gap]
    return rows


SEC_PER_MB = 155.0                                            # measured on Winder with 2 threads: pin:dry:2.69:q, 1.59 MB, 244 s, 0.94 GB (12-27)
TOUCH = 0.001                                               # mm: the block starts just touching its shoulder (he pulls the holder back, then tightens)
KS = 1e5                                                    # softer contact where M.K (3e5) chatters: under 1 um at these pressures
NAMES = ("preload", "fire", "after")


def read(kind, d, inp, mesh):
    k = KIND[kind]
    cf = R.contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    fr = frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))
    X, T, B = mesh.nodes, mesh.tets, mesh.body
    hold, ris = np.unique(T[B == 0]), np.unique(T[B == 1])
    lip = hold[(np.abs(X[hold, 0] + 58) < 0.02) & (X[hold, 2] > 6.6) & (X[hold, 2] < 33.3)]
    flat = hold[(np.abs(X[hold, 1] - 2.5) < 0.02) & (X[hold, 2] > 9) & (X[hold, 0] < -42)]
    row = dict(nodes=len(X), folder=d.name, solve=json.loads((d / "done.json").read_text()) if (d / "done.json").exists() else None, steps={})
    stride = 1
    glue = np.zeros(len(X), bool)
    if not k["nut"]:
        for x in k["screws"]:
            glue |= np.hypot(X[:, 0] - x, X[:, 2]) < 2.6
    for i, s in enumerate(fr):
        vm, pe, U = ccx.von_mises(s["STRESS"]), s["PE" if "PE" in s else "PEEQ"][:, 0], s["DISP"]
        q = dict(joint_N=(2 * cf[i + 1, 0][:3]).tolist(), screw_pull_N=[abs(2 * cf[i + 1, 1 + stride * j][1]) for j in range(2)], screw_side_N=[2 * cf[i + 1, 1 + stride * j][0] for j in range(2)],
                 lip_mm=U[lip].mean(0).tolist(), flat_mm=U[flat].mean(0).tolist())
        if k["wall"] or kind == "pin":
            q["stop_N"] = (2 * cf.get((i + 1, len(k["screws"]) * stride + 1), np.zeros(6))[:3]).tolist()
        q["holder"] = scan(X, vm, pe, hold, 460.0)
        q["riser"] = scan(X, vm, pe, ris[~glue[ris] & (X[ris, 1] > CUT + 4)], 460.0)
        row["steps"][NAMES[i]] = q
    if len(fr) > 2:
        row["fatigue_holder"] = fatigue(fr[1]["STRESS"], fr[2]["STRESS"], hold, X)
        row["fatigue_riser"] = fatigue(fr[1]["STRESS"], fr[2]["STRESS"], ris[~glue[ris] & (X[ris, 1] > CUT + 4)], X)
    return row


def save(path, key, row):
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    out[key] = row
    path.write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")


def main():
    for a in sys.argv[1:]:
        kind, load, kN, mesh = a.split(":")
        k = KIND[kind]
        c = case(kind, load, mesh)
        alphas = {2 + 3 * i: ("0", f"{ALPHA[k['nut']] * float(kN):.9g}", "0") for i in range(2)}
        d, inp, m = solve({**c, "name": c["name"] + "_" + kN.replace(".", "")}, [M.AL7075, M.AL7075] + [M.STEEL] * (6 + (kind == "pin")), alphas, (1.0,) if load == "dry" else (1.0, 0.02), lambda q: order(q, kind), inc=(0.5, 0.5) if kind == "pin" else (1.0, 0.25), stick=None if kind == "pin" else [2000.0] + [5000.0] * (len(c["contacts"]) - 1))
        r = read(kind, d, inp, m)
        save(OUT, a, r)
        for n, q in r["steps"].items():
            print("DONE", a, n, "pull", np.round(q["screw_pull_N"]), "side", np.round(q["screw_side_N"]), "stop", np.round(q.get("stop_N", [])), "joint", np.round(q["joint_N"]), "lip um", np.round(np.array(q["lip_mm"]) * 1000, 1),
                  "flat um", np.round(np.array(q["flat_mm"]) * 1000, 1), "\n  H", [(v["at"], round(v["MPa"]), round(v["strain_pct"], 3)) for v in q["holder"][:6]], "\n  R", [(v["at"], round(v["MPa"]), round(v["strain_pct"], 3)) for v in q["riser"][:8]], flush=True)
        for n in ("fatigue_holder", "fatigue_riser"):
            print("  ", n, [(v["at"], round(v["u"], 2)) for v in r.get(n, [])], flush=True)


if __name__ == "__main__":
    main()
