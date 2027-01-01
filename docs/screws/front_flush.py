"""SCREW-HEADS: the front limb holder with two M3 countersunk screws sunk flush, in FEWER-SCREWS' contact model.

    python -m docs.screws.front_flush <shape>:both:<preload N>:el<rubber E>:<mesh> ...     -> front_flush.json
    python -m docs.screws.front_flush check          his CAD part against the holder drawn here
Everything not named below is docs/fe/fewer_screws/front.py (read its heading): quarter model, riser block, limb pushed 0.87 then 1.10 mm into the
cushion's drawn shape, rubber E 26 (medium) or 52 MPa (hardest), friction 0.15, elastic. Changed here:
- screw: M3 (stress area 5.03) with a 90 degree head 6.0 across and 1.75 high (ISO 10642 / DIN 7991), its top 0.2 under the face;
- holder: today's outline and thickness (4.5 under the screws); holes 3.2 with a 90 degree countersink 6.4 across; cone on cone contact;
- studs' recess: 5.4 across, 1.5 deep round each cushion stud, so that the stud's end is flush as well (shape names ending in r), or the
  screws' own countersink there (ending in c);
- cushion: his present part (docs/cad/POSTS-SCREWS-CAD/step), its base moved with the arm's inner face, stud left out as it carries nothing here.
Steel stress is read in the free shank (bending included, tightening twist not).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from docs.fe.fewer_screws import front as F
from tools import fe
from tools.fe import ccx

HERE = Path(__file__).resolve().parent
CAD = F.M.ROOT / "docs/cad/POSTS-SCREWS-CAD/step"
SINK, HEAD_R, MOUTH_R, HOLE_R = 0.2, 3.0, 3.2, 1.6
ALL = HERE / "front_flush.json"                                            # each run writes its own file in scratch/fs/rows, `merge` joins them: runs can go side by side
ROWS = F.M.ROOT / "scratch/fs/rows"
F.AS, F.RS, F.RHOLE = 5.03, math.sqrt(5.03 / math.pi), HOLE_R
F.SHAPES.update({"m3": dict(da=2.0, dc=2.3, rc=0.5, mat="7075", L=10.2), "m3r": dict(da=2.0, dc=2.3, rc=0.5, mat="7075", L=10.2),
                 "p65r": dict(da=2.5, dc=2.3, rc=0.5, mat="7075", L=10.2),          # 6.5 mm plate: middle 5.0, arms 3.2, cushion as it is
                 "p7r": dict(da=3.0, dc=2.3, rc=0.5, mat="7075", L=10.2),           # 7 mm plate: middle 5.5, arms 3.7, cushion as it is
                 "p7c": dict(da=3.0, dc=2.3, rc=0.5, mat="7075", L=10.2)})          # p7r with the screws' own countersink at the studs: THE PROPOSAL
STUD_R, STUD_DEEP = 2.7, 1.5


def holder(o, gmsh, name):
    s = F.shape(name)
    h = F.holder(o, gmsh, s, x0=0)
    zt = F.top(s)
    cut = [(3, o.addCone(0, 4.0, zt - 0.1, 0, 0, MOUTH_R - HOLE_R + 0.1, MOUTH_R + 0.1, HOLE_R))]
    if name.endswith("r"):
        cut.append((3, o.addCylinder(18.0, 0, zt - 0.1, 0, 0, STUD_DEEP + 0.1, STUD_R)))
    if name.endswith("c"):
        cut.append((3, o.addCone(18.0, 0, zt - 0.1, 0, 0, MOUTH_R - 1.55 + 0.1, MOUTH_R + 0.1, 1.55)))
    h, _ = o.cut(h, cut)
    return h


def build(gmsh, name, sides="both"):
    assert sides == "both"
    o, s, P = gmsh.model.occ, F.shape(name), F.P
    zt = F.top(s)
    part = lambda: [(3, o.addBox(0, 0, -20, 40, 20, 60))]  # noqa: E731
    h = holder(o, gmsh, name)
    r, _ = o.fuse([(3, o.addBox(-6.6, 0, F.SEAT, 13.2, 8.6, 5.0))], [(3, o.addBox(-2.5, 0, F.SEAT + 4, 5.0, 8.6, 9.0))])
    c = s["rc"] + 0.1
    p = [o.addPoint(6.7, -1, F.SEAT - 0.1), o.addPoint(6.6 - c - 0.1, -1, F.SEAT - 0.1), o.addPoint(6.7, -1, F.SEAT + c + 0.1)]
    w = o.addPlaneSurface([o.addCurveLoop([o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)])])
    r, _ = o.cut(r, [v for v in o.extrude([(2, w)], 0, 12, 0) if v[0] == 3])
    o.translate(h, 0, 0, P)
    r, _ = o.intersect(r, part())
    y, rs, zh = 4.0, F.RS, zt + SINK + P - P * 1.42                         # the head's cone stands 0.5 um into the holder's, as the other contacts do
    cone_end = zh + HEAD_R - rs
    half = lambda t: o.intersect([t], part())[0][0]  # noqa: E731
    head = half((3, o.addCone(0, y, zh, 0, 0, HEAD_R - rs, HEAD_R, rs)))
    shank = half((3, o.addCylinder(0, y, cone_end, 0, 0, F.SEAT + F.RUN - cone_end, rs)))
    thread = half((3, o.addCylinder(0, y, F.SEAT + F.RUN, 0, 0, zt + s["L"] - F.SEAT - F.RUN, rs)))
    r, _ = o.cut(r, [(3, o.addCylinder(0, y, F.SEAT - 1, 0, 0, 1 + F.RUN, rs + 0.35))])
    r, _ = o.cut(r, [thread], removeTool=False)
    o.fragment(r, [thread, shank, head])
    q = o.importShapes(str(CAD / "LimbCushion.step"))
    q, _ = o.cut(q, [(3, o.addBox(-9, -9, -9, 18, 18, 9.0))])
    o.affineTransform(q, [-1, 0, 0, 17.5, 0, 1, 0, 0, 0, 0, 1, 3.0 - s["dc"] + P])
    q, _ = o.intersect(q, part())
    o.fragment(h, q)
    o.addBox(8.5, 0, 10.5 + P / 2, 18.0, 9.5, 2.0)
    o.synchronize()


def relabel(mesh, s):
    lab, zt = [], F.top(s)
    for b in range(mesh.n_bodies):
        n = mesh.nodes[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        lab.append(6 if lo[2] > 10 else 5 if lo[0] > 8 else 0 if hi[0] > 20 else 1 if hi[2] > 14 else 2 if lo[2] < zt + 1 else 3 if hi[2] < F.SEAT + F.RUN + 0.01 else 4)
    assert sorted(lab) == list(range(7)), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]


_case, _read = F.case, F.read


def case(name, sides, mesh):
    c, s, m = _case(name, sides, mesh), F.shape(name), F.MESH[mesh]
    zt = F.top(s)
    cone = lambda b: {"box": [[0.005, 0.7, zt + 0.02 if b == 0 else zt + SINK + 0.02], [3.3, 7.3, zt + MOUTH_R - HOLE_R - 0.0]], "body": b, "centroid": True}  # noqa: E731
    c["contacts"][1] = fe.contact(cone(2), cone(0), F.MU, F.K)
    c["geometry"] = {"py": "docs.screws.front_flush:build", "args": {"name": name, "sides": sides}}
    c["name"] = "SH_" + c["name"]
    c["fields"][1] = f"{0.55 * m}+0.35*Max(0,Max(Abs(Sqrt(x^2+(y-4)^2)-2.3)-1.0,z-1.0))"
    c["fields"].append(f"{0.5 * m}+0.4*Max(0,Sqrt(x^2+(y-2.4)^2+(z-2.5)^2)-1.0)")     # the metal between the two holes, seat side: today's worst spot
    return c


def read(d, inp, mesh, s, steps, kind, sides):
    out = _read(d, inp, mesh, s, steps, kind, sides)
    X, T, b = mesh.nodes, mesh.tets, mesh.body
    fr = F.frd_steps(inp.with_suffix(".frd"), len(X))
    zt = F.top(s)
    ho, sh = np.unique(T[b == 0]), np.unique(T[b == 3])
    sh = sh[(X[sh, 2] > zt + 2.4) & (X[sh, 2] < F.SEAT - 0.2)]
    rr = np.hypot(X[:, 0], X[:, 1] - 4.0)
    cone = (X[:, 2] < zt + MOUTH_R - HOLE_R + 0.05) & (rr < MOUTH_R + 0.4)
    for q, st in zip(out["steps"], fr):
        vm = ccx.von_mises(st["STRESS"])
        q["zones"].pop("beside the head, outer face", None)                # those two boxes belong to a cylindrical head
        q["zones"].pop("0.5 mm or more from corners and contact", None)
        for n, m in {"countersink and its edge": cone, "holder, everywhere": np.ones(len(X), bool),
                     "stud recess": np.hypot(X[:, 0] - 18, X[:, 1]) < STUD_R + 0.5}.items():
            j = ho[m[ho]]
            i = j[np.argmax(vm[j])]
            q["zones"][n] = dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i] / 460), 3), at=X[i].round(2).tolist())
        q["screw"]["shank_MPa_with_bending"] = round(float(vm[sh].max()), 1)
        q["screw"].pop("bend_Nmm", None)
    return out


F.build, F.case, F.relabel, F.read = build, case, relabel, read


def check():
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    keep, F.RHOLE = F.RHOLE, 2.05
    a = F.holder(o, gmsh, F.shape("pock3_two"), half=False)
    F.RHOLE = keep
    b = o.importShapes(str(CAD / "FrontLimbHolder.step"))
    o.translate(b, 0, 0, -2.0)
    v = [o.getMass(*x[0]) for x in (a, b)]
    w = sum(o.getMass(*q) for q in o.intersect(a, b)[0])
    gmsh.finalize()
    print("mm3, drawn here / his part / common:", [round(x, 3) for x in (*v, w)])


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a == "check":
            check()
        elif a.startswith("mesh="):
            n, me = a[5:].split(":")
            c = F.normalise({**case(n, "both", me), "material": "steel"})
            m, _ = F.build_mesh(c, c["h"], [])
            relabel(m, F.shape(n))
            print(n, len(m.nodes), "straight", F.M.straighten(m))
            for i, q in enumerate(c["contacts"]):
                print("contact", i, *(round(float(m.bf_area[F.faces_or_fail(m, q[w], w)].sum()), 2) for w in ("slave", "master")))
        elif a == "merge":
            rows = json.loads(ALL.read_text(encoding="utf-8")) if ALL.exists() else {}
            for p in sorted(ROWS.glob("*.json")):
                rows |= json.loads(p.read_text(encoding="utf-8"))
            ALL.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")
        else:
            ROWS.mkdir(parents=True, exist_ok=True)
            F.OUT = ROWS / (a.replace(":", "_").replace("@", "_") + ".json")
            F.run(a.removeprefix("l@"), "local" if a.startswith("l@") else "winder")
