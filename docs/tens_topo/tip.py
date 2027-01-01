"""TENS-TOPO, arm tips only (Gabriel, 1 January 2027): bodies for a second optimisation of one hand (+y) that is given no round end: a thin open sleeve, the knob's real pushes, as much room as there is.

    python -m docs.tens_topo.room            once (the sweep of the neighbours)
    python -m docs.tens_topo.tip build       -> tip/step/*.step, tip/setup.json
    python -m docs.tens_topo.tip check       -> tip/check.json: "tie"'s outer half with this hold and these loads, against the whole "tie" in contact
Frame B, mm, N. Simulated on assumed loads."""
from __future__ import annotations

import json
import sys

import gmsh
import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import tie as T

HERE = B.HERE / "tip"
S, U, W = T.S, T.U, T.W
CUT, STUB = 25.0, 4.0                                            # the held face, this far behind the knob's axis, square to the pull; the stub's length
WALL, R_IN, Z_FLOOR = 8.3, 6.51, 13.4                            # sleeve: 1.8 of wall round the D13.02 bore; the bore's floor
MOUTH = 0.6                                                      # the bore's upper edge break
ZT = 23.7                                                        # as high as the arm already is
BOX = dict(X0=-224.0, X1=-150.0, YB=75.0, Y_IN=18.0)             # room: 15 mm further forward and 22 further out than any shape so far; the limb comes to y 80.9 at most
PULL, Z_CABLE, Z_WALL = 5050.0, 21.0, (Z_FLOOR + 0.5 + 19.0 - MOUTH) / 2
CASES = {"ring_up": (5050, 160), "ring_down": (5050, -60), "dry_level": (5050, 0)}


def bore(occ, gap=0.0, top=20.0):
    """The hole as drawn (knob_b/model.py), or a plug smaller by gap."""
    r, k = R_IN - gap, 3.2 - gap
    cone = lambda z0, z1, r0, r1: (3, occ.addCone(*S, z0, 0, 0, z1 - z0, r0, r1))  # noqa: E731
    v = [(3, occ.addCylinder(*S, Z_FLOOR + gap, 0, 0, top - Z_FLOOR - gap, r)), (3, occ.addCylinder(*S, 8.0, 0, 0, Z_FLOOR - 7.0, k)), cone(8.5, 12.6, 7.3 - gap, k), cone(12.2, 13.16, 3.6 - gap, k)]
    return B.fuse(occ, v + [cone(19.0 - MOUTH, 19.0 - MOUTH + 1.1, r, r + 1.1)])


def half_plane(occ, u0, u1, z0=0.0, z1=40.0):
    """Everything from u0 to u1 along the pull."""
    q = [S + u * U + w * W for u, w in ((u0, -90), (u1, -90), (u1, 90), (u0, 90))]
    p = [occ.addPoint(*x, z0) for x in q]
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[i], p[(i + 1) % 4]) for i in range(4)])])
    return [e for e in occ.extrude([(2, f)], 0, 0, z1 - z0) if e[0] == 3]


def tie_half(occ):
    w = [e for e in occ.importShapes(str(B.HERE / "result/Tensioner_tie.step")) if e[0] == 3]
    occ.affineTransform(w, B.AFFINE)
    return occ.intersect(w, [(3, occ.addBox(-260, B.YM, 0, 100, 65, 40))])[0]


def stub(occ):
    return occ.intersect(tie_half(occ), half_plane(occ, -CUT, -CUT + STUB))[0]


def sleeve(occ):
    """Two halves joined without melting their faces together: the side that faces the pull can be picked by itself."""
    v = occ.cut([(3, occ.addCylinder(*S, 9.0, 0, 0, 10.0, WALL))], bore(occ))[0]
    a = occ.intersect(occ.copy(v), half_plane(occ, -20, 0))[0]
    b = occ.intersect(v, half_plane(occ, 0, 20))[0]
    gmsh.option.setNumber("Geometry.OCCUnionUnify", 0)
    return occ.fuse(a, b)[0]


def room_box(occ):
    return (3, occ.addBox(BOX["X0"], 5.0, B.ZB, BOX["X1"] - BOX["X0"], BOX["YB"] - 5.0, ZT - B.ZB))


def frame(occ):
    b = (3, occ.addBox(BOX["X0"] - 5, 0.0, B.ZB - 5, BOX["X1"] - BOX["X0"] + 10, BOX["YB"] + 5, ZT - B.ZB + 10))
    return occ.cut([b], [room_box(occ)])[0]


def back(occ):
    """Behind the held face, and inwards of y 18 (body, lever): nothing for a tip to do there. The stub stays."""
    v = half_plane(occ, -90, -CUT) + [(3, occ.addBox(BOX["X0"], 5.0, B.ZB, BOX["X1"] - BOX["X0"], BOX["Y_IN"] - 5.0, ZT - B.ZB))]
    return occ.cut(occ.intersect(B.fuse(occ, v), [room_box(occ)])[0], stub(occ))[0]


def cable(occ):
    """The cable as it swings, and 15 mm round the knob to slip its eye over the largest rim: both only above z 19. The side handle lies behind the held face, inside `back`."""
    import pickle
    from docs.tens_topo import room as R
    _, xy, _ = pickle.loads((R.OUT / "room.pkl").read_bytes())
    old = B.X0, B.X1, B.YB, B.ZT
    B.X0, B.X1, B.YB, B.ZT = BOX["X0"], BOX["X1"], BOX["YB"], ZT
    try:
        g = B.unary_union([s for n, (_, d) in xy.items() if "able" in n for s in d.values()])
        g = B.grow(g, B.MOVING, 0.05).intersection(B.box(B.X0, B.YM, B.X1 + 1, B.YB + 1))
        v = B.prism(occ, g, B.CABLE_Z, B.ZT) + [(3, occ.addCylinder(*S, B.CABLE_Z, 0, 0, B.ZT - B.CABLE_Z, B.EYE))]
        return occ.cut(B.inside(occ, B.fuse(occ, v)), stub(occ))[0]
    finally:
        B.X0, B.X1, B.YB, B.ZT = old


BODIES = {"keep_stub": stub, "keep_sleeve": sleeve, "nogo_plug": lambda o: o.intersect(bore(o, 0.05), [(3, o.addCylinder(*S, 9.0, 0, 0, 10.0, 12.0))])[0], "nogo_frame": frame, "nogo_back": back, "nogo_cable": cable}


def loads(pull, up):
    """The knob's pushes: the pull on the bore's front half; the tipping of a cable above the wall's middle as foot down on the front of the sleeve's top, screw up on its seat."""
    r0, r1 = R_IN + MOUTH, WALL
    arm = 4 * (r1**3 - r0**3) / (3 * np.pi * (r1**2 - r0**2))      # centre of a half ring
    n = pull * (Z_CABLE - Z_WALL) / arm
    return dict(wall=[*(pull * U).round(1).tolist(), 0.0], foot=[0.0, 0.0, round(-n, 1)], seat=[0.0, 0.0, round(n + up, 1)]), round(float(arm), 2)


def build():
    (HERE / "step").mkdir(parents=True, exist_ok=True)
    out = {}
    for name, f in BODIES.items():
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            occ = gmsh.model.occ
            v = [e for e in f(occ) if e[0] == 3]
            occ.synchronize()
            occ.remove([e for e in gmsh.model.getEntities(3) if e not in v or occ.getMass(*e) < 1.0], recursive=True)
            occ.synchronize()
            for d in (2, 1, 0):
                up = {abs(t) for e in gmsh.model.getEntities(d + 1) for _, t in gmsh.model.getBoundary([e], oriented=False)}
                occ.remove([(d, t) for _, t in gmsh.model.getEntities(d) if t not in up])
                occ.synchronize()
            p = HERE / f"step/{name}.step"
            gmsh.write(str(p))
            p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
            b = gmsh.model.getBoundingBox(-1, -1)
            out[name] = dict(solids=len(gmsh.model.getEntities(3)), mm3=round(sum(occ.getMass(*e) for e in gmsh.model.getEntities(3)), 1), box=np.round(b, 2).tolist())
            if name.startswith("keep"):
                out[name]["faces"] = [dict(kind=gmsh.model.getType(*e), mm2=round(occ.getMass(*e), 1), centre=np.round(occ.getCenterOfMass(*e), 2).tolist()) for e in gmsh.model.getEntities(2)]
        finally:
            gmsh.finalize()
        print(name, {k: v for k, v in out[name].items() if k != "faces"}, flush=True)
    L = {k: loads(*v)[0] for k, v in CASES.items()}
    o = dict(label="simulated on assumed loads; frame B, mm, N; one hand, +y", hold=f"keep_stub's flat face {CUT:g} mm behind the knob's axis, square to the pull, fixed in x, y, z", pull_direction=U.round(5).tolist(), knob_axis=S.tolist(), pull_height=Z_CABLE, wall_middle=round(Z_WALL, 2), foot_arm_mm=loads(5050, 0)[1],
             load_faces=dict(wall="the bore's wall, D13.02, front half", foot="the sleeve's top, z 19, front half", seat="the screw's 90 degree seat, both halves"), load_cases_N=L, bodies=out)
    (HERE / "setup.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(L))


# ---- does hold and load tell the truth? "tie"'s own outer half
def check_geometry(gmsh, sha=""):
    """With the sleeve's outline marked in the top face, and the front half split off: the loads go on the same faces."""
    from docs.dryfire.knob_look.model import one
    occ = gmsh.model.occ
    w = occ.intersect(tie_half(occ), half_plane(occ, -CUT, 60))[0]
    w = [e for e in occ.fragment(w, sleeve(occ))[0] if e[0] == 3]
    gmsh.option.setNumber("Geometry.OCCUnionUnify", 0)
    w = occ.fuse(w[:1], w[1:])[0]
    occ.synchronize()
    one(w, "tip")


def check_case(name, geometry="docs.tens_topo.tip:check_geometry", **args):
    from docs.tens_topo import judge as J
    from tools import fe
    q = loads(*CASES[name])[0]
    ahead = [*(S + 3000 * U).tolist(), 14.0, 3000.0]
    wall = {"cyl": [[*S.tolist(), 0], [0, 0, 1], R_IN], "box": [[-260, 0, 13.88], [-150, 80, 18.42]], "ball": ahead, "tol": 0.03, "body": 0, "centroid": True}
    r = (R_IN + MOUTH + WALL) / 2                                  # the front half ring, picked by small balls along it
    foot = [{"plane": ["z", 19.0], "ball": [*(S + r * (np.cos(t) * U + np.sin(t) * W)).tolist(), 19.0, 0.72], "body": 0, "centroid": True} for t in np.radians(np.linspace(-87, 87, 31))]
    return dict(name=f"TTP_{name}", h=2.0, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0,
                fix=[fe.fix({"ball": [*(S - (CUT + 4e5) * U).tolist(), 15.0, 4e5 + 0.01], "body": 0}, label="stub's cut face")],
                loads=[fe.force(wall, q["wall"]), fe.force(foot, q["foot"]), fe.force({"box": [[-260, 0, 9.05], [-150, 80, 12.15]], "ball": [*S.tolist(), 10.6, 7.0], "body": 0, "centroid": True}, q["seat"])],
                material={"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}, refine=[dict(at=[*S.tolist(), 14.0], r=10.0, h=0.9), dict(at=[-206.0, 30.7, 19.4], r=2.5, h=0.6)],
                peak_in={"ball": [*S.tolist(), 14.0, 25.0], "body": 0}, geometry={"py": geometry, "cache_tag": "t1", "args": dict(args, sha=J.sha("tie"))})


def check():
    """The same places in both solves: highest and mean von Mises in slices across the arm, away from the sleeve and the held face."""
    from docs.tens_topo import judge as J
    from docs.tens_topo.simple import vm
    from tools import fe
    from tools.fe.case import settings
    full = json.loads(J.OUT.read_text(encoding="utf-8"))["contact"]["tie"]["key"]
    r = fe.solve(check_case("dry_level"), where="winder", timeout_s=900, quiet=True)
    got = {}
    for n, k in (("whole tie, contact", full), ("tip alone", r["key"])):
        f = np.load(settings()["cache"] / k / "fields.npz")
        t = f["tets"][f["body"] == 0] if "body" in f.files else f["tets"]
        X, v = f["nodes"][t[:, :4]], vm(f["stress"])[t]
        m, vol = X.mean(1), np.abs(np.linalg.det(X[:, 1:] - X[:, :1])) / 6
        d = m[:, :2] - S
        u, w, ok = d @ U, d @ W, np.hypot(*d.T) > WALL + 0.7
        got[n] = {f"{a} to {a + 5} mm, {e}, {h}": dict(top=round(float(np.percentile(v[q].mean(1), 99)), 0), mean=round(float((v[q].mean(1) * vol[q]).sum() / vol[q].sum()), 0))
                  for a in range(-20, 15, 5) for e, we in (("rear half", w > 0), ("front half", w <= 0)) for h, zh in (("low", m[:, 2] < 14), ("high", m[:, 2] >= 14)) if (q := ok & (u >= a) & (u < a + 5) & we & zh).sum() > 20}
        got[n]["sink_mm"] = round(float(np.ptp(f["disp"][np.unique(t)][:, 2])), 3)
    o = dict(label="simulated, one density, dry_level; MPa, element means; top = 99th percentile of the slice", key=r["key"], whole=full, audit=r["reaction_audit"], warnings=r["warnings"], **got)
    (HERE / "check.json").write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    a, b = got.values()
    for k in a:
        print(k, a[k], b.get(k))
    print(r["n_nodes"], r["reaction_audit"], r["warnings"])


if __name__ == "__main__":
    {"build": build, "check": check}[sys.argv[1]]()
