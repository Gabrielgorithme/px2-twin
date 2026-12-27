"""How much of a sideways push on the grip reaches the carriage, today and with the ring; and what it does to the mid arm's rear eye.
Two unit loads on half the lever pair (mirror plane turned by the push: the bar's middle can't move in its own plane), one on the mid arm; then the gaps by hand.
Linear, one mesh each. usage: side_push.py"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
os.environ["PYTHONPATH"] = str(HERE)
import numpy as np
from tools import fe

Z = [0, 0, 1]
MID = [fe.cyl([-54.916, 3.4556, 0], Z, 2.55, tol=.09), fe.cyl([70.4313, -.1777, 0], Z, 1.55, tol=.12)]


def pair(load):
    sel = fe.plane("z", 6.5, tol=.02) if load == "grip" else fe.cyl([0, 0, 0], Z, 1.5, tol=.02)
    return dict(name=f"leverring_side_{load}", geometry={"py": "side_geo:pair", "cache_tag": "side_v1", "args": {}}, material="7075-T6", allowable=460., h=4., curvature=8,
                converge=False, second_order_linear=True, high_order_optimize=0, refine=[dict(at=[0, 0, -3.], r=5., h=.9), dict(at=[-86.4, 0, -8.], r=6., h=.8)],
                fix=[fe.fix(fe.cyl([-86.4, 0, 0], Z, 1.525, tol=.03), "xyz"), fe.fix(fe.plane("z", 6.5, tol=.02), "xy")], loads=[fe.force(sel, [0, 0, 25.])])


def mid():
    return dict(name="leverring_side_mid", geometry={"py": "side_geo:mid", "cache_tag": "side_v1", "args": {}}, material="7075-T6", allowable=460., h=2.5, curvature=8, converge=False,
                second_order_linear=True, high_order_optimize=0, refine=[dict(at=[-54.916, 3.4556, 4.25], r=9., h=.5), dict(at=[70.4313, -.1777, 2.], r=4., h=.8)],
                fix=[fe.fix(MID[0], "xyz"), fe.fix(fe.plane("z", 5.5, tol=.01), "xy")], loads=[fe.force(MID[1], [0, 0, 5.])])


def move(r, x, y, rad):
    f = r.fields()
    k = np.hypot(f["nodes"][:, 0] - x, f["nodes"][:, 1] - y) < rad
    return float(f["disp"][k, 2].mean())


if __name__ == "__main__":
    g, c, m = [fe.solve(q, quiet=True) for q in (pair("grip"), pair("crank"), mid())]
    f, X = m.fields(), m.fields()["nodes"]
    r = np.hypot(X[:, 0] + 54.916, X[:, 1] - 3.4556)
    eye = [round(float(f["vm"][(r > a) & (r < a + .6)].max()), 1) for a in (2.55, 3.0, 3.6, 4.2, 5, 6, 8, 10)]
    out = {"keys": [q["key"] for q in (g, c, m)], "crank per 50 N at the grip, mm": round(move(g, 0, 0, 2), 3), "grip per 50 N at the grip, mm": round(move(g, 131.6, 14, 6), 3),
           "crank per 50 N at the crank, mm": round(move(c, 0, 0, 2), 3), "mid arm at the crank per 10 N, mm": round(move(m, 70.43, -.18, 2), 3),
           "mid arm stress per 10 N by distance from the rear hole's edge (MPa)": eye, "hinge peak per 50 N": round(float(g["peak_vm"]))}
    a, b, km = move(g, 0, 0, 2) / 50, move(c, 0, 0, 2) / 50, 10 / move(m, 70.43, -.18, 2)
    slop, free, L = .05 / 4.3 * 86.4, .1 / 5. * 125.4, 125.4                        # hinge hole's play over its length; 5.1 hole on a 5 pin over 5 mm
    rows = []
    for P in (20, 30, 50, 80, 120):
        for C in (435, 644):
            for name, gap in (("today", 1.05), ("ring", .1)):
                lo, hi = 0., 400.                                                    # the push F on the mid arm: the arms' move less F's own, less the gap, is the mid arm's move
                for _ in range(60):
                    F = (lo + hi) / 2
                    x = max(0., a * P + slop - b * F - gap)
                    need = C * x / L + km * max(0., x - free) + (C * 2.5 / L if x > 0 else 0)
                    lo, hi = (F, hi) if need > F else (lo, F)
                bend = km * max(0., x - free)
                rows.append(dict(push=P, pull=C, shape=name, to_carriage_N=round(F, 1), mid_arm_moves_mm=round(x, 2), bends_eye_with_N=round(bend, 1), eye_MPa=round(bend / 10 * eye[1])))
                print(rows[-1])
    out["rows"] = rows
    print({k: v for k, v in out.items() if k != "rows"})
    (HERE / "side_push.json").write_text(json.dumps(out, indent=1) + "\n", newline="\n")
