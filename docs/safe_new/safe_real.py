"""SAFE-REAL: how far the manual safety stops the trigger before the latch lets go, on today's CAD (12-22 set).

Safe stop: TriggerLeft's keyhole cut from TRIG-STOP-TRIM's STEP of the saved part (the file in his CAD, SHA-256 938ab52d),
at its place in PX2, against the safety bolt at its CAD place. Break: safe_real_break.py (TRIG-TOL-REAL's model). Both
angles are turns from the trigger's pose in the CAD (bench rest -0.80), so the rest setting drops out of the margin: turning
the bushes moves neither of them in the frame. The trigger pivot's error moves both and is taken once, in both.

    python docs/safe_new/safe_real.py    -> docs/safe_new/safe_real.json (needs audit_out/safe_real/rows.jsonl;
    the 76 finished rows are kept in docs/safe_new/safe_real_rows.jsonl: copy them there)
Frame B (mm, deg; + = pull). Stop angles computed from CAD, break simulated (2D), bands assumed. SAFE-NEW's own result
stays in safe_new.json.
"""
import functools
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT), str(ROOT / "docs" / "safe_source")]
import safe_real_break as B  # noqa: E402

P, Q = np.array([-215.88673, 6.0]), np.array([-209.49673, 4.5])     # trigger pivot, safety bolt (reference.json)
D = Q - P
R_ARM = float(np.hypot(*D))
TAN = np.array([D[1], -D[0]]) / R_ARM           # the way the trigger pushes the bolt (pull = clockwise in x, z)
REST_CAD, REST_SET, REST_TOL = -0.80, -1.00, 0.10
MM_PER_DEG = 29.1 * math.pi / 180               # at the middle of the finger groove
ARM_BLOCK = 0.034 / math.radians(0.1)           # bench sheet section 3: 0.034 mm of strip is 0.1 deg of rest
CAPS = (-14.81, -13.11)                         # pocket cap angles at rest 0 (CAD-SAFE): closed end, stop end
STEP = ROOT / "docs/cad/TRIG-STOP-TRIM/TriggerLeft_saved.step"
# Safe's own features, mm: SAFE-NEW's two (position along the arc), then what SAFE-SOURCE's sleeve and the cut add
POS = {"hole": 0.05, "pocket": 0.05}
OD, HOLE, OFFSET = (3.98, 4.00), (4.000, 4.012), 0.02


@functools.lru_cache(None)
def part():
    """TriggerLeft cut at y 4.1 (bolt engaged y 2.75-5.25; the keyhole is the same at 2.95 and 5.2)."""
    import cascadio
    import trimesh
    from shapely.geometry import MultiLineString
    from shapely.ops import polygonize, unary_union
    out = B.RAW / "tl.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    cascadio.step_to_glb(str(STEP), str(out), 2e-4, 0.02)
    m = trimesh.load(out, force="mesh")
    m.apply_scale(1000.0)
    t = json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]["TriggerLeft"]["instances"][0]["transform"]
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = np.reshape(t[:9], (3, 3)).T, t[9:]
    m.apply_transform(M)
    s = m.section(plane_origin=[0, 4.1, 0], plane_normal=[0, 1, 0])
    return unary_union(list(polygonize(unary_union(MultiLineString([d[:, [0, 2]] for d in s.discrete])))))


def arc(a0, a1, hw):
    from shapely.geometry import LineString
    a = np.radians(np.linspace(a0, a1, 400))
    return LineString(np.c_[P[0] + R_ARM * np.cos(a), P[1] + R_ARM * np.sin(a)]).buffer(hw, 256)


@functools.lru_cache(None)
def keyhole(d_stop=0.0, d_closed=0.0, r_pocket=2.08):
    """The keyhole as dimensioned in the CAD (pocket R2.08, slot 3.00, waist R0.3), with the pocket's two cap centres moved
    along the arc by d_stop and d_closed mm (+ = toward the pull side) and its radius r_pocket; at the CAD pose."""
    from shapely.geometry import Point
    dr = REST_CAD                               # the trigger is drawn 0.80 back: angles in B are 0.80 larger
    g = lambda mm: math.degrees(mm / R_ARM)
    cut = arc(CAPS[0] - dr + g(d_closed), CAPS[1] - dr + g(d_stop), r_pocket).union(arc(CAPS[0] - dr, 9.39 - dr, 1.5))
    mat = Point(Q).buffer(6.0, 128).difference(cut)
    return mat.buffer(-0.3, 128).buffer(0.3, 128)           # convex waist corners rounded R0.3


def free(mat, rad=0.0, rho=2.0):
    """Trigger angles (from the CAD pose) between which a Safe bolt of radius rho fits, its axis rad further from the trigger
    pivot than drawn: (closed end, stop), or None if the pocket is too narrow for it."""
    v = D * (1 + rad / R_ARM)

    def gap(a):
        w = np.radians(a)                       # the bolt turned back instead of the trigger forward
        c = shapely.points(P[0] + np.cos(w) * v[0] - np.sin(w) * v[1], P[1] + np.sin(w) * v[0] + np.cos(w) * v[1])
        return shapely.distance(mat, c) - rho   # 0 inside the material
    A = np.arange(-5.0, 4.5, 0.05)
    G = gap(A)
    k = int(np.argmax(G))
    if G[k] <= 0:
        return None

    def edge(i, s):
        while G[i] > 0:
            i += s
        lo, hi = A[i - s], A[i]
        for _ in range(25):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if gap(m) > 0 else (lo, m)
        return lo
    return edge(k, -1), edge(k, 1)


def place(x=None, pos=0.0, rad=0.0, down=0.0):
    """Bolt axis off its drawn place relative to the trigger pivot, as (turn toward the pull deg, radius mm). pos, rad: hole +
    pocket error along and across the arc; down: bolt pushed to the wall of its plate hole by the finger's pull."""
    x = x or {}
    v = D + TAN * (pos + down) + D / R_ARM * rad - np.array([x.get("trig_x", 0.0), x.get("trig_z", 0.0)])
    d = math.degrees(math.atan2(D[1], D[0]) - math.atan2(v[1], v[0]))
    return d, float(np.hypot(*v)) - R_ARM


def stop(mat, x=None, pos=0.0, rad=0.0, od=4.0, hole=4.0, offset=0.0):
    """Trigger angle (from the CAD pose) at which Safe holds it. offset = the cut wider by this much all round."""
    d, r = place(x, pos, rad, (hole - od) / 2)
    f = free(mat, r, od / 2 - offset)
    return None if f is None else f[1] + d


def latest_stop(mat, x=None, band=0.05):
    """Every feature of the safety itself at its worst end: position late, thin sleeve, big hole, cut wide; across the arc
    whichever is worst."""
    v = [stop(mat, x, 2 * band, q, OD[0], HOLE[1], OFFSET) for q in np.linspace(-2 * band, 2 * band, 9)]
    return max(a for a in v if a is not None)


def rows():
    return {k: v for k, v in B.T.H.load().items() if "error" not in v}


@functools.lru_cache(None)
def slopes(F):
    """d(break) and d(stop) per input at its + band end (deg)."""
    R, T, m = rows(), B.T, part()
    br = {k: 0.5 * (R[f"oat{F:.0f}_{k}+"]["break_deg"] - R[f"oat{F:.0f}_{k}-"]["break_deg"]) for k in T.BAND}
    st = {k: 0.5 * (stop(m, {k: T.BAND[k]}) - stop(m, {k: -T.BAND[k]})) if k[:4] == "trig" else 0.0 for k in T.BAND}
    return br, st


def worst_inputs(F):
    """Every input at the end that costs margin (331 N takes the signs found at 408 N, 600 N those at 517 N)."""
    br, st = slopes(min(max(float(F), 408.0), 517.0))
    return {k: -math.copysign(B.T.BAND[k], br[k] - st[k]) for k in br}


def free_many(mat, rad, rho):
    """free() for arrays of builds: (fits, closed end, stop), solved for every build. A build fits if its bolt is thinner than
    the largest one the pocket takes at that rad, wherever along the arc; the ends are bisected. A tight build
    can fit in each of the pocket's two ends and not between: then the first closed end and the last stop are given (free() gives
    one of the two places), the least margin."""
    from shapely.geometry import Point
    wall = mat.intersection(Point(Q).buffer(3.5, 64)).boundary      # only the wall the bolt can reach; its axis stays in the cut
    shapely.prepare(wall)

    def dist(a, r):                             # bolt axis to the nearest wall
        w, k = np.radians(a), 1 + r / R_ARM
        c, s = np.cos(w), np.sin(w)
        return shapely.distance(wall, shapely.points(P[0] + k * (c * D[0] - s * D[1]), P[1] + k * (s * D[0] + c * D[1])))
    R = np.linspace(rad.min(), rad.max(), 301)
    A = np.arange(-5.0, 4.5, 0.05)
    G = dist(A[None, :], R[:, None])
    at = A[np.argmax(G, axis=1)]
    for h in (0.005, 0.0005):
        a = at[:, None] + h * np.arange(-10, 11)
        g = dist(a, R[:, None])
        at, cap = a[np.arange(len(R)), np.argmax(g, axis=1)], g.max(axis=1)
    near = np.rint((rad - R[0]) / (R[1] - R[0])).astype(int)
    mid = at[near]
    fits = np.maximum(np.interp(rad, R, cap), dist(mid, rad)) > rho
    ends = []
    ok = G[near] > rho[:, None]
    first, last = A[ok.argmax(axis=1)], A[len(A) - 1 - ok[:, ::-1].argmax(axis=1)]
    for far, start in ((A[0], first), (A[-1], last)):
        i, o = np.where(dist(start, rad) > rho, start, mid), np.full(len(rad), far)
        for _ in range(14):                     # to 0.0006 deg
            m = 0.5 * (i + o)
            ok = dist(m, rad) > rho
            i, o = np.where(ok, m, i), np.where(ok, o, m)
        ends.append(np.where(fits, i, np.nan))
    return fits, ends[0], ends[1]


_SOLVED = {}


def mc(F, mat, band, n=100000, seed=1223):
    """Random builds: uniform bands, TRIG-TOL-REAL's for the latch (break linear in them), the safety's own beside them."""
    g = np.random.default_rng(seed)
    u = lambda a: g.uniform(-a, a, n)
    T, (br, _) = B.T, slopes(F)
    piv = lambda: u(0.02) + u(0.02) + u(0.008)
    x = {"nose_x": u(0.02) + piv(), "nose_z": u(0.02) + piv() + u(0.08), "axle_x": u(0.02), "axle_z": u(0.02), "blk_n": u(0.08),
         "blk_t": u(0.05) + u(0.02), "sear_x": piv(), "sear_z": piv(), "trig_x": piv(), "trig_z": piv()}
    brk = rows()[f"nom{F:.0f}"]["break_deg"] + sum(x[k] * br[k] / T.BAND[k] for k in x)
    pos, rad, od, hole, off = u(band) + u(band), u(band) + u(band), g.uniform(*OD, n), g.uniform(*HOLE, n), u(OFFSET)
    er, tn = D / R_ARM, TAN
    rr = rad - er[0] * x["trig_x"] - er[1] * x["trig_z"]
    tt = pos - tn[0] * x["trig_x"] - tn[1] * x["trig_z"]
    key = (mat, band, n, seed)                  # the same builds at every load
    if key not in _SOLVED:
        _SOLVED[key] = free_many(mat, rr, od / 2 - off)
    fits, lo, hi = _SOLVED[key]
    deg = lambda mm: np.degrees(mm / R_ARM)
    m = brk - (hi + deg(tt + (hole - od) / 2))
    r = REST_SET - REST_CAD + u(REST_TOL) + np.degrees((x["trig_z"] + x["blk_t"] - x["sear_z"]) / ARM_BLOCK)
    room = np.minimum(hi + deg(tt) - r, r - lo - deg(tt))
    q = lambda v, p: round(float(np.quantile(v, p)), 2)
    m, room = m[fits], room[fits]
    return {"n": n, "median": q(m, .5), "p1": q(m, .01), "p0.1": q(m, .001), "least": round(float(m.min()), 2),
            "share_below_0": float((m < 0).mean()), "share_below_0.85": float((m < 0.85).mean()),
            "share_safe_too_narrow": float((~fits).mean()), "share_safe_refuses_by_angle": float((room < 0).mean())}


def variant(c=(0.0, 0.0, 2.08), band=0.05):
    """All margins (deg) of one keyhole. Direct cuts and direct latch runs, no linearising, except the random builds."""
    R, T = rows(), B.T
    mat = part() if c == (0.0, 0.0, 2.08) else keyhole(*c)
    lo, s = free(mat)
    old, late = stop(mat, pos=2 * band), latest_stop(mat, band=band)
    out = {"stop_end_moved_mm": c[0], "closed_end_moved_mm": c[1], "pocket_radius_mm": c[2], "position_band_mm": band,
           "stop_abs_deg": round(s + REST_CAD, 2), "stop_abs_SAFE-NEW_stack_deg": round(old + REST_CAD, 2),
           "stop_abs_own_features_worst_deg": round(late + REST_CAD, 2)}
    tr = {k: dict(zip(("trig_x", "trig_z"), t["piv"]["trigger"])) for k, t in T.draws().items()}
    ls = {k: latest_stop(mat, t, band) for k, t in tr.items()}
    J = json.loads(TOL)["draws"]
    draws = {408: {k: J[f"{k}_408_mu005_r-0.80"]["break_deg"] for k in tr}, 517: {k: R[f"draw517_{k}"]["break_deg"] for k in tr}}
    for F in (331, 408, 517, 600):
        b, w = R[f"nom{F}"]["break_deg"], R[f"corner{F}"]["break_deg"]
        o = {"break_abs_nominal_deg": round(b + REST_CAD, 2), "break_abs_corner_deg": round(w + REST_CAD, 2),
             "nominal": round(b - s, 2), "SAFE-NEW_stack_nominal_break": round(b - old, 2), "own_features_worst": round(b - late, 2),
             "everything_worst": round(w - latest_stop(mat, worst_inputs(F), band), 2)}
        if F in draws:
            m = {k: v - ls[k] for k, v in draws[F].items()}
            k = min(m, key=m.get)
            o["worst_of_28_draws_own_features_worst"] = [round(m[k], 2), k]
            o["random_builds"] = mc(float(F), mat, band)
        out[f"{F}N"] = o
    out["safe_engages"] = {"window_abs_deg": [round(lo + REST_CAD, 2), round(s + REST_CAD, 2)], "all_worst": room(mat, band)}
    mm = lambda a: round((a + REST_CAD - REST_SET) * MM_PER_DEG, 2)
    out["travel_at_groove_from_set_rest_mm"] = {"nominal": mm(s), "own_features_worst": mm(late)}
    return out


def room(mat, band):
    """Least room for the Safe bolt with everything at its worst, sleeve at 4.00 and the cut narrow: across the pocket (mm;
    negative = it does not go in) and along it at the bench rest -1.00 +- 0.10 plus what the strip passes on (deg)."""
    from itertools import product
    er = D / R_ARM
    piv = 0.048 * (abs(er[0]) + abs(er[1]))
    cap, hi = 1.90, 2.60                        # largest radius that fits
    for _ in range(12):
        m = 0.5 * (cap + hi)
        cap, hi = (cap, m) if free(mat, 0.0, m) is None else (m, hi)
    out = {"across_mm": round(cap - 2.0 - OFFSET - 2 * band - piv, 3)}
    side = {"stop_side_deg": [], "closed_side_deg": []}
    for tx, tz, sz, bz, dr, pos in product(*[(-1, 1)] * 6):
        x = {"trig_x": 0.048 * tx, "trig_z": 0.048 * tz}
        r = REST_SET - REST_CAD + REST_TOL * dr + math.degrees((x["trig_z"] + 0.07 * bz - 0.048 * sz) / ARM_BLOCK)
        d = place(x, 2 * band * pos)[0]
        lo, hi = _narrow(mat)
        side["stop_side_deg"].append(hi + d - r)
        side["closed_side_deg"].append(r - lo - d)
    return {**out, **{k: round(min(v), 2) for k, v in side.items()}}


@functools.lru_cache(None)
def _narrow(mat):
    return free(mat, 0.0, 2.0 + OFFSET)


TOL = (ROOT / "docs/trig_tol_real/tol_real.json").read_text(encoding="utf-8")


def main():
    import safe_source as SS
    m0, k0 = part(), keyhole()
    chk = {"free_from_step_deg": [round(v, 3) for v in free(m0)], "free_from_rebuilt_keyhole_deg": [round(v, 3) for v in free(k0)]}
    assert max(abs(a - b) for a, b in zip(free(m0), free(k0))) < 0.02, chk
    P150 = SS.P150 / R_ARM
    defl = abs(SS.beam(P150)["deflection_at_load_mm"])
    V = {"today": variant(), "today_0.1": variant(band=0.1)}
    for n, c in CHANGES.items():
        V[n], V[n + "_0.1"] = variant(c), variant(c, 0.1)
    out = {"labels": "stop angles computed from CAD; break simulated (2D, mu 0.05, light springs); bands assumed; angles absolute = from bench rest 0",
           "old_SAFE-NEW": {"break_abs_deg": 2.80, "stop_abs_deg": 1.034, "stop_abs_CAD-SAFE_deg": 1.074, "margin_nominal_deg": 1.73,
                            "margin_worst_deg": 0.85, "bands": "hole and pocket +-0.05, sleeve 4.000, nominal break"},
           "check": chk, "slopes_at_band_end_deg": {f"{F:.0f}N": dict(zip(("break", "stop"), slopes(F))) for F in B.LOADS},
           "bolt_bending_at_150N_pull": {"bolt_force_N": round(P150, 0), "deflection_mm": round(defl, 4), "stop_later_deg": round(math.degrees(defl / R_ARM), 2)},
           "variants": V}
    (HERE / "safe_real.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "slopes_at_band_end_deg"}, indent=0, default=float))
    print({F: {k: (round(slopes(F)[0][k], 3), round(slopes(F)[1][k], 3)) for k in slopes(F)[0]} for F in B.LOADS})


# pocket stop end moved, closed end moved, radius. The drawn ends are 0.195 mm of arc apart: in "pick" they meet, one round hole
CHANGES = {"review_-0.07": (-0.07, 0.0, 2.08), "pick": (-0.16, 0.0346, 2.15)}

if __name__ == "__main__":
    main()
