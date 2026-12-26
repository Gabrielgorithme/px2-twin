"""HANDLE-DESIGN-6: forces in the pins, the key, the stop and the seat (plane statics of rigid parts, hand calc.) -> loads.json

Load cases: the knock, 400 N at the grip end in any of 72 directions (assumed, once; 55.4 N m about option 2's folding pin); cocking, the lever pulled
square, scaled to 120 N; the lever jammed, 120 N at the worst angle. Forces in N in frame B, moments in N m.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/loads.py
"""
import json
import math

import numpy as np

from links import A0, B0, A, B, D, FN, HERE, I, SEAT, TOP_Z, U, V, TW, cr, loc, pose, pt_on_bow, unit

END = np.array(I.g(I.U_END, 21))
KNOCK = 400.0
STOP = [np.array([x, TOP_Z]) for x in (-310.5, -294.0)]                     # the bow body's flat presses on the bones' top, at its rear or front end
HOOK = np.array(loc(23.3, D["bar"][2]))                              # middle of the lip under the second bar
HOOK_N = unit(V + U * TW)                                          # the lip's push on the bar, square to its wedge


def key_r():
    """middle of the flank that carries, from pin B"""
    return (max(D["cam_in"] + D["horn_foot_r"], D["key_tip"] + 0.93 * D["key_corner_r"]) + D["cam_out"] - 0.5) / 2


def stroke():
    J = json.loads((HERE.parent / "interface.json").read_text(encoding="utf-8"))
    st = np.array([q for q in J["stroke_alpha_deg_hand_N"] if q[1] > 5])
    return st[:, 0], st[:, 1] * 120.0 / st[:, 1].max()


def solve(s, p, F):
    """Force F at p on the handle (bow frame, s 0 or 1). A0, B0: forces ON THE BOW piece at these pins; A: on the handle at A; FB0: on the long links
    at B0; key: moment of the key about B over its arm, + when the key pushes the long links counter-clockwise."""
    p, F = np.asarray(p, float), np.asarray(F, float)
    a, b = pt_on_bow(A, s), pt_on_bow(B, s)
    ua, ub = unit(A0 - a), unit(B0 - b)
    zero = np.zeros(2)
    if s == 0:                                                   # two pulls in the links and either the bow's flat (down on the bones) or the tongue's lip (up on the bar)
        for q, n, m in [(HOOK, HOOK_N, "tongue")] + [(q, np.array([0.0, -1.0]), "stop") for q in STOP]:
            y = np.linalg.solve(np.array([[ua[0], ub[0], n[0]], [ua[1], ub[1], n[1]], [cr(a, ua), cr(b, ub), cr(q, n)]]), -np.array([*F, cr(p, F)]))
            if y[2] >= 0:
                return dict(mode=m, stop=y[2] if m == "stop" else 0.0, tongue=y[2] * (m == "tongue"), A0=-y[0] * ua, B0=-y[1] * ub, A=y[0] * ua, Bh=y[1] * ub, FB0=y[1] * ub, key=0.0, seat=zero)
    else:                                                        # short link on its seat
        y = np.linalg.solve(np.array([[ub[0], 1, 0], [ub[1], 0, 1], [cr(b, ub), -a[1], a[0]]]), -np.array([*F, cr(p, F)]))
        FA = y[1:]                                               # on the handle at A; the link gets -FA there, the seat pushes it back
        n, q = -FN, (SEAT[0] + SEAT[1]) / 2
        S = cr(a - A0, FA) / cr(q - A0, n)
        if S >= 0:
            return dict(mode="seat", stop=S, A0=-(FA - S * n), B0=-y[0] * ub, A=FA, Bh=y[0] * ub, FB0=y[0] * ub, key=0.0, tongue=0.0, seat=-S * n)
    fa = -cr(p - B0, F) / cr(a - B0, ua)                         # the key makes handle and long links one body, turning about B0
    FB0 = -(F + fa * ua)
    m = cr(B0 - b, FB0)                                          # about B: FB0 on the long links, held by the key
    return dict(mode="key", stop=0.0, A0=-fa * ua, B0=-FB0, A=fa * ua, Bh=None, FB0=FB0, key=-m / key_r(), tongue=0.0, seat=zero)


def cases():
    out = {}
    for s, nm in ((0, "down"), (1, "folded")):
        for t in range(0, 360, 5):
            out[f"knock {nm} {t}"] = (s, pt_on_bow(END, s), KNOCK * np.array([math.cos(math.radians(t)), math.sin(math.radians(t))]))
    al, h = stroke()
    for i, (q, f) in enumerate(zip(al, h)):
        out[f"cocking {i}"] = (1, I.lever_hand(q), -I.pull_dir(q) * f)
        out[f"jammed {i}"] = (1, I.lever_hand(q), -I.pull_dir(q) * 120.0)
    return out


def table():
    return {k: solve(*v) for k, v in cases().items()}


ROOT = np.array([-322.0, 3.0])                                    # middle of the ears' foot
foot = lambda r: float(cr(A0 - ROOT, r["A0"]) + cr(B0 - ROOT, r["B0"]) + cr((SEAT[0] + SEAT[1]) / 2 - ROOT, r["seat"])) / 1e3

if __name__ == "__main__":
    T, o = table(), {}
    nn = lambda v: float(np.linalg.norm(v))
    for g in ("knock down", "knock folded", "cocking", "jammed"):
        q = {k: v for k, v in T.items() if k.startswith(g)}
        w = lambda f: (lambda k: [round(f(q[k]), 1), k])(max(q, key=lambda k: abs(f(q[k]))))
        o[g] = {"key_N": w(lambda r: r["key"]), "tongue_N": w(lambda r: r["tongue"]), "stop_or_seat_N": w(lambda r: r["stop"]), "A0_N": w(lambda r: nn(r["A0"])), "B0_N": w(lambda r: nn(r["B0"])), "A_N": w(lambda r: nn(r["A"])),
                "foot_moment_most_Nm": max([round(foot(r), 1), k] for k, r in q.items()), "foot_moment_least_Nm": min([round(foot(r), 1), k] for k, r in q.items()), "carried_by": sorted({r["mode"] for r in q.values()})}
    (HERE / "loads.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=0))
    print("arm to option 2's pin", nn(END - np.array(I.PIVOT)), "to B0", nn(END - B0), "to B", nn(END - B))
