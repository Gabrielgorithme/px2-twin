"""RISER-FLAT step 4: the middle joint in contact, with and without the ridge on top of the risers.

**No result yet: no case of this model has settled (12-27). Missing: the shanks touching their holes after 0.05 mm. The answer given rests on twist.py.**

    python -m docs.riser_flat.joint <kind>:<load>:<friction>:<preload kN>:<mesh>[:<play>] ...      -> joint.json
kind  ridge   today: ridge above in the clamp's groove, ridge below in the body
      flat    riser top flat and clamp solid; ridge below stays
      thick   today's ridges, the clamp's outside raised 2 mm in the middle dip (about 1.2 -> 3.2 mm over the groove)
      none    no ridge at all, for reference (never proposed)
load  dry (limb ends 3920 N, cable 5050 N per side, on the mount's rear block) | shot (limb ends 1608 N, cable 1416 N per side), then let off to 2 %
play  up<um> or low<um>: the upper or the lower ridge drawn that much loose (micrometres, square to the 45 degree flank)
Half model in frame B, cut on the bow's middle plane y -0.05: left riser up to its windows (plain parts drawn from his CAD's sizes; the ridge's profile is exact), half clamp, half body of the folding handle (12-27: HandleMiddle, plate and HandleLeft, z 0 to 23, as one block with
the riser's own ridge cut in its top, as HandleMiddle's groove is drawn; its lower face held in x and z: assumed, same for old and new), the cable mount as its straight pull on the riser's front underside (its side pull closes in the mount itself; that the mount carries none of the twist is assumed). Four M4x18, threads as one metal with their nut part.
The two riser halves are 0.5 mm apart; the other half is a hard wall at the middle plane (0.25 mm away). Loads simulated; friction, preload assumed; results simulated."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from docs.fe.riser.loads import B as at_B
from docs.riser_flat import rear as Q
from tools import fe
from tools.fe import ccx

HERE = Path(__file__).resolve().parent
OUT = HERE / "joint.json"
MID, TOP, LOW = -0.05, 27.0, 23.0
M4 = [(-292.44, 13.45), (-262.44, 13.45), (-284.44, 4.45), (-269.44, 4.45)]
HEAD, THREAD = 32.0, 22.5
YEND, XMID = 30.0, -274.0                       # his windows start at y 22.6; here the plate runs on straight to y 30 and is loaded there, on each side of x -274
ENDS = (-288.8, -257.6)
MESH = {"q": dict(ridge=2.8, seat=7.0, h=10.0, g=0.9, bolt=2.4, curv=5), "s": dict(ridge=1.1, seat=2.8, h=7.0), "c": dict(ridge=1.0, seat=2.4, h=5.0), "d": dict(ridge=0.8, seat=2.0, h=5.0)}
CABLE = {"dry": 5050.0, "shot": 1416.0}
PULL = (0.7703, 0.6377)                         # the cable's direction at the knob, bow at rest (docs/tens_root/root2.py DC)
T, N = np.array(at_B(1, 0)) - np.array(at_B(0, 0)), np.array(at_B(0, 1)) - np.array(at_B(0, 0))


def bx(o, x0, x1, y0, y1, z0, z1):
    return (3, o.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0))


def zc(o, x, y, r, z0, z1):
    return (3, o.addCylinder(x, y, z0, 0, 0, z1 - z0, r))


def profile(o, x0, x1, y0, seat, up, r=2.0, far=20.0, lift=0.0, back=0.0):
    """Solid between the ridge line and a flat `back` beyond it: seat (z of the flat), up +1 (ridge above) or -1; y0: where the section starts.
    R5 foot, 45 degree flank, crest round r: 2.0 on the riser, 1.83 in the grooves (0.07 clear), exact on his CAD (ridge 3.07 over the seat)."""
    q = lambda y, h: o.addPoint(x0, MID + y, seat + up * h)  # noqa: E731
    s, v = r * 0.5**0.5, 5.0 * 0.5**0.5
    K = 5.971 + 5.0 - 2 * v                                                  # height plus distance along the flank
    apex = K - r * (2**0.5 - 1) + lift
    dy = y0 - MID
    h0 = apex - r + (r * r - dy * dy) ** 0.5
    a, b, c, d, e = q(dy, h0), q(s, K - s + lift), q(5.971 - v, 5.0 - v + lift), q(5.971, lift), q(far, lift)
    f, g = q(far, back), q(dy, back)
    L = [o.addCircleArc(a, q(0, apex - r), b), o.addLine(b, c), o.addCircleArc(c, q(5.971, 5.0 + lift), d), o.addLine(d, e), o.addLine(e, f), o.addLine(f, g), o.addLine(g, a)]
    s = o.addPlaneSurface([o.addCurveLoop(L)])
    return [v for v in o.extrude([(2, s)], x1 - x0, 0, 0) if v[0] == 3]


def prism(o, pts, z0, z1):
    P = [o.addPoint(x, y, z0) for x, y in pts]
    s = o.addPlaneSurface([o.addCurveLoop([o.addLine(P[i], P[(i + 1) % len(P)]) for i in range(len(P))])])
    return [v for v in o.extrude([(2, s)], 0, 0, z1 - z0) if v[0] == 3]


def build(gmsh, kind, up=0.0, low=0.0):
    o = gmsh.model.occ
    X0, X1, Y0 = -305.64, -250.64, 0.2
    lip, _ = o.cut([bx(o, X0, -235.64, Y0, YEND, LOW, TOP)], prism(o, [(-235.6, 6.0), (-237.2, 11.2), (-243.0, 19.5), (-243.0, 40.0), (-230.0, 40.0), (-230.0, 6.0)], 20, 30))
    add = []
    if kind not in ("flat", "none"):
        add += profile(o, X0, X1, Y0, TOP, 1, back=-2.0, far=YEND - MID)
    if kind != "none":
        add += profile(o, X0, X1, Y0, LOW, -1, back=-2.0, far=YEND - MID)
    ris = o.fuse(lip, add)[0] if add else lip
    cl = prism(o, [(X0, MID), (X0, 11.7), (-299.0, 18.45), (-263.0, 18.45), (-251.74, 17.0), (-243.2, 14.75), (-242.2, 13.8), (-250.6, 1.5), (X1, MID)], TOP, 36.0)
    dip = bx(o, -40, 60, -60, 60, 0, 30)                                          # his dip at the front of the clamp's top, as one plane fitted to it
    n = np.array([0.46, -0.198, 1.0])
    n /= np.linalg.norm(n)
    e1 = np.array([1.0, 0, 0]) - n[0] * n
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    base = np.array([-260.8, 0.0, 36.0 + (2.0 if kind == "thick" else 0.0)])
    o.affineTransform([dip], [float(v) for i in range(3) for v in (e1[i], e2[i], n[i], base[i])])
    cl, _ = o.cut(cl, [dip])
    if kind not in ("flat", "none"):
        cl, _ = o.cut(cl, profile(o, X0 - 2, X1 + 3, MID, TOP, 1, r=1.83, back=-3.0, lift=up * 2**0.5) if not up else profile(o, X0 - 2, X1 + 3, MID, TOP, 1, r=1.83, back=-3.0, lift=up * 2**0.5, far=5.971 + 0.01) + [bx(o, X0 - 2, X1 + 3, MID, 5.9, TOP - 1, TOP)])
    body = [bx(o, -306.5, X1, MID, 17.5, 0, LOW)]
    if kind != "none":
        body, _ = o.cut(body, profile(o, -308.0, X1 + 1, MID, LOW, -1, r=1.83, back=-3.0, lift=low * 2**0.5, far=5.98 if low else 20.0))
    ris, _ = o.cut(ris, [zc(o, x, y, 2.05, 15, 32) for x, y in M4])
    cl, _ = o.cut(cl, [zc(o, x, y, 2.05, 20, 40) for x, y in M4] + [zc(o, x, y, 3.55, HEAD, 40) for x, y in M4])
    screws = []
    for x, y in M4:
        bar = zc(o, x, y, 2.0, 14.0, THREAD)
        body, _ = o.cut(body, [zc(o, x, y, 2.25, THREAD, 25)])
        body, _ = o.cut(body, [bar], removeTool=False)
        screws += [("body", [bar, zc(o, x, y, 2.0, THREAD, HEAD - M.PRESS), zc(o, x, y, 3.5, HEAD - M.PRESS, HEAD + 4)])]
    o.fragment(body, [v for _, s in screws for v in s])
    bx(o, X0 - 2, -234.0, MID - 2.0, MID, LOW + 0.3, TOP - 0.3)                  # the other riser half, as a hard wall at the middle plane
    o.synchronize()
    got = gmsh.model.getEntities(3)
    assert len(got) == 4 + 12, [(v, [round(q, 1) for q in o.getBoundingBox(*v)]) for v in got]


def order(mesh):
    lab, ax = [], M4
    for b in range(mesh.n_bodies):
        n = mesh.nodes[np.unique(mesh.tets[mesh.body == b])]
        lo, hi = n.min(0), n.max(0)
        if abs(hi[1] - YEND) < 0.1:
            lab.append(0)
        elif lo[2] > 25.5 and hi[0] - lo[0] > 30:
            lab.append(1)
        elif lo[2] < 1:
            lab.append(2)
        elif hi[1] < 0:
            lab.append(15)
        else:
            i = int(np.argmin([np.hypot(0.5 * (lo[0] + hi[0]) - x, 0.5 * (lo[1] + hi[1]) - y) for x, y in ax]))
            lab.append(3 + 3 * i + (2 if hi[2] < THREAD + 0.1 else 1 if lo[2] > THREAD + 0.1 else 0))
    assert sorted(lab) == list(range(mesh.n_bodies)), lab
    lab = np.array(lab)
    mesh.body = lab[mesh.body]
    if hasattr(mesh, "bf_body"):
        mesh.bf_body = lab[mesh.bf_body]
    return mesh


def end_loads(lc):
    """The two limbs' push on one riser half (docs/fe/riser/loads.py: lip, rear flat, post), as two forces at y YEND, front and rear, with the same sum and the same twist about z."""
    F, Mz = np.zeros(2), 0.0
    for f, p in ((-2 * lc["axial_N"] * T, at_B(-58.0, 1.0)), (2 * lc["rear_N"] * N, at_B(-49.5, 2.5)), (-2 * lc["crown_N"] * N, at_B(lc["crown_s"], -2.15))):
        F += f[:2]
        Mz += (p[0] - XMID) * f[1] - (p[1] - YEND) * f[0]
    x = {"rear": (-307.0, XMID), "front": (XMID, -240.0)}
    c = {"rear": ENDS[0], "front": ENDS[1]}                                       # x of the middle of each loaded face
    fy = np.linalg.solve([[1, 1], [c["rear"] - XMID, c["front"] - XMID]], [F[1], Mz])
    return [(*x["rear"], [0.5 * F[0], fy[0], 0.0]), (*x["front"], [0.5 * F[0], fy[1], 0.0])]


def case(kind, load, mu, mesh, up=0.0, low=0.0):
    m = MESH[mesh]
    lc = M.FT.holder_load(R.LOADS[load])
    face = lambda b, z0, z1, up, x0, x1, y1: {"box": [[x0, 1.35, z0], [x1, y1, z1]], "body": b, "normal": [0, 0, up]}  # noqa: E731  flat seat, foot round and flank; the crest and the screw holes stay out
    con = [fe.contact(face(1, 26.98, 30.4, -1, -306, -241.5, 18.55), face(0, 26.98, 30.4, 1, -306.2, -241, 19.0), mu, Q.KS),
           fe.contact(face(2, 19.5, 23.02, 1, -306.6, -250.6, 17.55), face(0, 19.5, 23.02, -1, -306.6, -250, 18.0), mu, Q.KS)]
    for i, (x, y) in enumerate(M4):
        b = [[x - 4, y - 4, HEAD - 0.1], [x + 4, y + 4, HEAD + 0.1]]
        con.append(fe.contact({"plane": ["z", HEAD], "tol": 0.01, "normal": [0, 0, -1], "body": 4 + 3 * i, "box": b}, {"plane": ["z", HEAD], "tol": 0.01, "normal": [0, 0, 1], "body": 1, "box": b}, mu, Q.KS))
    con.append(fe.contact({"plane": ["y", 0.2], "tol": 0.01, "body": 0, "normal": [0, -1, 0]}, {"plane": ["y", MID], "tol": 0.003, "body": 15, "normal": [0, 1, 0]}, mu, Q.KS))
    g = m.get("g", 0.4)
    fields = [f"{m['seat']}+{g}*Max(0,Max(Max(-307-x,x+232),Max(y-17,Abs(z-25)-3)))", f"{m['ridge']}+{g}*Max(0,Max(Max(-307-x,x+249),Max(y-5.5,Max(19.5-z,z-30.5))))"]
    fields += [f"{m.get('bolt', 1.5)}+{g + 0.1}*Max(0,Max(Sqrt((x-({x}))^2+(y-{y})^2)-3.9,Max(22.5-z,z-{z1})))" for (x, y), z1 in [(p, 32.2) for p in M4]]
    loads = [fe.force({"plane": ["y", YEND], "tol": 0.01, "body": 0, "normal": [0, 1, 0], "box": [[x0, 29, 10], [x1, 31, 40]], "centroid": True}, F) for x0, x1, F in end_loads(lc)]
    return dict(name=f"RJ_{kind}_{load}_{mesh}", geometry={"py": "docs.riser_flat.joint:build", "args": {"kind": kind, "up": up, "low": low}}, h=m["h"], fields=fields, curvature=m.get("curv", 6), high_order_optimize=0, contacts=con,
                fix=[fe.fix(fe.plane("y", MID - 2.0), "xyz"), fe.fix(fe.plane("z", 0.0), "xz"), fe.fix([{"plane": ["y", MID], "tol": 0.003}], "y")],
                loads=loads + [
                       fe.force({"plane": ["z", LOW], "tol": 0.01, "body": 0, "normal": [0, 0, -1], "box": [[-250.5, 0, 22], [-235, 10.5, 24]]}, [CABLE[load] * PULL[0], 0, 0])])


def read(d, inp, mesh):
    cf = R.contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    fr = frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))
    X, T4, B = mesh.nodes, mesh.tets, mesh.body
    of = [np.unique(T4[B == b]) for b in range(B.max() + 1)]
    row = dict(nodes=len(X), folder=d.name, solve=json.loads((d / "done.json").read_text()) if (d / "done.json").exists() else None, steps={})
    ris = of[0]
    up = ris[(X[ris, 2] > TOP + 0.4) & (X[ris, 1] < 6)]
    inner = ris[(X[ris, 1] < 0.3)]
    seat = ris[(X[ris, 1] < 18) & (X[ris, 0] > -306)]
    tip = np.array([70.0, 128.0])                                       # a limb tip, about 160 mm ahead of the joint and well out, for scale only
    for i, s in enumerate(fr):
        vm, U = ccx.von_mises(s["STRESS"]), s["DISP"]
        A = np.r_[np.c_[np.ones(len(seat)), np.zeros(len(seat)), -X[seat, 1]], np.c_[np.zeros(len(seat)), np.ones(len(seat)), X[seat, 0] + 277.0]]
        ux, uy, th = np.linalg.lstsq(A, np.r_[U[seat, 0], U[seat, 1]], rcond=None)[0]
        q = dict(turn_mrad=1000 * th, seat_move_mm=[ux, uy], gap_closes_mm=float(-U[inner, 1].min()), gap_opens_mm=float(U[inner, 1].max()), seat_lift_mm=float(U[seat, 2].max()))
        for n, k in (("top", 0), ("bottom", 1)):
            v = cf.get((i + 1, k), np.zeros(6))
            q[n + "_N"] = v[:3].tolist()
        q["halves_meet_N"] = cf.get((i + 1, 6), np.zeros(6))[:3].tolist()
        sc = {}
        for j, n in enumerate(("outer rear", "outer front", "inner rear", "inner front")):
            v = cf[i + 1, 2 + j][:3]                                    # on the head (slave)
            shank = of[3 + 3 * j]
            x, y = M4[j]
            sec = section(X, T4[B == 3 + 3 * j], s["STRESS"], x, y, THREAD + 2.0)
            sc[n] = dict(head_N=[float(a) for a in v], **sec, shank_vm=float(vm[shank].max()), shank_move_mm=float(np.hypot(U[shank, 0], U[shank, 1]).max()))
        q["screws"] = sc
        q["riser"] = Q.scan(X, vm, vm * 0, ris[(X[ris, 1] < 20)], 460.0, n=10, gap=3.0)
        q["ridge_top"] = float(vm[up].max()) if len(up) else None
        q["clamp"] = Q.scan(X, vm, vm * 0, of[1], 276.0, n=8, gap=3.0)
        q["body"] = Q.scan(X, vm, vm * 0, of[2][X[of[2], 2] > 12], 460.0, n=6, gap=3.0)
        row["steps"][Q.NAMES[i]] = q
    if len(fr) > 2:
        row["fatigue_riser"] = Q.fatigue(fr[1]["STRESS"], fr[2]["STRESS"], ris[X[ris, 1] < 20], X)
    return row


def section(X, T4, S, cx, cy, z):
    """Pull, shear and bending of a shank from its own stresses: mean over the elements that a cut at z crosses, weighted by volume."""
    P = X[T4[:, :4]]
    hit = (P[:, :, 2].min(1) < z + 0.35) & (P[:, :, 2].max(1) > z - 0.35)
    P, E = P[hit], S[T4[hit][:, :4]].mean(1)
    v = np.abs(np.einsum("ij,ij->i", P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0])))
    c = P.mean(1)
    A = np.pi * 4.0
    w = v / v.sum()
    Nz, Vx, Vy = (w @ E[:, 2]) * A, (w @ E[:, 5]) * A, (w @ E[:, 4]) * A
    r2 = w @ ((c[:, 0] - cx) ** 2 + (c[:, 1] - cy) ** 2) / 2
    k = np.pi * 4.0**2 / 4 / r2 / A                                      # brings the elements' own second moment to the full circle's
    Mx, My = (w @ (E[:, 2] * (c[:, 1] - cy))) * A * k, (w @ (E[:, 2] * (c[:, 0] - cx))) * A * k
    ds = R.DS
    s = Nz / R.AS + np.hypot(Mx, My) / (np.pi * ds**3 / 32)
    return dict(pull_N=float(Nz), shear_N=float(np.hypot(Vx, Vy)), bend_Nmm=float(np.hypot(Mx, My)), u_129=float(np.hypot(s, 3**0.5 * np.hypot(Vx, Vy) / R.AS) / R.SY_BOLT["12.9"]))


def main():
    for a in sys.argv[1:]:
        kind, load, mu, kN, mesh, *play = a.split(":")
        g = dict(up=0.0, low=0.0)
        for p in play:
            n = "up" if p.startswith("up") else "low"
            g[n] = float(p[len(n):]) / 1000
        c = case(kind, load, float(mu), mesh, **g)
        c["name"] = "RJ_" + a.replace(":", "_").replace(".", "")
        al = {3 + 3 * j: ("0", "0", f"{0.00064 * float(kN):.9g}") for j in range(4)}
        d, inp, m = Q.solve(c, [M.AL7075, M.AL6061, M.AL7075] + [M.STEEL] * 12 + [M.AL7075], al, (1.0,) if load == "dry" else (1.0, 0.02), order, prefix="RJ", inc=(1.0, 0.25), stick=[2000.0, 2000.0] + [10000.0] * 4 + [2000.0])
        r = read(d, inp, m)
        Q.save(OUT, a, r)
        for n, q in r["steps"].items():
            print("DONE", a, n, "turn", round(q["turn_mrad"], 3), "move um", np.round(np.array(q["seat_move_mm"]) * 1000, 1), "gap closes", round(q["gap_closes_mm"], 3), "lift", round(q["seat_lift_mm"], 3), {k: np.round(q[k]).tolist() for k in ("top_N", "bottom_N", "halves_meet_N")},
                  "\n  S", {k: (round(v["pull_N"]), round(v["shear_N"]), round(v["bend_Nmm"]), round(v["u_129"], 2), round(v["shank_move_mm"], 3)) for k, v in q["screws"].items()},
                  *(f"\n  {w} {[(v['at'], round(v['MPa'])) for v in q[w][:6]]}" for w in ("riser", "clamp", "body")), flush=True)
        print("  fatigue", [(v["at"], round(v["u"], 2)) for v in r.get("fatigue_riser", [])], flush=True)


if __name__ == "__main__":
    main()
