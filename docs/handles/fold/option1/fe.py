"""HANDLE-DESIGN-1: CalculiX solves of the finished shapes (STEP of shape.py), on Winder, two meshes each. Writes fe.json.

Load: the 400 N knock at the grip end (assumed), once, no yield; cocking is the same case scaled to 23.6 N m (21.5 + the bow's weight),
a jammed lever 33.1 N m. The parts are linear, so one solve gives all three.
  half          one handle half: knock rearward with the grip down, held by bar pin and folding pin. Turned round it is the folded
                handle pulled open (cocking): same holes, load reversed, same stresses.
  half_stop     folded, knocked further: the stop dowel alone holds it (hook not in)
  bracket_*     bow bracket: down (hook's far flank), down_fwd (near flank), folded (near flank: cocking), folded_over (far flank), stop (dowel)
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


def bracket(name, folded, right, stop=False):
    """The bracket carries the lock's push on one flank (or the dowel's on its pad) and the folding pin's; held on the bow's face."""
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
    N = M.N
    face = fe.box([-330, -24.2, -8], [-300, 24.2, 24], normal=[-N[0], 0, -N[1]], centroid=True)
    return dict(base, name=f"hd1_bracket_{name}", geometry=step("bracket"), fix=[fe.fix(face, "xyz")],
                loads=[fe.force(sel, R3(f)), fe.bearing(fe.cyl([P[0], 0, P[1]], [0, 1, 0], 4.0, tol=.15), R3(pin))])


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


CASES = {"half": half, "half_stop": half_stop, "cheek": cheek, "tooth": tooth,
         "bracket_down": lambda: bracket("down", False, False), "bracket_down_fwd": lambda: bracket("down_fwd", False, True),
         "bracket_folded": lambda: bracket("folded", True, True), "bracket_folded_over": lambda: bracket("folded_over", True, False),
         "bracket_stop": lambda: bracket("stop", True, None, True)}


def off_edge(key):
    """Highest stress away from the drawn sharp step where the rib stands on the disc: {mm from the step: MPa}."""
    from shapely.geometry import Point
    f = np.load(f"C:/PX2work/fe_cache/{key}/fields.npz")
    x, v, w = f["nodes"], f["vm"], S.web2().exterior
    r = np.hypot([w.distance(Point(a, b)) for a, b in x[:, [0, 2]]], np.abs(np.abs(x[:, 1]) - H.DISC / 2))
    return {d: round(float(v[r >= d].max()), 1) for d in (0.25, 0.5, 1.0)}


def main(names):
    f = H.HERE / "fe.json"
    for n in names or CASES:
        r = fe.solve(CASES[n]())
        s = float(r.peak_vm)
        row = {"key": r["key"], "knock_55.4Nm_MPa": round(s, 1), "u_knock_of_460": round(s / 460, 3), "u_cocking_23.6Nm_of_338": round(s * 23.6e3 / TK / 338, 3),
               "u_jammed_33.1Nm_of_460": round(s * 33.1e3 / TK / 460, 3), "peak_at": [round(float(v), 1) for v in r.peak_at], "converged": bool(r.converged),
               "change_pct": round(float(r["change_pct"]), 1), "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        if n == "bracket_folded_over":
            row["MPa_by_mm_from_the_sharp_step"] = off_edge(r["key"])
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[n] = row
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, row, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
