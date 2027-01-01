"""TENS-TOPO-SETUP: do plain loads and plain holds, such as Fusion has, give his bar its known stresses? Linear, half bar with a mirror plane, frame B, mm, N, MPa. Simulated on assumed loads.

post_*: knob and screw replaced by a solid post (build.py keep_knob), the pull a plain force on the post's wall (z 20 to 22, so at the cable's height, 21).
names: <shape>_<hold>_<pull N>_<push up N>[_fine].
hole_*: his bar with its real hole: the pull on the hole's wall, its couple as two pushes on the arm's top: reads the hole's edge.
Holds: side: the mount's side faces, y +-10.5, fixed (whole faces). top: its top face under the riser's lip, x -235.6 and behind, fixed.

    python -m docs.tens_topo.simple solve <case> ...   |   table        -> simple.json"""
from __future__ import annotations

import hashlib
import json
import sys

import numpy as np

from docs.dryfire.knob_look import model as M
from docs.tens_topo import build as B

OUT = B.HERE / "simple.json"
D, S = M.D, M.S
SPOTS = M.SPOTS


def geometry(gmsh, kind="post", sha=""):
    occ = gmsh.model.occ
    w = occ.intersect(B.bar(occ), [(3, occ.addBox(-260, B.YM, 0, 90, 60, 40))])[0]
    if kind == "post":
        w = occ.fuse(w, B.keep_knob(occ, 1))[0]
    else:                                                        # the arm's top marked where the knob's foot presses
        disc = occ.addDisk(*S, B.M_TOP, 8.8, 8.8)
        w = [e for e in occ.fragment(w, [(2, disc)])[0] if e[0] == 3]
    occ.synchronize()
    M.one(w, "bar")


def case(name):
    from tools import fe
    kind, hold, pull, up, *fine = name.split("_")                # N a hand: the cable's pull, and a push up (negative: down) at the same place
    f = bool(fine)
    sha = hashlib.sha256(B.BAR.read_bytes()).hexdigest()[:16]
    fix = [fe.fix(fe.plane("y", B.YM, body=0), "y", label="mirror plane")]
    if hold == "side":
        fix.append(fe.fix({"plane": ["y", 10.5], "box": [[-251, 10.4, 13.0], [-224.5, 10.6, 23.5]], "body": 0}, label="side faces"))
    else:
        fix.append(fe.fix({"plane": ["z", 23.0], "box": [[-251, -1, 22.9], [-235.6, 20, 23.1]], "body": 0}, label="top face under the lip"))
    F = np.array([float(pull) * D[0], float(pull) * D[1], float(up)])
    wall = fe.cyl([*S, 0], [0, 0, 1], B.RP, body=0, tol=0.03, centroid=True, box=[[-260, 0, 19.99], [-170, 60, 22.01]])
    if kind == "post":
        loads = [fe.force(wall, F.tolist())]
    else:                                                        # the pull at z 21 = the same on the wall's middle (z 16.15) and a couple, on the top face round the hole
        up = D * 7.7                                             # two patches of the foot, ahead and behind
        bore = {"cyl": [[*S, 0], [0, 0, 1], 6.51], "tol": 0.03, "box": [[-260, 0, 13.95], [-170, 60, 18.45]], "body": 0, "centroid": True}
        loads = [fe.bearing(bore, [float(F[0]), float(F[1]), 0.0])]
        push = float(pull) * (21 - 16.175) / (2 * 7.7)
        loads += [fe.force(fe.plane("z", 19.0, body=0, ball=[float(S[0] + s * up[0]), float(S[1] + s * up[1]), 19.0, 2.2], centroid=True), [0, 0, -s * push]) for s in (1, -1)]
    hs = 0.5 if f else 0.8
    return dict(name=f"TTS_{name}", h=2.6, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, fix=fix, loads=loads,
                material={"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0},
                refine=[dict(at=list(a), r=2.0, h=hs) for a, _ in SPOTS.values()] + [dict(at=[-219.9, 11.8, 17.3], r=1.7, h=0.25 if f else 0.35), dict(at=[-189.73, 23.06, 18.0], r=1.2, h=0.3), dict(at=[*S, 19.0], r=9.0, h=1.0)]
                + ([dict(at=[*S, 18.4], r=7.6, h=0.5 if f else 0.7)] if kind == "hole" else []),
                peak_in={"box": [[-230, 8, 8], [-170, 53, 24]], "body": 0},
                geometry={"py": "docs.tens_topo.simple:geometry", "cache_tag": "s1", "args": dict(kind=kind, sha=sha)})


def zones(X):
    """knob_b/ring.py's own places, with the knob's region left out of them."""
    x, y, z = X.T
    r = np.hypot(x - S[0], y - S[1])
    near = (x > -226) & (x < -213.5) & (y > 8) & (y < 24) & ~((abs(y - 10.5) < 0.6) & (x < -224))
    return {"low rear edge": near & (z < 18.6) & (x > -222.5), "corner, middle height": near & (z >= 18.6) & (z < 21) & (x > -222.5), "rear corner, top": near & (z >= 21) & (x < -217) & (x > -222.5),
            "arm's root": (x > -218) & (x < -184) & (y > 15) & (y < 27) & (z > 17.95) & ~(near & (z < 18.6)) & (r > 11.5), "middle": (x > -213.5) & (x < -190) & (y < 15), "hole's upper edge": (r < 7.6) & (z > 17.9) & (z < 18.95)}


def vm(s):
    a, b, c, d, e, f = np.moveaxis(s, -1, 0)
    return np.sqrt(0.5 * ((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2) + 3 * (d * d + e * e + f * f))


def solve(name):
    from tools import fe
    r = fe.solve(case(name), where="winder", timeout_s=1500, quiet=True)
    a = r["reaction_audit"]
    print(name, r["key"], r["n_nodes"], round(r["solve_s"]), "s", a.get("equilibrium_error_pct"), r["reactions"], r["warnings"][:2], flush=True)


KNOWN = {                                                        # MPa at 5050 N, level; where each comes from
    "rear corner, top": (322, "contact solve, knob_b/results.json P_fine"), "low rear edge": (270, "glued ring model at once, 5050 N, Bown_fine; the contact solve reads 259"),
    "arm's root": (277, "P_fine"), "middle": (190, "P_fine"), "hole's upper edge": (263, "knob_mesh/edge.json")}
RING = {"low rear edge": 0.881 * 460, "rear corner, top": 0.752 * 460}         # knob_b/ring.json Bown_fine, 2 % damping, the worst of level and 0.5 degree down
CASES = {"dry fire, level": (5050, 0), "dry fire, cable 0.5 deg up": (5050, 44), "dry fire, cable 0.5 deg down": (5050, -44), "dry fire, ringing, arm swings up": (5050, 160), "dry fire, ringing, arm swings down": (5050, -60), "shot, ringing": (1520, 140)}


def row(name):
    from tools import fe
    from tools.fe.case import settings
    f = np.load(settings()["cache"] / fe.case_key(case(name)) / "fields.npz")
    X, v = f["nodes"], vm(f["stress"])
    knob = (np.hypot(*(X[:, :2] - S).T) < 8.4) & (X[:, 2] > (19.5 if name.startswith("post") else 18.9))
    o = {k: round(float(v[m].max()), 1) for k, m in zones(X).items() if name.startswith("hole") or not k.startswith("hole")}
    return o | dict(sink_mm=round(float(-f["disp"][knob][:, 2].mean()), 3), nodes=len(X))


def table(names):
    o = dict(label="simulated, linear, on assumed loads; highest von Mises, MPa", known={k: dict(MPa=v, source=q) for k, (v, q) in KNOWN.items()}, ringing_target_MPa={k: round(v) for k, v in RING.items()}, against_known_pct={}, solves={})
    for n in names:
        o["solves"][n] = r = row(n)
        if "_5050_0" in n:
            o["against_known_pct"][n] = {k: round(100 * (r[k] / v - 1), 1) for k, (v, _) in KNOWN.items() if k in r}
    OUT.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in o["against_known_pct"].items():
        print(k, v)
    for k, v in o["solves"].items():
        print(k, v)


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2:])
    else:
        for q in sys.argv[2:]:
            solve(q)
