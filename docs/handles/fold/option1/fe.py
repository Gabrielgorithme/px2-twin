"""HANDLE-DESIGN-1: CalculiX solves of the finished shapes (STEP of shape.py), on Winder, two meshes where u is near or over 0.6.
Writes fe.json ("converged": null = one mesh).

Load: the 400 N knock at the grip end (assumed), once, no yield; cocking is the same case scaled to 23.6 N m (21.5 + the bow's weight),
a jammed lever 33.1 N m. The parts are linear, so one solve gives all three.
  half          one handle half: knock rearward with the grip down, held by bar pin and folding pin. Turned round it is the folded
                handle pulled open (cocking): same holes, load reversed, same stresses.
  half_stop     folded, knocked further: the stop dowel alone holds it (hook not in)
  bracket_*     bow bracket: down (hook's far flank), down_fwd (near flank), folded (near flank: cocking), folded_over (far flank), stop (dowel)
  bracket_down_contact   the check on the hold: down again, held under the screw heads and pressed on the bow with one-way contact
  lever         the thumb lever: 105 N on its pad the opening way, the bar jammed
  cheek, tooth  the bar: one flat cheek between its two pins; the tooth plate on its dowel
"""
import json
import math
import sys

import numpy as np

import hook as H
import outline as O
import shape as S
from hook import I, M, P, Q
from tools import fe

cross = lambda r, q: float(r[0] * q[1] - r[1] * q[0])
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
END = np.array(I.g(I.U_END, I.DEPTH / 2))
KNOCK = 400.0 * unit([(END - P)[1], -(END - P)[0]])          # folding direction (rearward)
TK = abs(cross(END - P, KNOCK))
R3 = lambda f: [float(f[0]), 0.0, float(f[1])]
step = lambda n: str(S.W / f"{n.replace(' ', '_')}.step")
base = dict(material="7075-T6", h=1.6, converge=True, second_order_linear=1, high_order_optimize=0)      # straight mid-edge nodes: the small pocket arcs broke the curved ones


def flank(right):
    """Contact of the tooth: middle of the engaged flank, and the direction square to it, pointing out of the tooth."""
    c = H.RIGHT if right else H.LEFT
    d = np.linalg.norm(c - P, axis=1)
    k = c[(d > H.TIP + .4) & (d < H.RIM - .2) & (c[:, 1] < P[1])]
    m, t = k.mean(0), unit(k[-1] - k[0])
    n = np.array([-t[1], t[0]])
    n = n if n[0] * (1 if right else -1) > 0 else -n
    return m, n, k


def half():
    m, n, _ = flank(False)
    f = -n * abs(TK / cross(m - P, n))                       # the disc pushes the hook forward, the hook pushes its pin
    toe = fe.box([-330, -14.1, -160], [-300, 0.1, -128], normal=[-0.95, 0, 0.3])
    grip = fe.force(toe, R3(KNOCK / 2))
    return dict(base, name="hd1_half", geometry=step("half right"), h=2.6, curvature=10,
                fix=[fe.fix(fe.cyl([P[0], -11, P[1]], [0, 1, 0], 4.0, tol=.15), "x", cyl=[[P[0], -11, P[1]], [0, 1, 0]]), fe.fix(fe.plane("y", 0.0, tol=.01), "y"),
                     fe.stabilize([-326.0, -8.0, -140.0], "x")],              # the loads balance: this one carries nothing
                loads=[grip, fe.bearing(fe.cyl([Q[0], -11, Q[1]], [0, 1, 0], 3.0, tol=.15), R3(f / 2))])


def half_stop():
    """Down frame: the knock comes from the front (rearward), the dowel stops the heel."""
    v = H.DOWEL - P
    n = unit([v[1], -v[0]])
    n = n if cross(v, n) * cross(END - P, KNOCK) < 0 else -n
    f = n * TK / np.linalg.norm(v)
    c = half()
    c.update(name="hd1_half_stop")
    c["loads"] = [c["loads"][0], fe.bearing(fe.cyl([H.DOWEL[0], -11, H.DOWEL[1]], [0, 1, 0], 3.0, tol=.15), R3(f / 2))]
    return c


# where each bracket case peaks, x z and the half widths y: both meshes are refined there and all along the rib's round on the base plate
HOT = {"down": [(-336.1, -26.4, (0, 3, 4.85))], "down_fwd": [(-331.6, -26.4, (0, 3, 4.85))], "folded": [(-340.6, -8.2, (0, 3, 4.85))],
       "folded_over": [(-337.0, 1.1, (0,))], "stop": []}
MESH = {False: 0.5, True: 0.3}                               # element size at those places, coarse and fine mesh


def spots(name, dense):
    at = [((-323.0, 13.9), 7.6, 2.5), ((-324.8, 9.5), 7.6, 2.5), ((-322.4, -16.5), 4.8, 2.0)]
    at += [((x, z), y, 1.4 if name == "folded" else 2.0) for x, z, ys in HOT[name.replace("_contact", "")] for y in ys]
    return [{"at": [p[0], k * y, p[1]], "r": r * (0.6 if dense else 1.0), "h": MESH[dense]} for p, y, r in at for k in ((1, -1) if y else (1,))] + \
           [{"at": [x, k * 5.2, z], "r": 0.8, "h": MESH[dense] / 2} for x, z in ((-327.4, -20.9), (-335.5, -7.9)) for k in (1, -1)] + \
           [{"at": [-337.0, k * 4.85, 1.1], "r": 1.2, "h": MESH[dense] / 2} for k in (1, -1) if name == "folded_over"]


def bracket(name, folded, right, stop=False, contact=False, dense=False):
    """The bracket carries the lock's push on one flank (or the dowel's on its pad) and the folding pin's. Held only on the face
    that touches the bow, from z 5 up (round the screws); nothing is counted on below, where a knock may lift the plate.
    contact: held under the screw heads and pressed on the bow with one-way contact instead."""
    a = -math.radians(I.FOLD if folded else 0)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    rot = lambda p: P + R @ (np.asarray(p) - P)
    if stop:
        q, d = rot(H.DOWEL), None
        v = q - P
        n = unit([v[1], -v[0]])                              # clockwise: the way the handle goes on folding
        k, f = q + n * 3.35, n * TK / np.linalg.norm(v)
        sel = fe.box([k[0] - 4, -7.1, k[1] - 4], [k[0] + 4, 7.1, k[1] + 4], normal=[-n[0], 0, -n[1]], centroid=True)
    else:
        m, n, pts = flank(right)
        k, n = rot(m), R @ n
        f = n * abs(TK / cross(k - P, n))
        sel = fe.box([k[0] - 2.3, -5, k[1] - 2.3], [k[0] + 2.3, 5, k[1] + 2.3], normal=[-n[0], 0, -n[1]], centroid=True)
    ext = R @ KNOCK * (1 if cross(k - P, f) * cross(R @ (END - P), R @ KNOCK) > 0 else -1)
    pin = ext - f
    F = [fe.force(sel, R3(f)), fe.bearing(fe.cyl([P[0], 0, P[1]], [0, 1, 0], 4.0, tol=.15), R3(pin))]
    if not contact:
        N = M.N
        face = fe.box([-321.5, -24.2, 5.0], [-300, 24.2, 24], normal=[-N[0], 0, -N[1]], centroid=True)
        return dict(base, name=f"hd1_{name}_{'fine' if dense else 'coarse'}", geometry=step("bracket"), fix=[fe.fix(face, "xyz")], loads=F, clamp_skip=1.0,
                    converge=False, refine=spots(name, dense))
    # held as on the bow: under the three screw heads, and pressed on the bow's face with one-way contact, so an edge can lift
    N = M.N
    seats = fe.box([-318.2, -21, 13], [-313, 21, 24.5], normal=[N[0], 0, N[1]], centroid=True, body=0)
    mine = fe.box([-321.5, -24.2, -10.6], [-300, 24.2, 24], normal=[-N[0], 0, -N[1]], centroid=True, body=0)
    bows = fe.box([-321.0, -24.6, -10.1], [-300, 24.6, 24], normal=[N[0], 0, N[1]], centroid=True, body=1)
    return dict(base, name=f"hd1_{name}", geometry=on_bow(), h=2.4, converge=False, fix=[fe.fix(seats, "xyz"), fe.fix(fe.plane("x", -285.0, tol=.01, body=1), "xyz")],
                contacts=[fe.contact(mine, bows)], loads=[dict(k, on=dict(k["on"], body=0)) for k in F],
                peak_in={"box": [[-360, -24.5, -40], [-300, 24.5, 12.5]]}, refine=spots(name, dense))


def kink():
    """Third mesh of bracket_folded_over, 0.08 mm at its peak: the row's "third_mesh" in fe.json (python -c "import fe; fe.fe.solve(fe.kink())")."""
    c = bracket("folded_over", True, False)
    c["name"] = "hd1_folded_over_kink"
    c["refine"] = [{"at": [-337.03, k * 4.85, 1.07], "r": .45, "h": .075} for k in (1, -1)] + [{"at": [-337.0, k * 4.85, 1.1], "r": 1.2, "h": .25} for k in (1, -1)]
    return c


def on_bow():
    """STEP with two solids: 0 the bracket, 1 a block with the bow's inclined face and its lower corner (z -10, then upright to -14)."""
    f = S.W / "bracket_on_bow.step"
    if not f.exists() or f.stat().st_mtime < (S.W / "bracket.step").stat().st_mtime:
        c = [M.face_pt(z, H.FACE_CLR) for z in (23.0, -10.0)]
        q = S.Polygon([*c, (c[1][0], -14.0), (-285.0, -14.0), (-285.0, 23.0)])
        S.start()
        S.occ.importShapes(step("bracket"))
        S.plate(q, -24.5, 24.5)
        S.occ.synchronize()
        assert len(S.occ.getEntities(3)) == 2
        S.gmsh.write(str(f))
        S.gmsh.finalize()
    return str(f)


def cheek():
    m, n, _ = flank(True)
    # folded, cocking: the disc pulls the tooth away from the bar's pin. The flank's friction holds the 3 deg wedge, so the pull runs
    # through that pin; the tooth dowel is 1.2 mm off that line and the tail dowel takes the couple
    F = unit(m - Q) * abs(TK / cross(m - P, unit(m - Q))) / 2
    w = H.NOSE - H.TD
    g = np.array([-w[1], w[0]]) * cross(m - H.TD, F) / float(w @ w)
    y = (H.YC0 + H.YC1) / 2
    return dict(base, name="hd1_cheek", geometry=step("bar cheek left"), h=0.9,
                fix=[fe.fix(fe.cyl([Q[0], y, Q[1]], [0, 1, 0], 3.0, tol=.15), "x", cyl=[[Q[0], y, Q[1]], [0, 1, 0]]),
                     *[fe.stabilize([x, H.YC0, z], "y") for x, z in ((-337.0, -28.5), (-337.0, -37.5), (-296.0, -28.0))],
                     fe.stabilize([float(H.TAIL[0] - 3.0), y, float(H.TAIL[1])], "z")],
                loads=[fe.bearing(fe.cyl([H.TD[0], y, H.TD[1]], [0, 1, 0], 2.0, tol=.15), R3(F - g)),
                       fe.bearing(fe.cyl([H.NOSE[0], y, H.NOSE[1]], [0, 1, 0], 1.5, tol=.15), R3(g))])


def tooth():
    m, n, _ = flank(True)
    d = unit(m - Q)
    F = abs(TK / cross(m - P, d))
    sel = fe.box([m[0] - 2.3, -5.1, m[1] - 2.3], [m[0] + 2.3, 5.1, m[1] + 2.3], normal=R3(n), centroid=True)
    return dict(base, name="hd1_tooth", geometry=step("tooth plate"), h=0.9,
                fix=[fe.fix(fe.cyl([H.TD[0], 0, H.TD[1]], [0, 1, 0], 2.0, tol=.15), "x", cyl=[[H.TD[0], 0, H.TD[1]], [0, 1, 0]]),
                     fe.fix(fe.cyl([H.NOSE[0], 0, H.NOSE[1]], [0, 1, 0], 1.5, tol=.15), "z"),
                     *[fe.stabilize([x, -H.YC0, z], "y") for x, z in ((-338.0, -37.5), (-329.0, -37.5), (-312.0, -29.0))]],
                loads=[fe.force(sel, R3(d * F))])


def lever():
    """105 N (assumed, a hard hand) down the grip on the pad while the bar will not lift: the arm presses on the tail pin."""
    v = unit(H.TAIL - H.PIV)
    n = np.array([-v[1], v[0]])
    n = n if n[1] < 0 else -n                                # away from the tail pin
    k, F = H.TAIL + n * 1.52, 105.0 * unit(I.AX)
    y0, y1 = S.LEV_Y0 + .1, S.LEV_Y0 + .1 + S.LEV_T
    at = lambda c, r, a, b: [[c[0] - r, a, c[1] - r], [c[0] + r, b, c[1] + r]]
    return dict(base, name="hd1_lever", geometry=step("pad lever"), h=0.6, curvature=20,
                fix=[fe.fix(fe.cyl([H.PIV[0], (y0 + y1) / 2, H.PIV[1]], [0, 1, 0], 2.0, tol=.15), "x", cyl=[[H.PIV[0], 0, H.PIV[1]], [0, 1, 0]]),
                     fe.fix(fe.box(*at(k, 0.9, y0 - .1, y1 + .1), normal=R3(-n), centroid=True), "x", rect=[R3(n), [0, 1, 0]]),        # rests on the tail pin
                     fe.fix(fe.box(*at(H.PAD, 4.5, y0 - .01, y0 + .01), centroid=True), "y")],                                       # pad pressed on the recess floor
                loads=[fe.force(fe.box(*at(H.PAD, 8, S.HALF + .1, S.HALF + 3), centroid=True), R3(F))])


CASES = {"lever": lever, "half": half, "half_stop": half_stop, "cheek": cheek, "tooth": tooth,
         **{f"bracket_{n}{t}": lambda n=n, a=a, k=k, **q: bracket(n + ("_contact" if k else ""), *a, **k, **q)
            for n, a in {"down": (False, False), "down_fwd": (False, True), "folded": (True, True), "folded_over": (True, False), "stop": (True, None, True)}.items()
            for t, k in {"": {}, "_contact": {"contact": True}}.items()}}
FINE = {n: (lambda f=f: f(dense=True)) for n, f in CASES.items() if n.startswith("bracket")}


def places(key):
    """MPa at the places the governing peak could hide, bracket only. Clamp line: within 1 mm of the held face, where a rigid hold ends;
    that value comes from the hold, not from the part, and is left out of the peak."""
    from shapely.geometry import Point
    f = np.load(f"C:/PX2work/fe_cache/{key}/fields.npz")
    k = f["body"] == 0
    own = np.zeros(len(f["nodes"]), bool)
    own[np.unique(f["tets"][k])] = True
    x, v = f["nodes"][own], f["vm"][own]
    out, y, z = x[:, [0, 2]] @ M.N - I.FACE_D, np.abs(x[:, 1]), x[:, 2]
    w = S.web2().exterior
    near = (z < 8) & (z > -11) & (x[:, 0] < -330)
    foot = np.zeros(len(x), bool)
    foot[near] = [w.distance(Point(p)) < 1.0 for p in x[near][:, [0, 2]]]
    zone = {"bow's lower corner (z -17 to -5, front of the rib)": (z < -5) & (z > -17) & (out < 2.5) & (y < 8.5),
            "rib's front end on the disc's front lobe (R5)": (z < -14) & (z > -24) & (x[:, 0] > -326.5),
            "rib on the disc, horn of the folded notch": foot & (y > 4.7) & (y < 7.1),
            "rib's R3 round on the base plate, upper end": (y < 10.5) & (z > 12) & (out > 11) & (x[:, 0] > -326) & (z < 17),
            "rib's R3 round on the base plate, sides": (y > 6.9) & (y < 10.5) & (z > 2) & (z <= 12) & (out > 7) & (x[:, 0] > -329),
            "rib's foot at the boss, lower front": (y > 4.8) & (y < 6.2) & (np.hypot(x[:, 0] + 327.3, z + 20.9) < 1.2),
            "counterbore seats and the notch beside the riser": (z > 14) & (y > 9) & (out > 3),
            "clamp line, not counted": (out < 1.0) & (z > -5) & (z < 7) & (y < 21)}
    r = {}
    for n, q in zone.items():
        i = np.flatnonzero(q)[int(np.argmax(v[q]))]
        r[n] = {"MPa": round(float(v[i]), 1), "at": x[i].round(1).tolist()}
    return r


def main(names):
    f = H.HERE / "fe.json"
    for n in names or CASES:
        r = fe.solve(CASES[n]())
        two = n in ("bracket_down", "bracket_down_fwd", "bracket_folded_over")  # u 0.6 or more; the contact case only checks the hold and the clamp line
        if two:                                              # the same case on two meshes, compared place by place
            coarse, r = r, fe.solve(FINE[n]())
            r["change_pct"] = 100 * (float(r.peak_vm) / float(coarse.peak_vm) - 1)
            r["converged"] = abs(r["change_pct"]) <= 5
        s = float(r.peak_vm)
        if n == "lever":
            row = {"key": r["key"], "thumb_105N_MPa": round(s, 1), "u_of_460": round(s / 460, 3), "peak_at": [round(float(v), 1) for v in r.peak_at],
                   "converged": r.converged if r.converged is None else bool(r.converged), "change_pct": None if r["change_pct"] is None else round(float(r["change_pct"]), 1),
                   "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        else:
            row = {"key": r["key"], "knock_55.4Nm_MPa": round(s, 1), "u_knock_of_460": round(s / 460, 3), "u_cocking_23.6Nm_of_338": round(s * 23.6e3 / TK / 338, 3),
               "u_jammed_33.1Nm_of_460": round(s * 33.1e3 / TK / 460, 3), "peak_at": [round(float(v), 1) for v in r.peak_at], "converged": r.converged if r.converged is None else bool(r.converged),
               "change_pct": None if r["change_pct"] is None else round(float(r["change_pct"]), 1), "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        if n.startswith("bracket") and not two:
            row["places"] = places(r["key"])
        if two:
            a, row["places"] = places(coarse["key"]), places(r["key"])
            row["coarse_key"], row["coarse_MPa"] = coarse["key"], round(float(coarse.peak_vm), 1)
            for p, q in row["places"].items():
                q["coarse_MPa"], q["u"] = a[p]["MPa"], round(q["MPa"] / 460, 2)
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[n] = row
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, row, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
