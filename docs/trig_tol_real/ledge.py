"""TRIG-TOL-REAL: room between the latched sear roller and the trigger halves' ledge below it, against the rest setting.

The firm-side limit of the rest: turned firmer, the trigger brings this ledge up to the roller. If the roller lands on it
before it reaches the release block, the latch sim, which fixes the trigger at its rest, finds no hold. The real trigger is
free to turn: share() gives where it settles. Both are in the same layer: roller |y| <= 3.0, halves cut at y 2.9 from the CAD export (the 12-22 trim does not touch them there).

Rigid geometry in frame B (x, z), mm. Unlike the latch sim's draws (which move the whole trigger outline with the block)
the block moves in its pocket and the halves stay. The latched sear is where its roller touches the block's R4 face.
    python docs/trig_tol_real/ledge.py      prints the table that report.py stores
Label: computed from CAD geometry; tolerance bands assumed.
"""
import functools
import math

import numpy as np

import tol_real as T

H = T.H
R_ROLL, R_FACE = 3.5, 4.0
EXTRA = {"halves_offset": 0.02, "roller_radius": 0.01}  # outline band; bought roller's OD +0.02


@functools.lru_cache(None)
def cad():
    """(sear pivot, trigger pivot, roller centre rel. sear at sim angle 0, face centre rel. trigger, halves' edge points
    near the ledge rel. trigger) at the CAD pose = bench rest -0.80."""
    import json
    from pathlib import Path
    import cad_shape as K
    T._cache_cad()
    s = json.loads(Path(H.make_spec(T.nominal("dirs", 331.0, "mu030", -0.80))).read_text(encoding="utf-8"))
    S, P = (np.array(s["pivots_B"][k]) for k in ("sear", "trigger"))
    st = s["cad_contact"]["sear_trigger"]
    sc = K.CC._scene(K.CC.MESH_SET)
    pts = []
    for n, y in zip(K.CC.TRIGGER_NODES[:2], (2.9, -2.9)):
        g = K._cut(K.CC._mesh(sc, n), y)
        for q in getattr(g, "geoms", [g]):
            for ring in [q.exterior, *q.interiors]:
                d = np.arange(0.0, ring.length, 0.01)
                pts.append(np.array([ring.interpolate(v).coords[0] for v in d]))
    pts = np.vstack(pts)
    c = S + H.rot(st["dowel"]["c_rel_sear_B"], -2.63)
    pts = pts[np.hypot(*(pts - c).T) < 5.0]
    return S, P, np.array(st["dowel"]["c_rel_sear_B"]), np.array(st["blade"]["chain_rel_trigger_B"][0]["c"]), pts - P


def gap(tol=None, rest=-0.80, halves=0.0, roller=0.0, pull=0.0):
    """Gap at the latched pose, trigger pulled by `pull` rad (mm, negative = the roller would land on the halves first) and the sear angle (sim deg)."""
    S, P, r0, c0, L = cad()
    tol = tol or T.ZERO
    a = math.radians(-(rest + 0.80)) - pull             # firmer rest turns the trigger back (counter-clockwise in x, z); pull in rad
    M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    S1, P1 = S + tol["piv"]["sear"], P + tol["piv"]["trigger"]
    r1 = r0 + tol["axle"]                               # r0 already holds the deflection
    fc = P1 + M @ (c0 + tol["blk"])
    # sear angle at which |S1 + R(q) r1 - fc| = R_ROLL + R_FACE, near the CAD pose
    f = lambda q: np.linalg.norm(S1 + np.array(H.rot(r1, -q)) - fc) - (R_ROLL + roller) - R_FACE
    lo, hi = 9.0, -6.0                                  # the sear closes (angle grows) as the roller goes down on the block
    assert f(lo) > 0 > f(hi), (f(lo), f(hi))
    for _ in range(50):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    q = 0.5 * (lo + hi)
    c = S1 + np.array(H.rot(r1, -q))
    d = np.hypot(*((L @ M.T + P1) - c).T)
    return float(d.min() - R_ROLL - roller - halves), q


def sens(rest=-0.80):
    s = {k: 0.5 * (gap(T.vec({k: b}), rest)[0] - gap(T.vec({k: -b}), rest)[0]) for k, b in T.BAND.items() if k[:4] != "nose"}
    return {**s, **{k: -b for k, b in EXTRA.items()}}


def worst(rest):
    s = sens(rest)
    x = {k: -math.copysign(T.BAND[k], s[k]) for k in s if k in T.BAND}
    return gap(T.vec(x), rest, EXTRA["halves_offset"], EXTRA["roller_radius"])[0], x


def share(tol, rest, N_block=217.0, spring=143.7, halves=0.02, roller=0.01):
    """Where the latched trigger settles if the ledge meets the roller first: it is pushed in the pull direction until the
    roller also sits on the block (gap 0), and there both contacts carry. Frictionless statics (hand): the sear's moment is
    the one that loads the block alone with N_block (sim, 331 N mu 0.30, corner c_long); trigger spring closing.
    Returns pull-side turn (deg), forces on block and ledge (N), None if the ledge is clear at the rest."""
    if gap(tol, rest, halves, roller)[0] >= 0:
        return None
    lo, hi = 0.0, 3.0
    for _ in range(40):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if gap(tol, rest, halves, roller, math.radians(m))[0] < 0 else (lo, m)
    turn = hi
    S, P, r0, c0, L = cad()
    a = math.radians(-(rest + 0.80) - turn)
    M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    S1, P1 = S + tol["piv"]["sear"], P + tol["piv"]["trigger"]
    c = S1 + np.array(H.rot(r0 + tol["axle"], -gap(tol, rest, halves, roller, math.radians(turn))[1]))
    fc = P1 + M @ (c0 + tol["blk"])
    pts = L @ M.T + P1
    pl = pts[np.argmin(np.hypot(*(pts - c).T))]
    cr = lambda u, v: float(u[0] * v[1] - u[1] * v[0])    # moment, + counter-clockwise in B (x, z); pull is clockwise
    nb, nl = (c - fc) / np.linalg.norm(c - fc), (c - pl) / np.linalg.norm(c - pl)      # force on the roller
    pb = c - R_ROLL * nb
    sb, sl = cr(c - S1, nb), cr(c - S1, nl)               # sear: moment per newton
    tb, tl = cr(pb - P1, -nb), cr(pl - P1, -nl)           # trigger: moment per newton, + closes
    A = np.array([[sb, sl], [tb, tl]])
    Nb, Nl = np.linalg.solve(A, [N_block * sb, -spring])
    return {"turn_deg": round(turn, 3), "N_block": round(float(Nb), 1), "N_ledge": round(float(Nl), 1),
            "trigger_moment_per_N_block_ledge_mm": [round(tb, 3), round(tl, 3)], "contact_B": [round(float(v), 2) for v in pl]}


if __name__ == "__main__":
    print("nominal at -0.80:", gap(), "sens", {k: round(v, 4) for k, v in sens().items()})
    D = T.draws()
    for r in (-0.7, -0.8, -0.9, -1.0, -1.1, -1.2, -1.4, -1.585):
        g = {k: gap(t, r, EXTRA["halves_offset"], EXTRA["roller_radius"])[0] for k, t in D.items()}
        k = min(g, key=g.get)
        w, x = worst(r)
        print(share(T.vec(x), r))
        print(f"rest {r:+.3f} nominal {gap(None, r)[0]:.3f} worst draw {g[k]:.3f} ({k}) all-worst corner {worst(r)[0]:.3f}")
