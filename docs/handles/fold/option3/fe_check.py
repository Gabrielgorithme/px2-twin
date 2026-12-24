"""HANDLE-DESIGN-3: CalculiX check of the metal in both positions (7075, yield 460 MPa, target u 0.85). Load: the concept's
400 N knock at the grip end, 55.4 N m about the folding pin (assumed, once). Cocking is 21.5 to 23.6 N m, a jammed lever 35.2:
the parts are linear, so those are the same picture times 0.43 and 0.64.
  half_rear     lowered, knocked rearward: the bar presses the far wall of its slot (left half, half the load)
  half_unfold   folded, pulled open (cocking's direction): the bar presses the near wall
  half_tail     folded, knocked further: the tail lands on the cover
  *_corner      the same case, refined at the neck under the bow's lower corner instead of at the highest peak
  cover_down / cover_folded   the bar presses the wheel's lower / second notch; back face held
  cover_plate   cover_down again, held only by the three screw seats and the strip along the top edge that it tips about
Two meshes each. Run: python docs/handles/fold/option3/fe_check.py [names] -> fe_check.json (solves on Winder, cached)
"""
import json
import math
import sys
import time

import numpy as np

import build as B
import interface as I
import mechanisms as M
from tools import fe

P, D, Q = B.P, B.D, B.Q
KNOCK = 400.0
CORNER = [[-318, 0, -29], [-304, 13, -17]]                          # the neck under the bow's lower corner
SY, FAT = 460.0, 338.0
cross = lambda r, q: float(r[0] * q[1] - r[1] * q[0])
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
END = np.array(I.g(I.U_END, 21))


def flat(k, n, y0, y1, half):
    """The flat wall through k with normal n: a cylinder of 600 mm radius, 2 x half long."""
    c = np.asarray(k) - n * 600.0
    return {**fe.cyl([c[0], 0, c[1]], [0, 1, 0], 600.0, tol=0.03),
            **fe.box([k[0] - half, y0, k[1] - half], [k[0] + half, y1, k[1] + half], centroid=True)}


def handle_loads(sign, share):
    """Knock at the grip end (sign +1 folding, -1 unfolding), through the two grip screws."""
    v = END - P
    f = sign * KNOCK * share * np.array([v[1], -v[0]]) / np.linalg.norm(v)
    h1, h2 = (np.array(h) for h in B.GRIP_SCREWS)
    k = float((END - h1) @ (h2 - h1)) / float((h2 - h1) @ (h2 - h1))
    return [(h2, f * k), (h1, f * (1 - k))], sum(cross(h - P, q) for h, q in ((h2, f * k), (h1, f * (1 - k))))


def half(name, sign, tail=False):
    grip, mom = handle_loads(sign, 0.5)
    loads = [fe.force(fe.cyl([h[0], 0, h[1]], [0, 1, 0], 2.15, tol=0.12), [q[0], 0, q[1]]) for h, q in grip]
    if tail:
        c = np.array(B._t(2.0, 9.0))
        n = unit(np.array(B._t(2.0, 10.0)) - c)                     # out of the cover, into the tail
        F = -mom / cross(c - P, n)
        assert F > 0
        loads.append(fe.force(flat(c, -n, 6.1, 10.0, 2.4), [F * n[0], 0, F * n[1]]))
    else:
        c = P + D * B.RC
        F = -mom / cross(c - P, Q)
        s = math.copysign(1, F)
        loads.append(fe.force(flat(c + Q * 3.03 * s, -Q * s, 6.1, 11.1, 2.6), [F * Q[0], 0, F * Q[1]]))
    print(name, "force on this half", round(F), "N")
    fix = [fe.fix(fe.cyl([P[0], 0, P[1]], [0, 1, 0], 4.0, tol=0.15), "x", cyl=[[P[0], 0, P[1]], [0, 1, 0]]),
           fe.fix(fe.plane("y", 0.0), "y"), fe.stabilize([float(END[0]), 0, float(END[1])], "x")]
    return dict(name=f"hd3_{name}", geometry=str(B.OUT / "half_left.step"), material="7075-T6", fix=fix, loads=loads, h=2.4, curvature=20, second_order_linear=1, high_order_optimize=0, converge=True)


def rot(v, a):
    c, s = math.cos(math.radians(-a)), math.sin(math.radians(-a))
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def cover(name, folded, plate=False):
    sign = -1 if folded else 1
    grip, mom = handle_loads(sign, 1.0)
    F = -mom / cross(D * B.RC, Q)                                     # the hub's push on the bar, along Q
    s = -math.copysign(1, F)                                          # the bar presses the flank on this side
    r = 18.9                                                          # middle of the 4 mm that touch
    k = D * r + Q * s * (3.0 - B.K * (B.RC + 3 - r) + 0.005)
    w = math.radians(B.WEDGE)
    n = Q * s * math.cos(w) - D * math.sin(w)                         # into the hub, square to the flank
    f = n * (abs(mom) / abs(cross(k, n)))
    a = I.FOLD if folded else 0.0
    kb, nb, fb, ext = P + rot(k, a), rot(n, a), rot(f, a), rot(sum(q for _, q in grip), a)
    pin = ext - fb
    print(name, "lock force", round(float(np.linalg.norm(f))), "N, pin", round(float(np.linalg.norm(pin))), "N")
    loads = [fe.force(flat(kb, -nb, -6.1, 6.1, 2.2), [fb[0], 0, fb[1]]),
             fe.bearing(fe.cyl([P[0], 0, P[1]], [0, 1, 0], 4.0, tol=0.05), [pin[0], 0, pin[1]])]
    if plate:
        seat = [{**flat(M.face_pt(I.M6_Z, 8.0), B.SN, y - 5.9, y + 5.9, 5.0)} for y in I.M6_Y]
        fix = [fe.fix(seat, "xyz"), fe.fix(flat(M.face_pt(20.3, 0.0), -B.SN, -24, 24, 1.6), "xyz")]
    else:
        fix = [fe.fix(flat(M.face_pt(8.0, 0.0), -B.SN, -24, 24, 15.5), "xyz")]
    return dict(name=f"hd3_{name}", geometry=str(B.OUT / "cover.step"), material="7075-T6", fix=fix, loads=loads, h=1.8, converge=True)


CASES = {"half_rear": lambda: half("half_rear", 1), "half_unfold": lambda: half("half_unfold", -1), "half_tail": lambda: half("half_tail", 1, True),
         "cover_down": lambda: cover("cover_down", False), "cover_folded": lambda: cover("cover_folded", True), "cover_plate": lambda: cover("cover_plate", False, True)}

for _n in ("half_rear", "half_unfold", "half_tail"):
    CASES[_n + "_corner"] = lambda f=CASES[_n], n=_n: {**f(), "name": f"hd3_{n}_corner", "peak_in": {"box": CORNER}}


def main():
    f = B.HERE / "fe_check.json"
    for n in sys.argv[1:] or CASES:
        c = CASES[n]()
        for left in (2, 1, 0):
            try:
                r = fe.solve(c)
                break
            except fe.FEError as err:                                 # the queue folder is briefly locked now and then
                if not left or "Permission denied" not in str(err):
                    raise
                time.sleep(10)
        row = {"key": r["key"], "peak_vm_MPa": round(float(r.peak_vm), 1), "u_knock": round(float(r.peak_vm) / SY, 3),
               "u_cocking_fatigue_23.6Nm": round(float(r.peak_vm) * 23.6 / 55.4 / FAT, 3), "peak_at_B": [round(float(v), 1) for v in r.peak_at],
               "converged": bool(r.converged), "change_pct": (round(float(r["change_pct"]), 1) if r.get("change_pct") is not None else None), "max_disp_mm": round(float(r["max_disp"]), 3),
               "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        print(n, row, flush=True)
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[n] = row
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
