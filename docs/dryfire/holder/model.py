"""HOLDER-SLIP: the left rear limb holder on the riser edge with its real joint: contact, friction, preloaded M4 in clearance holes.

Frame: the limb root's own axes, x = s (along the limb, forward), y = n (out of the riser edge), z = B z - 23.4. Half model, cut on
the holder's plane of symmetry z = 0 (one limb, half of each screw); forces printed here are for the WHOLE holder and WHOLE screws.
Bodies: holder (his CAD, STEP of FIELDS-TODAY), rear 40 mm of RiserLeft (his CAD, 7075), three M4x8 socket heads.
- faces that touch: holder on the riser edge (n 4), holder lip on the riser's rear end (s -58), three heads, three shanks in their holes;
- a screw is a plain bar of 4.00 mm, one metal with the riser from n 3.65 down (thread run-out 0.35), M4 x 8: 5.5 mm in the riser;
- preload by shrinking the free shank along its axis (3500 N per screw, assumed, FE-RISER); it relaxes if the holder yields;
- clearance: holes 4.10 (CAD). gap = play left between shank and hole when the load starts, per screw (front, middle, rear);
- steps: preload, full load, load off (2 % left on), full load again.
Labels: geometry measured (CAD export), loads simulated, friction, preload and yield curves assumed, results simulated.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from docs.fe.fields_today import solve as FT
from docs.fe.riser.loads import CLAMP_PT, N0, T0
from tools import fe
from tools.fe import ccx
from tools.fe.case import normalise, settings
from tools.fe.mesh import build_mesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RISER = ROOT / "docs/fe/inputs/riser/RiserLeft_1.step"
SCREWS = {"front": -31.5, "middle": -43.0, "rear": -54.5}
R_HOLE, R_SHANK, R_HEAD, SEAT, JOINT, THREAD0, TIP = 2.05, 2.0, 3.5, 6.5, 4.0, 3.65, -1.5
PRESS = 0.0005                                  # drawn overlap of touching faces, so contact holds from the first iteration
K = 3.0e5                                       # contact stiffness, MPa/mm
PRELOAD = 3500.0
AL6061 = {"name": "6061-T6 ep", "E": 68900.0, "nu": 0.33, "Sy": 276.0, "plastic": [[276.0, 0.0], [310.0, 0.08]]}
AL7075 = {"name": "7075-T6 ep", "E": 71700.0, "nu": 0.33, "Sy": 460.0, "plastic": [[460.0, 0.0], [529.0, 0.05]]}
STEEL = {"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": None}
SEATS = {n: SEAT for n in SCREWS}               # n of the face under each head
ALPHA = 0.004                                   # shrink of the free shank that gives PRELOAD, seat 6.5
EDGE = (-58.25, 6.95)                          # x, y of the edge behind the rear screw
GAPS = {"all": (0.0, 0.0, 0.0), "front": (0.0, 0.1, 0.1), "rear": (0.1, 0.1, 0.0), "centred": (0.05, 0.05, 0.05)}


def to_local(occ, vols):
    R = np.array([T0, N0, [0, 0, 1.0]])
    o = -R @ np.array([CLAMP_PT[0], CLAMP_PT[1], 23.4])
    occ.affineTransform(vols, [float(v) for r in range(3) for v in (*R[r], o[r])])


def build(gmsh, gaps=(0, 0, 0), plug=False):
    """plug: the riser's drawn rear hole (s -54.5, r 1.65) filled first, for a rear screw drawn elsewhere."""
    occ = gmsh.model.occ
    p = ROOT / FT.STEPS["RearLimbHolder"][0]
    FT.geo_holder(gmsh, 1)
    hold = gmsh.model.getEntities(3)
    to_local(occ, hold)
    hold, _ = occ.intersect(hold, [(3, occ.addBox(-70, -10, 0, 60, 30, 60))])
    occ.translate(hold, 0, -PRESS, 0)
    ris = occ.importShapes(str(RISER))
    to_local(occ, ris)
    ris, _ = occ.intersect(ris, [(3, occ.addBox(-70, -18, 0, 52, 24, 60))])
    occ.synchronize()
    ris = sorted(ris, key=lambda v: -occ.getMass(*v))
    occ.remove(ris[1:], recursive=True)
    ris = ris[:1]
    if plug:
        ris, _ = occ.fuse(ris, occ.intersect([(3, occ.addCylinder(-54.5, -4.6, 0, 0, 8.6, 0, 1.9))], [(3, occ.addBox(-58, -6, 0, 8, 12, 9))])[0])
    bars, tops = [], []
    for x, seat, g in zip(SCREWS.values(), SEATS.values(), gaps):
        cx = x + (R_HOLE - R_SHANK) - g         # the holder moves to -x: its hole's +x wall meets the shank's +x side
        ris, _ = occ.cut(ris, [(3, occ.addCylinder(cx, THREAD0, 0, 0, 1, 0, 2.2))])
        half = lambda y, h, r: occ.intersect([(3, occ.addCylinder(cx, y, 0, 0, h, 0, r))], [(3, occ.addBox(cx - 9, y - 1, 0, 18, h + 2, 9))])[0]  # noqa: E731
        tip = TIP + seat - SEAT                  # the same M4x8 reaches 1 mm less deep from a seat 1 mm further out
        bars += half(tip, THREAD0 - tip, R_SHANK)
        tops += half(THREAD0, seat - 2 * PRESS - THREAD0, R_SHANK) + half(seat - 2 * PRESS, 4.0, R_HEAD)
    ris, _ = occ.cut(ris, bars, removeTool=False)
    occ.fragment(ris, bars + tops)
    occ.synchronize()


def case(gaps, mu, axial, rear, h=1.0, hw=None, hb=None, only=False, geometry=None, name="hs"):
    """h: general mesh factor; hw, hb: element size (mm) at the hole walls and at the slot corners;
    only: the fine size at the two judged corners alone (small enough for Winder's short lane)."""
    behind = ((EDGE[0] + 0.05, EDGE[1], 0.7, 0.9),) if hb else ()          # where the rear counterbore breaks out through the outer round
    hw, hb = hw or 0.35 * h, hb or 0.28 * h
    sizes = [f"{hw}+0.35*Max(0,Max(Sqrt((x-({x}))^2+z^2)-2.7,Max(3-y,y-{s + 0.1})))" for x, s in zip(SCREWS.values(), SEATS.values())]
    sizes += [f"{hb}+0.3*Max(0,Sqrt((x-({a}))^2+(y-({b}))^2+(z-({c}))^2)-{r})" for a, b, c, r in
              ((-56.66, 1.46, 7.2, 1.0), (-56.84, 4.0, 6.61, 1.0), (-57.3, 2.6, 6.2, 1.4), (-58.5, -1.75, 5.0, 0.6), *behind)]
    if only:
        sizes = sizes[:3] + [f"{hb}+0.45*Max(0,Sqrt((x-({a}))^2+(y-({b}))^2+(z-({c}))^2)-{r})" for a, b, c, r in ((-56.66, 1.46, 7.0, 0.5), (EDGE[0] - 0.05, EDGE[1], 0.7, 0.7 if hb > 0.2 else 0.45))]
    sizes += [f"{0.75 * h}+0.4*Max(0,Max(Abs(y-4)-0.4,Max(z-6.8,x+28)))"]
    face = {"plane": ["y", JOINT], "tol": 0.01}
    con = [fe.contact({**face, "body": 0, "normal": [0, -1, 0]}, {**face, "body": 1, "normal": [0, 1, 0]}, mu, K),
           fe.contact({"plane": ["x", -58.0], "tol": 0.01, "body": 0, "normal": [1, 0, 0], "box": [[-59, -3, -1], [-57, 5, 5.2]]},
                      {"plane": ["x", -58.0], "tol": 0.01, "body": 1, "normal": [-1, 0, 0]}, mu, K)]
    for i, (x, seat, g) in enumerate(zip(SCREWS.values(), SEATS.values(), gaps)):
        cx = x + (R_HOLE - R_SHANK) - g
        near = [[x - 3.9, 3.9, -0.1], [x + 3.9, seat + 0.1, 4]]
        con += [fe.contact({"plane": ["y", seat], "tol": 0.01, "normal": [0, -1, 0], "body": 3 + 3 * i, "box": near},
                           {"plane": ["y", seat], "tol": 0.01, "normal": [0, 1, 0], "body": 0, "box": near}, mu, K),
                fe.contact({"cyl": [[x, 0, 0], [0, 1, 0], R_HOLE], "tol": 0.01, "body": 0, "box": near},
                           {"cyl": [[cx, 0, 0], [0, 1, 0], R_SHANK], "tol": 0.01, "body": 2 + 3 * i, "box": [[x - 3, 3.6, -0.1], [x + 3, seat + 0.05, 4]]}, mu, K)]
    return dict(name=name, geometry=geometry or {"py": "docs.dryfire.holder.model:build", "args": {"gaps": list(gaps)}}, h=min(4.0, 1.8 * h), fields=sizes, curvature=10 if h < 1.5 else 5,
                fix=[fe.fix(fe.plane("z", 0.0), "z"), fe.fix([fe.plane("y", -18.0), fe.plane("x", -18.0)], "xyz")],
                contacts=con, high_order_optimize=0,
                loads=[fe.force({"plane": ["x", -58.0], "tol": 0.01, "body": 0, "normal": [1, 0, 0], "box": [[-59, -3, 6.6], [-57, 5, 33.3]]}, [-axial, 0, 0]),
                       fe.force({"plane": ["y", 2.5], "tol": 0.01, "body": 0, "normal": [0, -1, 0], "box": [[-57, 2, 9.0], [-42, 3, 33.3]]}, [0, rear, 0])])


def order(mesh, holder_first=True):
    """Bodies renumbered 0 holder, 1 riser, then 2/3/4 = shank, head, threaded end of the front screw, and so on."""
    X = mesh.nodes[mesh.tets[:, :4]].mean(1)
    lab = []
    for b in range(mesh.n_bodies):
        x = X[mesh.body == b]
        n = mesh.nodes[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        if hi[2] > 20:
            lab.append(0)
        elif hi[0] - lo[0] > 20:
            lab.append(1)
        else:
            i = int(np.argmin([abs(0.5 * (lo[0] + hi[0]) - v) for v in SCREWS.values()]))
            lab.append(2 + 3 * i + (1 if lo[1] > 6 else 0 if lo[1] > 3 else 2))
        assert len(x)
    assert sorted(lab) == list(range(11)), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]
    return mesh


EDGES = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]        # C3D10 mid-side nodes 4..9


def min_jac(P):
    """Smallest Jacobian over the corners, mid-sides and centre of each C3D10, relative to the straight element."""
    L = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    pts = np.vstack([L, [0.5 * (L[a] + L[b]) for a, b in EDGES], [[0.25] * 4], 0.5854102 * L + 0.1381966 * (1 - L)])
    dl = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1.0]])
    out = np.full(len(P), np.inf)
    c = P[:, :4]
    v6 = np.abs(np.einsum("ij,ij->i", c[:, 1] - c[:, 0], np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 0])))
    for q in pts:
        dN = np.vstack([(4 * q[:, None] - 1) * dl] + [4 * (q[a] * dl[b] + q[b] * dl[a])[None] for a, b in EDGES])
        out = np.minimum(out, np.linalg.det(np.einsum("nd,ena->eda", dN, P)) / v6)
    return out


def straighten(mesh, tol=0.1):
    """Elements bent too far by the round holes get straight edges (the solver stops on an inside-out one)."""
    n = 0
    for _ in range(8):
        bad = np.nonzero(min_jac(mesh.nodes[mesh.tets]) < tol)[0]
        if not len(bad):
            break
        n += len(bad)
        for k, (a, b) in enumerate(EDGES):
            t = mesh.tets[bad]
            mesh.nodes[t[:, 4 + k]] = 0.5 * (mesh.nodes[t[:, a]] + mesh.nodes[t[:, b]])
    return n


def deck(text, mesh, alpha, n_contacts, steps):
    """One-step deck -> preload (shank bodies shrink along y by alpha), then the load factors in `steps`."""
    for b, seat in zip((2, 5, 8), SEATS.values()):                # a longer free shank needs less shrink for the same pull
        a_b = alpha * (2.18e-6 + (seat - THREAD0) / 2.64e6) / (2.18e-6 + (SEAT - THREAD0) / 2.64e6) * (SEAT - THREAD0) / (seat - THREAD0)
        text = text.replace(f"*MATERIAL, NAME=M{b}\n", f"*MATERIAL, NAME=M{b}\n*EXPANSION, TYPE=ORTHO, ZERO=0\n0,{a_b:.9g},0\n")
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
    out = head + step[:i] + "*TEMPERATURE\nNALL,-1\n" + step[j:]
    for k in steps:
        out += step[:i] + "*CLOAD\n" + "".join(f"{n},{d},{float(v) * k:.9g}\n" for n, d, v in rows) + step[j:]
    return out


def balls(fine=1.0, wall=None):
    """Mesh s2 (fine 1) and s3; wall: element size (mm) in the wall ahead of the front screw (meshes f1, f2)."""
    more = [{"at": [-28.7, y, 0.4], "r": 0.9, "h": wall} for y in (4.6, 5.6, SEATS["front"] - 0.4)] if wall else []
    return more + [{"at": [-56.66, 1.46, 7.1], "r": 0.15, "h": 0.2}, {"at": [EDGE[0] - 0.2, EDGE[1] - 0.08, 0.4], "r": 0.3, "h": 0.21 * fine}]


def solve(c, mu, alpha, mats=None, steps=(1.0, 0.02, 1.0), timeout=5400, first_inc=0.5, balls=()):
    """balls: local sizes. Without them gmsh never goes below a tenth of the general size (0.40 mm on meshes c and s, 0.36 on a).
    Mesh, write, run on Winder, cache under a hash of the deck. Returns (folder, mesh)."""
    c = normalise({**c, "material": mats or [AL6061, AL7075] + [STEEL] * 9, "first_inc": first_inc})
    mesh, _ = build_mesh(c, c["h"], balls)
    order(mesh)
    print(c['name'], len(mesh.nodes), 'nodes, straightened', straighten(mesh), flush=True)
    tmp = ROOT / "scratch" / "holder"
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"{c['name']}.inp"
    ccx.write_inp(p, mesh, c)
    text = deck(p.read_text(encoding="ascii"), mesh, alpha, len(c["contacts"]), steps)
    key = hashlib.sha256(text.encode()).hexdigest()[:16]
    d = settings()["cache"] / f"HS_{key}"
    d.mkdir(exist_ok=True)
    inp = d / f"{c['name']}.inp"
    np.savez_compressed(d / "mesh.npz", nodes=mesh.nodes, tets=mesh.tets, body=mesh.body)
    if not inp.with_suffix(".frd").exists():
        inp.write_text(text, encoding="ascii", newline="\n")
        q = ccx.run_ccx(inp, "winder", timeout, hint=dict(n_nodes=len(mesh.nodes), nonlinear=True))
        (d / "done.json").write_text(json.dumps(q), encoding="utf-8", newline="\n")
    return d, inp, mesh


def saved(folder, name):
    d = settings()["cache"] / folder
    z = np.load(d / "mesh.npz")
    return d, d / f"{name}.inp", SimpleNamespace(nodes=z["nodes"], tets=z["tets"], body=z["body"])


if __name__ == "__main__":
    c = normalise({**case(GAPS["all"], 0.2, 1960, 156.7), "material": "steel"})
    m, _ = build_mesh(c, c["h"], [])
    print([k for k in vars(m)], len(m.nodes), m.n_bodies)
    order(m)
    for b in range(11):
        n = m.nodes[np.unique(m.tets[m.body == b])]
        print(b, len(n), n.min(0).round(3), n.max(0).round(3))
    c["material"] = [AL6061, AL7075] + [STEEL] * 9
    from tools.fe.mesh import faces_or_fail
    for i, q in enumerate(c["contacts"]):
        print(i, *(round(float(m.bf_area[faces_or_fail(m, q[s], s)].sum()), 2) for s in ("slave", "master")))
    for q in c["loads"]:
        print("load", round(float(m.bf_area[faces_or_fail(m, q["on"], "l")].sum()), 2))
