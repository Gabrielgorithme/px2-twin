"""TRIG-SELFHOLD step 5: release-block face shapes, and the closed-form self-hold law behind them.

Only the block's roller face changes: its lean (hold at latch h) and its radius r. The release arc (R1.5, centre and
all), the spine, the back, the floor and the dowel hole stay, so the roller's push on the trigger while the sear opens
(the over-travel, set by the release arc and spine) stays.

Law (trigger pivot T, roller centre at distance q from T, contact at R, face radius r, roller 3.5; the roller sits
between T and the block, so the face centre is outside): turning the trigger by a moves the hold by k a with
k = (R + r) (R - 3.5) / ((r + 3.5) R). The latch breaks when the string has beaten the return spring, at a hold of +e
(e = spring torque / (N_st R), about 3.5 deg at 331 N). So break = (h + e) / k and the hold at half of break is
(e - h) / 2: it depends on the hold at latch and the spring, not on the radius; the radius sets the creep.

Name 't<deg>_r<mm>': t = extra hold at latch at the CAD rest (-0.80), r = face radius. Geometry computed; frame B.
"""
import math

import numpy as np

RHO = 3.5


def pose(Cf, r, roller, S, T, th=0.0, a0=0.0):
    """Roller centre (frame B, sear turned about S until it touches the face) and hold (deg, - = pushes back) with the
    trigger pulled by th deg. Cf, roller relative to T and S at trigger 0 / sear 0."""
    c, s = math.cos(math.radians(-th)), math.sin(math.radians(-th))
    C = np.array([T[0] + c * Cf[0] - s * Cf[1], T[1] + s * Cf[0] + c * Cf[1]])
    a = a0
    f = lambda x: np.hypot(*(_rl(roller, S, x) - C)) - (r + RHO)
    for _ in range(40):
        d = (f(a + 1e-4) - f(a - 1e-4)) / 2e-4
        st = f(a) / d
        a -= st
        if abs(st) < 1e-10:
            break
    P = _rl(roller, S, a)
    n = (C - P) / np.hypot(*(C - P))                   # force on the trigger
    K = P + RHO * n - np.asarray(T)                    # contact from the trigger pivot
    pull = -1.0                                        # pull = clockwise in B (x, z), twin angle +
    h = math.degrees(math.atan2(pull * (K[0] * n[1] - K[1] * n[0]), abs(K @ n)))
    return P, h, a, float(np.hypot(*K))


def _rl(roller, S, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([S[0] + c * roller[0] - s * roller[1], S[1] + s * roller[0] + c * roller[1]])


def parse(name):
    kv = {p[0]: float(p[1:]) for p in name.split("_")}
    return kv["t"], kv["r"]


def design(chain, roller, S, T, name):
    """New face centre and arc ends (relative to T, trigger at the CAD pose) for a shape name."""
    t, r = parse(name)
    f, rel = chain[0], chain[1]
    ce, rr = np.asarray(rel["c"], float), rel["r"]
    C0 = np.asarray(f["c"], float)
    h0 = pose(C0, f["r"], roller, S, T)[1]
    phi0 = math.atan2(*(C0 - ce)[::-1])
    at = lambda dphi: ce + (r - rr) * np.array([math.cos(phi0 + dphi), math.sin(phi0 + dphi)])
    lo, hi = -0.35, 0.35
    g = lambda x: pose(at(x), r, roller, S, T)[1] - (h0 - t)
    assert g(lo) * g(hi) < 0
    for _ in range(60):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if g(lo) * g(m) > 0 else (lo, m)
    dphi = 0.5 * (lo + hi)
    C = at(dphi)
    j = ce - rr * np.array([math.cos(phi0 + dphi), math.sin(phi0 + dphi)])     # face / release arc junction (tangent)
    # lower end: on the block's bottom, as far along the face from the junction as today
    p0, p1 = np.asarray(f["p0"], float), np.asarray(f["p1"], float)
    u = (p0 - p1) / np.hypot(*(p0 - p1))
    aj = math.atan2(*(j - C)[::-1])
    sg = math.copysign(1.0, (math.atan2(*(p0 - C0)[::-1]) - math.atan2(*(p1 - C0)[::-1]) + math.pi) % (2 * math.pi) - math.pi)
    L = float((p0 - p1) @ u)
    b = 0.0
    while (C + r * np.array([math.cos(aj + sg * b), math.sin(aj + sg * b)]) - p1) @ u < L:
        b += 1e-4
    q0 = C + r * np.array([math.cos(aj + sg * b), math.sin(aj + sg * b)])
    return {"c": C, "r": r, "p0": q0, "p1": j, "h0": h0, "dphi_deg": math.degrees(dphi), "aj": aj, "sg": sg, "b": b}


def apply(spec, name):
    """Put shape `name` into a spec (chain and trigger outline), trigger at the CAD pose."""
    from shapely.geometry import MultiPoint, Polygon
    from shapely.ops import unary_union
    cc = spec["cad_contact"]
    chain = cc["sear_trigger"]["blade"]["chain_rel_trigger_B"]
    S, T = spec["pivots_B"]["sear"], spec["pivots_B"]["trigger"]
    g = design(chain, cc["sear_trigger"]["dowel"]["c_rel_sear_B"], S, T, name)
    f, rel, sp = chain[0], chain[1], chain[2]
    arc = lambda c, r, a0, da, n=160: [np.asarray(c) + r * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)])
                                       for k in range(n + 1)]
    A = lambda p, c: math.atan2(*(np.asarray(p, float) - np.asarray(c, float))[::-1])
    w = lambda x: (x + math.pi) % (2 * math.pi) - math.pi
    P = Polygon(spec["profiles_rel_B"]["trigger"]).buffer(0)
    # the face zone: a band 0.35 mm deep behind the old face; cut it out and fill it with the new face
    c0, r0 = np.asarray(f["c"], float), f["r"]
    # both arcs run 0.6 mm past the chain's lower end, to the block's own lower corner (the chain starts 0.6 above it)
    s0 = math.copysign(0.6 / r0, -w(A(f["p1"], c0) - A(f["p0"], c0)))
    old = arc(c0, r0, A(f["p0"], c0) + s0, w(A(f["p1"], c0) - A(f["p0"], c0)) - s0)
    relo = arc(rel["c"], rel["r"], A(f["p1"], rel["c"]), w(A(rel["p1"], rel["c"]) - A(f["p1"], rel["c"])))
    b = g["b"] + 0.6 / g["r"]
    new = arc(g["c"], g["r"], g["aj"] + g["sg"] * b, -g["sg"] * b)
    reln = arc(rel["c"], rel["r"], A(g["p1"], rel["c"]), w(A(rel["p1"], rel["c"]) - A(g["p1"], rel["c"])))
    inner = np.asarray(rel["c"], float)                                  # a point well inside the block
    deep = old[0] + 0.6 * (c0 - old[0]) / r0
    front = Polygon([*old, *relo[1:], inner, deep]).buffer(1e-3)
    fill = Polygon([*new, *reln[1:], inner, deep]).buffer(0)
    out = unary_union([P.difference(front), fill]).buffer(2e-3, join_style=2).buffer(-2e-3, join_style=2)
    out = max(out.geoms, key=lambda q: q.area) if hasattr(out, "geoms") else out
    xy = np.asarray(Polygon(out.exterior).simplify(5e-4).exterior.coords)[:-1]
    spec["profiles_rel_B"]["trigger"] = xy.tolist()
    chain[0] = {**f, "c": g["c"].tolist(), "r": g["r"], "p0": g["p0"].tolist(), "p1": g["p1"].tolist()}
    chain[1] = {**rel, "p0": g["p1"].tolist()}
    return g


if __name__ == "__main__":
    import json
    import sys
    import selfhold as H
    spec = json.loads((H.ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
    ch = spec["cad_contact"]["sear_trigger"]["blade"]["chain_rel_trigger_B"]
    S, T = spec["pivots_B"]["sear"], spec["pivots_B"]["trigger"]
    ro = H.rot(spec["cad_contact"]["sear_trigger"]["dowel"]["c_rel_sear_B"], H.cad_sear_ref()["add_deg"])
    for n in ["t0.0_r6"] + sys.argv[1:]:
        g = design(ch, ro, S, T, n)
        P, h, a, R = pose(g["c"], g["r"], ro, S, T)
        k = (pose(g["c"], g["r"], ro, S, T, 2.0)[1] - h) / 2
        cp = P - np.asarray(T) + RHO * (g["c"] + np.asarray(T) - P) / np.hypot(*(g["c"] + np.asarray(T) - P))
        eng = g["r"] * abs(math.atan2(*(cp - g["c"])[::-1]) - math.atan2(*(g["p1"] - g["c"])[::-1]))
        d0 = np.hypot(*(g["p0"] - np.asarray(ch[0]["c"]))) - ch[0]["r"]
        print(f"{n:12s} hold {h:.3f} k {k:.3f} law {(R + g['r']) * (R - RHO) / ((g['r'] + RHO) * R):.3f} R {R:.2f} engagement {eng:.3f} "
              f"sear {a:.3f} lean {g['dphi_deg']:.3f} face low end off old face {d0:+.3f} c {np.round(g['c'], 4)} zero@ {-h / k:.2f}")
