"""DRYFIRE-PARTS: the Tensioner's rear corner alone, linear, to compare its shapes (small linear solves, Winder's short lane).

Same half part, supports and total load as tens.py; the joint is replaced by the old load model of docs/tens_resolve/cases.py (cosine
bearing on the slot wall plus the couple of the cable's height), which the corner does not notice.

    python -m docs.dryfire.parts.root <name> ...      -> root.json      name: see CASES; ":f" = second density, ":t" = finer at the wing root's top"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.parts import geom as G
from docs.dryfire.parts.tens import D, top

HERE = Path(__file__).resolve().parent
S = lambda **c: dict(rs=4.05, rn=13.0, drop=2.0, corner=c)  # noqa: E731
CASES = {"cad": dict(plain=True), "cad_mine": dict(plain=True, corner=dict(R=3.25)), "r325": S(R=3.25), "r6": S(R=6.0, dip=0.5), "r7": S(R=7.0, dip=0.6),
         "r6c3": S(R=6.0, dip=0.5, rcove=3.0), "r6c3e25": S(R=6.0, dip=0.5, rcove=3.0, r_edge=2.5), "r6c3e35": S(R=6.0, dip=0.5, rcove=3.0, r_edge=3.5), "r6c4e3": S(R=6.0, dip=0.5, rcove=4.0, r_edge=3.0), "r6c3e2": S(R=6.0, dip=0.5, rcove=3.0, r_edge=2.0), "r6c4": S(R=6.0, dip=0.5, rcove=4.0), "r7d4c3": S(R=7.0, dip=0.4, rcove=3.0), "r7d8c3": S(R=7.0, dip=0.8, rcove=3.0), "r6c3d1": S(R=6.0, dip=1.0, rcove=3.0), "r6c4n14d3": dict(rs=4.05, rn=14.0, drop=3.0, corner=dict(R=6.0, dip=0.5, rcove=4.0)), "r8c4": S(R=8.0, dip=0.7, rcove=4.0), "r7c4": S(R=7.0, dip=0.5, rcove=4.0), "r6c5": S(R=6.0, dip=0.5, rcove=5.0), "r6c4l1": S(R=6.0, dip=0.5, rcove=4.0, low=1.0), "r6c4l2": S(R=6.0, dip=0.5, rcove=4.0, low=2.0), "r5c4": S(R=5.0, dip=0.5, rcove=4.0), "r6d8c4": S(R=6.0, dip=0.8, rcove=4.0), "a": S(R=6.0, dip=0.45, rcove=4.0, low=1.0), "b": S(R=6.0, dip=0.55, rcove=4.0, low=1.5), "c": S(R=5.0, dip=0.4, rcove=4.0, low=1.2), "p": dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, corner=dict(R=6.0, dip=0.5, rcove=4.0)), "p1": dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, corner=dict(R=6.0, dip=0.5, rcove=4.0, low=0.5)), "p2": dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, corner=dict(R=6.0, dip=0.5, rcove=4.0, r_edge=2.0)), "p3": dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, corner=dict(R=6.0, dip=0.5, rcove=3.5, low=0.7)), "p4": dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, corner=dict(R=6.0, dip=0.5, rcove=4.0, r_edge=1.2, low=1.0)), "r7c3": S(R=7.0, dip=0.6, rcove=3.0), "r6c3e1": S(R=6.0, dip=0.5, rcove=3.0, r_edge=0.8), "r6e1": S(R=6.0, dip=0.5, r_edge=1.0), "r6e2": S(R=6.0, dip=0.5, r_edge=2.0)}

P6 = lambda R=6.0, dip=0.5, r_edge=1.2, last=False, **u: dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, relief=0.6, top_r=4.0,  # noqa: E731
                                                  corner=dict(R=R, dip=dip, r_edge=r_edge, **(dict(last=True) if last else {}), under=dict(dict(slope=0.6, Rc=4.0, rise=0.35), **u)))
CASES |= {"v3": P6(r_edge=1.0), "z2": P6(r_edge=1.0, zt=17.88, slope=0.5), "z4": P6(r_edge=1.0, zt=17.88, slope=0.5, dip=0.7), "e0": P6(r_edge=0, zt=17.88, slope=0.5)}


Q6 = lambda R=6.0, dip=0.5, r_edge=0, **u: dict(rs=4.05, rn=14.0, drop=4.0, blend=8.0, relief=0.6, top_r=4.0, rtop=1.0, post=True,  # noqa: E731
                                        corner=dict(R=R, dip=dip, r_edge=r_edge, under=dict(dict(slope=0.5, Rc=4.0, rise=0.35, zt=17.88), **u)))
CASES |= {"w6": Q6(), "w8d1": Q6(8.0, 1.0), "w8d15": Q6(8.0, 1.5), "w10d15": Q6(10.0, 1.5), "w10d2": Q6(10.0, 2.0), "w10d1": Q6(10.0, 1.0), "w12d1": Q6(12.0, 1.0), "w12d15": Q6(12.0, 1.5),
          "w12d15s": Q6(12.0, 1.5, slope=0.7), "w12d15r": Q6(12.0, 1.5, rise=0.25), "w14d15": Q6(14.0, 1.5), "w8a": Q6(8.0, 1.0, rise=0.5), "w8b": Q6(8.0, 1.0, rise=0.7), "w8c": Q6(8.0, 1.0, rise=0.5, slope=0.8), "w8e": Q6(8.0, 1.0, rise=0.6, slope=0.8, zt=17.7), "w8f": Q6(8.0, 1.2, rise=0.6, slope=0.6, Rc=5.0), "w14d2": Q6(14.0, 2.0), "w16d25": Q6(16.0, 2.5), "w14d25": Q6(14.0, 2.5), "w14d32": Q6(14.0, 3.2), "w18d35": Q6(18.0, 3.7), "m1": Q6(8.0, 1.0, slope=0.8, zt=17.6, meet=1.2, up=0.03), "m2": Q6(8.0, 1.0, slope=0.8, zt=17.6, rise=0.45, meet=1.2, up=0.03),
          "m3": Q6(8.0, 1.0, slope=0.8, zt=17.6, meet=0.8, up=0.05), "m4": Q6(8.0, 1.0, slope=0.8, zt=17.6, meet=1.2, up=-0.03)}


X4 = lambda R, dip, **u: dict(Q6(R, dip, **u), rtop=0.0, zc=21.0)  # noqa: E731    session 4: 45 deg edge at the slot, cable 1 mm higher
CASES |= {"x6d05": X4(6.0, 0.5), "x8d1": X4(8.0, 1.0), "x7d07": X4(7.0, 0.7), "x12d15": X4(12.0, 1.5), "x10d15": X4(10.0, 1.5), "x10d1": X4(10.0, 1.0), "x12d2": X4(12.0, 2.0), "x14d2": X4(14.0, 2.0), "x14d25": X4(14.0, 2.5)}


Y7 = lambda blend=5.0, **k: dict(dict(rs=5.05, rn=15.0, rc=12.0, drop=4.0, blend=blend, relief=0.6, relief_y=21.0, top_r=4.0, chamb=0.5, post=True, zc=21.0,  # noqa: E731    the s7 shape; :a :b :c = three sizes at the wing's front edge
                                 corner=dict(R=8.0, dip=1.0, r_edge=0, under=dict(slope=0.5, Rc=4.0, rise=0.35, zt=17.88))), **k)
CASES |= {"y5": Y7(), "y5n": Y7(topc=False), "y5m": Y7(topc=False, mid_r=0.75), "y5h": Y7(topc=False, mid_r=0.75, nohole=True)}       # nohole: the empty d 1.6 hole left out
# DRYFIRE-PARTS-SLIM: underside at z 8.5 (whole part 14.5 high), no pocket; rise = the wing's top above today's z 18, zc = the cable's height
Z14 = lambda rise, zc, **k: Y7(**dict(dict(topc=False, mid_r=0.75, nohole=True, drop=1.9, relief=0.0, rise=rise, zc=zc), **k))  # noqa: E731
CASES |= {"q0c21": Z14(0.0, 21.0), "q1c21": Z14(1.0, 21.0), "q1c22": Z14(1.0, 22.0), "q2c22": Z14(2.0, 22.0), "q2c23": Z14(2.0, 23.0)}
CASES |= {"q1m95": Z14(1.0, 21.0, mid_r=0.95), "q1c205": Z14(1.0, 20.5), "q05c21": Z14(0.5, 21.0)}
# still slimmer: underside at z 9.0 (14.0 high), nose R14
CASES |= {"q3": Z14(1.0, 21.0, drop=1.4, rn=14.0, blend=8.0, rc=11.0), "q4": Z14(1.0, 21.0, drop=1.4), "q5": Z14(1.0, 21.0, drop=1.4, rn=14.0, blend=5.0, rc=11.0)}
FRONT_H = {"a": 0.8, "b": 0.42, "c": 0.25, "m": 0.4, "n": 0.25}       # :m :n = the plate's middle and the root's rear end finer


def build(gmsh, post=False, zc=20.0, **p):
    """post: a solid post fills the slot under the cable and takes its pull at the cable's own height (z 20), so the load on the root is
    exact. The older rows' couple of forces, on patches cut by the slot, tilts the wing too far and hides the corner's lower edge."""
    w = G.wing(gmsh, **p)
    if post:
        occ = gmsh.model.occ
        w, _ = occ.fuse(w, [(3, occ.addCylinder(G.F[0], G.F[1], G.Z_BOT - p["drop"] + 1.0, 0, 0, zc + 1.8 - G.Z_BOT + p["drop"] - 1.0, 5.6))])
        occ.synchronize()
        if len(w) != 1:
            raise RuntimeError(f"post {w}")


def case(name, p, h=0.35, Ts=5050.0, h_root=0.0, tip=False):
    from tools import fe
    zb = G.Z_BOT - p.get("drop", 0.0)
    rs = p.get("rs", 3.05)
    zm = 0.5 * (zb + 1 + 17.0)
    K = G.F
    ct, cb = K + (rs + 1.5) * D, K - (rs + 1.5) * D
    P = Ts * (20.0 - zm) / (2 * (rs + 1.5))
    d3 = [D[0], D[1], 0.0]
    c = dict(name=name, geometry={"py": "docs.dryfire.parts.root:build", "args": p, "cache_tag": "r6" if (p.get("corner") or {}).get("r_edge", 1.5) else "r9"}, material="7075-T6", h=2.0, curvature=0, clamp_skip=1.4, converge=False,
                second_order_linear=1, high_order_optimize=0, peak_in={"box": [[-223.5, 10.3, 14.5], [-215, 18, 23.1]]},
                refine=[dict(at=[-220.0, 10.6, 17.5], r=1.0, h=h), dict(at=[-219.7, 12.2, 22.2], r=1.8, h=h)][: 2 if p.get("zc") else 1] * tip + [dict(at=[-215.8, 20.2, 18.2], r=1.2, h=h_root)] * bool(h_root) + [dict(at=[-218.9, 12.5, 18.6], r=3.0, h=h), dict(at=[-216, 13, 17.5], r=7.0, h=1.0), dict(at=[K[0], K[1], 14.0], r=9.0, h=1.2)],
                fix=[fe.fix(fe.plane("y", G.Y_SYM), "y"), fe.fix({"plane": ["y", 10.5], "box": [[-251, 10.4, 13.0], [-224.5, 10.6, 23.5]]})],
                loads=[fe.bearing({"box": [[K[0] - rs - 0.4, K[1] - rs - 0.4, zb + 0.5], [K[0] + rs + 0.4, K[1] + rs + 0.4, 17.55]], "normal": [-D[0], -D[1], 0.0]}, [Ts * v for v in d3]),
                       fe.force({"plane": ["z", 18.0], "ball": [ct[0], ct[1], 18.0, 2.5]}, [0, 0, -P]), fe.force({"plane": ["z", zb], "ball": [cb[0], cb[1], zb, 2.5]}, [0, 0, P])])
    if p.get("post"):
        c["loads"] = [fe.bearing({"box": [[K[0] - 6, K[1] - 6, p.get("zc", 20.0) - 1.79], [K[0] + 6, K[1] + 6, p.get("zc", 20.0) + 1.79]], "normal": [-D[0], -D[1], 0.0], "centroid": True}, [Ts * v for v in d3])]
    return c


def main():
    from tools import fe
    out = HERE / "root.json"
    for a in sys.argv[1:]:
        n, *f = a.split(":")
        c = case(("DPR4_" if n[0] == "x" and f else "DPR_") + a.replace(":", "_"), CASES[n], 0.2 if f == ["f"] else 0.35, h_root=0.35 if f == ["t"] else 0.0, tip=f == ["f"])
        if f and f[0] in FRONT_H:
            c["refine"] = [dict(at=[-190.2, 23.0, 17.55], r=1.8, h=FRONT_H[f[0]]), dict(at=[-218.9, 12.5, 18.6], r=3.0, h=0.7), dict(at=[-190.5, 24.0, 12.5], r=5.0, h=1.2)] + c["refine"][-1:]
            if f[0] in "mn":
                c["refine"] += [dict(at=[-202.5, 3.8, 18.9], r=2.0, h=FRONT_H[f[0]]), dict(at=[-215.0, 21.4, 18.4], r=1.8, h=FRONT_H[f[0]])]
        r = fe.solve(c, where="winder", quiet=False, timeout_s=1500)
        g = r.fields()
        X = g["nodes"]
        m = (X[:, 0] > -223.5) & (X[:, 0] < -215) & (X[:, 1] > 10.05) & (X[:, 1] < 18) & (X[:, 2] > 14.5)
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[a] = dict(key=r["key"], shape=CASES[n], label="simulated, linear", n_nodes=r["n_nodes"], Ts_N=5050.0, equilibrium_ok=r["reaction_audit"]["equilibrium_ok"], corner_MPa=top(X, g["vm"], m, 4, 1.2),
                    front_edge_MPa=top(X, g["vm"], (X[:, 0] > -194) & (X[:, 1] > 19) & (X[:, 1] < 30), 4, 0.8),
                    root_rear_MPa=top(X, g["vm"], (X[:, 0] < -211) & (X[:, 1] > 19) & (X[:, 1] < 25), 3, 0.8),
                    whole_root_MPa=top(X, g["vm"], (X[:, 1] < 21) & (X[:, 0] > -223.5), 5))
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, r["n_nodes"], round(r["solve_s"]), r.get("mem_GB"), d[a]["corner_MPa"], d[a]["whole_root_MPa"], d[a]["front_edge_MPa"], d[a]["root_rear_MPa"], flush=True)


if __name__ == "__main__":
    main()
