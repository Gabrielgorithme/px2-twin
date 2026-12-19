"""SEAR-CAD session 17 (Gabriel 12-19 ~14:25, "Flat face + 98A"): the REAL flat stop face on the sear and the keyed
Flexfill 98A block, spring coil (pin D) and stock spring where they are. Session 16's bound turned into a part.

Design: the sear gets a flat stop face lying along a radius from the sear pivot (at first contact, -33.4 deg, today's,
so the release timing is kept), on a lug added to the cheek_m and centre layers where today's tooth meets the sleeve.
The block is a WEDGE of TPU between that face (front, a radius at theta) and a rigid back (a radius at theta + alpha):
every point of the face then squeezes the same strain e = sin(dtheta) / tan(alpha), the best a rotating face can do
with a given rubber depth (uniform strain, no sliding). Behind the wedge sits a rigid backer of depth b: "bar" = a 1.5
mm 7075 strip seated in slots of the two mid plates (a machined part), "dowels" = two stock Oe3 dowels (b 3.0) through
the plates on the back line. The block and its backer must clear (0.3 mm) everything session 16 cleared: Tensioner,
trigger and nut sweeps, pin C, pin D's spring set (R 3.3), the slider plates' common outline and holes (read back
12-19, the stop dowel's hole free because the dowel moves), and the sear's own body swept from rest to first contact.
The lug (the sector on the face's back side, joined to the sear) swept from rest to the deepest stop must clear the
same neighbours by 0.3 mm, and no other part of the sear may reach the block before the face does.

Law (session 16, the project's stop-law family, TRIG-STOPS2's Winkler layer at bench test 0b's modulus E_c):
t(r) = r tan(alpha), penetration r sin(dtheta), U = 1/2 E_c W e^2 tan(alpha) (r2^2 - r1^2) / 2,
F = E_c e W (r2 - r1), moment about the pivot M = E_c e W (r2^2 - r1^2) / 2. Linear (no neo-Hookean credit).
Targets (unchanged): strain <= 0.40 at the 408 N energy (246.7 mJ), <= 0.60 at the 600 N energy (428.1 mJ), deepest
angle inside the room (-48.5 deg, the stock spring leg's reach: the cocking margin 1.5 holds with the spring as is).
Energy ratio = energy the stop holds at the first of (strain cap, room end) / energy needed. 98A band (session 14,
tpu98a_band.json): Gent 42-111 MPa, secant 77-200 MPa on one reel; soft end 42.3 MPa.
    python docs/sear_cad/flatface_s17.py scan    -> docs/sear_cad/flatface_s17.json "scan", "best" (linear-thickness blocks)
    python docs/sear_cad/flatface_s17.py bound   -> "bound" (free-thickness bound, real clearances; session 16 relaxed)
    python docs/sear_cad/flatface_s17.py card    -> "pick", backer bending (hand), "card_rows" (then card_s17.py)
Labels: room simulated (2D, session 15's read-back environment); law estimate; 98A band sourced / estimate (session 14);
energies simulated (TRIG-STOPS2 / SEAR-7075D design energies).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pind_s15 as P  # noqa: E402

F_E = 1.0040437560960789
U408, U600 = 0.2457 * F_E * 1e3, 0.4264 * F_E * 1e3
A0, REACH = -33.4, -48.5
ROOM = math.radians(A0 - REACH)
CL = 0.3
E98 = {"soft_gent": 42.3, "nominal_gent": 66.9, "stiff_gent": 111.0, "nominal_secant": 139.0, "stiff_secant": 200.0}
BACKERS = {"bar": 1.5, "dowels": 3.0}
OUT = HERE / "flatface_s17.json"
_LUG = {}


def sector(PS, th0, th1, r1, r2, n=24):
    a = np.linspace(th0, th1, n)
    pts = [(PS[0] + r1 * math.cos(t), PS[1] + r1 * math.sin(t)) for t in a]
    pts += [(PS[0] + r2 * math.cos(t), PS[1] + r2 * math.sin(t)) for t in a[::-1]]
    return Polygon(pts)


def setup():
    E, SC = P.env()
    PS = SC.G.PS
    base = {k: g for k, g in E.items() if k != "sear_sweep"}
    PLs = P.plates()
    inner = None
    for g in PLs.values():
        sh = Polygon(g.exterior.coords)
        inner = sh if inner is None else inner.intersection(sh)
    holes = unary_union([Polygon(h.coords) for g in PLs.values() for h in g.interiors])
    base["plates_outside_or_holes"] = box(-240, -20, -170, 40).difference(inner).union(holes)
    base["pinD_set"] = Point(P.PIN_D0).buffer(P.R_SET, 64)
    sear0 = unary_union([SC.poly("centre"), SC.poly("cheek_m")])
    pre = unary_union([affinity.rotate(sear0, -a, origin=PS) for a in np.arange(0.0, A0 - 0.01, -0.25)])
    return SC, PS, base, sear0, pre


def _tr(r1, r2, t1, t2, n=41):
    r = np.linspace(r1, r2, n)
    return r, t1 + (t2 - t1) * (r - r1) / (r2 - r1)


def law(E, W, r1, r2, t1, t2, U):
    """Block of linear thickness t(r) (t1 at r1, t2 at r2) normal to the face; U = 1/2 E W s^2 int r^2/t dr, s = sin dth."""
    r, t = _tr(r1, r2, t1, t2)
    I2 = float(np.trapezoid(r ** 2 / t, r))
    s = math.sqrt(2.0 * U / (E * W * I2))
    e = r * s / t
    dth = math.degrees(math.asin(s)) if s < 1 else 99.0
    F = E * W * float(np.trapezoid(e, r))
    M = E * W * float(np.trapezoid(e * r, r))
    return {"strain_max": round(float(e.max()), 4), "strain_min": round(float(e.min()), 4), "deepest_deg": round(A0 - dth, 2),
            "F_N": round(F, 1), "M_Nmm": round(M, 1), "lever_mm": round(M / F, 3), "p_max_MPa": round(E * float(e.max()), 2)}


def capacity(E, W, r1, r2, t1, t2, cap):
    r, t = _tr(r1, r2, t1, t2)
    I2 = float(np.trapezoid(r ** 2 / t, r))
    s = min(cap * float(np.min(t / r)), math.sin(ROOM))
    return 0.5 * E * W * s * s * I2


def evaluate(SC, PS, base, sear0, pre, th_deg, r1, r2, t1, t2, bname, W):
    th = math.radians(th_deg)
    b = BACKERS[bname]
    er = np.array([math.cos(th), math.sin(th)])
    n = np.array([-math.sin(th), math.cos(th)])            # the face's normal into the block (the way the face moves)
    r, t = _tr(r1, r2, t1, t2, 9)
    front = [np.array(PS) + rr * er for rr in r]
    back = [f + tt * n for f, tt in zip(front, t)]
    blk = Polygon([tuple(q) for q in front] + [tuple(q) for q in back[::-1]])
    bk = Polygon([tuple(q) for q in back] + [tuple(q + b * n) for q in back[::-1]])
    if bname == "dowels":
        idx = [1, len(r) - 2] if r2 - r1 >= 3.0 else [len(r) // 2]
        bk = unary_union([Point(tuple(back[i] + 1.5 * n)).buffer(1.5, 48) for i in idx])
    part = unary_union([blk, bk])
    cl = {k: round(part.distance(g), 3) for k, g in base.items()}
    cl["sear_before_contact"] = round(part.distance(pre.buffer(-0.02)), 3)
    sear_fc = affinity.rotate(sear0, -A0, origin=PS)
    key = (round(th_deg, 2), round(r1, 2), round(r2, 2))
    if key not in _LUG:
        # the lug: the smallest sector behind the face (beta) that joins the sear's body at first contact over >= 1.0 mm2
        # with a root >= 1.5 mm, swept from rest to the deepest stop clear of the neighbours
        _LUG[key] = None
        for beta in (6.0, 9.0, 12.0, 16.0, 20.0, 25.0, 30.0, 40.0):
            lug = sector(PS, th - math.radians(beta), th, r1, r2)
            if lug.intersection(sear_fc).area < 1.0 or lug.intersection(sear_fc).length < 3.0:
                continue
            lug_rest = affinity.rotate(lug, A0, origin=PS)
            sw = unary_union([affinity.rotate(lug_rest, -a, origin=PS) for a in np.arange(0.0, REACH - 0.01, -1.0)])
            c = {k: round(sw.distance(g), 3) for k, g in base.items()}
            _LUG[key] = (lug, c, beta)
            break
    if _LUG[key] is None:
        return None
    lug, cl_lug, beta = _LUG[key]
    # no other part of the sear reaches the block before the face: the sear at first contact minus the lug sector
    others = sear_fc.difference(sector(PS, th - math.radians(40), th + 0.01, r1 - 0.3, r2 + 0.3).buffer(0.05))
    cl["sear_others_at_contact"] = round(others.distance(blk), 3)
    return {"block": blk, "backer": bk, "lug": lug, "beta_deg": beta, "clear_block": cl, "clear_lug_sweep": cl_lug}


def depth_profile(PS, obst, th_deg, rs):
    """Free depth along the face's normal (the way it moves) from each face point at first contact, to the first point
    closer than CL to an obstacle (the block and its backer must fit inside it)."""
    th = math.radians(th_deg)
    er = np.array([math.cos(th), math.sin(th)])
    n = np.array([-math.sin(th), math.cos(th)])
    s = np.arange(0.0, 10.0, 0.05)
    out = []
    for r in rs:
        q = np.array(PS) + r * er + s[:, None] * n
        d = shapely.distance(shapely.points(q[:, 0], q[:, 1]), obst)
        bl = np.nonzero(d < CL)[0]
        out.append(float(s[bl[0]]) if len(bl) else 10.0)
    return np.array(out)


def scan():
    SC, PS, base, sear0, pre = setup()
    obst = unary_union(list(base.values()) + [pre.buffer(-0.02)])
    shapely.prepare(obst)
    rows = []
    T = np.arange(1.5, 7.01, 0.25)
    for th_deg in np.arange(115.0, 175.01, 2.5):
        rs_all = np.arange(4.0, 12.01, 0.25)
        dep = depth_profile(PS, obst, th_deg, rs_all)
        for r1 in np.arange(4.0, 10.01, 0.5):
            for r2 in np.arange(r1 + 1.5, min(r1 + 5.0, 12.0) + 0.01, 0.5):
                msk = (rs_all >= r1 - 1e-9) & (rs_all <= r2 + 1e-9)
                rr, dd = rs_all[msk], dep[msk]
                if dd.min() <= 0.0:
                    continue
                for bname, b in BACKERS.items():
                    best = None
                    for t1 in T:
                        for t2 in T:
                            tl = t1 + (t2 - t1) * (rr - r1) / (r2 - r1)
                            if np.any(tl + b > dd):
                                continue
                            cap4 = capacity(E98["soft_gent"], 8.1, r1, r2, t1, t2, 0.40)
                            if best is None or cap4 > best[0]:
                                best = (cap4, t1, t2)
                    if best is None:
                        continue
                    ev = evaluate(SC, PS, base, sear0, pre, th_deg, r1, r2, best[1], best[2], bname, 8.1)
                    if ev is None:
                        continue
                    ok = min(ev["clear_block"].values()) >= CL - 0.02 and min(ev["clear_lug_sweep"].values()) >= CL
                    rows.append({"backer": bname, "theta_deg": round(float(th_deg), 2), "r1": round(float(r1), 2),
                                 "r2": round(float(r2), 2), "t1": float(best[1]), "t2": float(best[2]),
                                 "beta_deg": ev["beta_deg"], "cap408_8.1": round(best[0], 1), "clear_ok": bool(ok),
                                 "clear_min": round(min(min(ev["clear_block"].values()), min(ev["clear_lug_sweep"].values())), 3)})
        print(th_deg, len(rows), flush=True)
    out = {}
    for bname in BACKERS:
        rr = sorted([r for r in rows if r["backer"] == bname and r["clear_ok"]], key=lambda r: -r["cap408_8.1"])
        out[bname] = rr[:15]
    return out


def bound(variants=(("real_b1.5", 1.5, CL, False), ("real_b2.0", 2.0, CL, False), ("real_b2.5", 2.5, CL, False),
                    ("real_b3.0", 3.0, CL, False), ("s16_relaxed_b1.5", 1.5, CL, True))):
    """Free-thickness bound per variant: rubber t(r) <= depth(r) - b at every radius (any printed back shape, a backer
    that follows it), best span, every face direction. 'real': 0.3 mm to the sear's own swing as to every neighbour;
    's16_relaxed': session 16's settings (its own-swing obstacle shrunk by 0.28 mm, i.e. ~0.02 mm clearance) to check
    this code reproduces its bound."""
    SC, PS, base, sear0, pre = setup()
    rs = np.arange(4.0, 12.01, 0.25)
    dr = 0.25
    thetas = np.arange(115.0, 175.01, 2.5)
    deps = {}
    for relaxed in (False, True):
        own = pre.buffer(-CL + 0.02) if relaxed else pre.buffer(-0.02)
        obst = unary_union(list(base.values()) + [own.simplify(0.005)])
        deps[relaxed] = {float(th): depth_profile(PS, obst, th, rs) for th in thetas}
        print("depth done, relaxed =", relaxed, flush=True)
    res = {}
    E = E98["soft_gent"]
    for tag, b, cl, relaxed in variants:
        best = None
        for th in thetas:
            t0 = deps[relaxed][float(th)] - b
            for i in range(len(rs)):
                for j in range(i + 2, len(rs) + 1):
                    tm, rr = t0[i:j], rs[i:j]
                    if (tm <= 0.3).any():
                        break
                    # one block for both shots: rubber thickness t = k * room (k <= 1 thins it where the 600 N shot
                    # needs stiffness), the weaker of the two energy ratios is maximised
                    for k in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
                        tt = tm * k
                        I2 = float(np.sum(rr ** 2 / tt) * dr)
                        s4 = min(0.40 * float(np.min(tt / rr)), math.sin(ROOM))
                        s6 = min(0.60 * float(np.min(tt / rr)), math.sin(ROOM))
                        r4 = 0.5 * E * 8.1 * s4 * s4 * I2 / U408
                        r6 = 0.5 * E * 8.1 * s6 * s6 * I2 / U600
                        m = min(r4, r6)
                        if best is None or m > best[0]:
                            best = (m, float(th), float(rr[0]), float(rr[-1]), float(tt.min()), float(tt.max()), r4, r6, k)
        m, th, r1, r2, tmin, tmax, r4, r6, k = best
        res[tag] = {"backer_mm": b, "theta_deg": th, "r1": r1, "r2": r2, "t_min": round(tmin, 2), "t_max": round(tmax, 2),
                    "k_of_room": k,
                    "ratio_408_at_42.3_W8.1": round(r4, 3), "ratio_600_at_42.3_W8.1": round(r6, 3),
                    "weaker_at_42.3_W8.1": round(m, 3), "weaker_at_42.3_W9.85": round(m * 9.85 / 8.1, 3),
                    "E_c_for_1.0_W8.1": round(E / m, 1), "E_c_for_1.25_W8.1": round(1.25 * E / m, 1)}
        print(tag, json.dumps(res[tag]), flush=True)
    return res


def backer_bending(F, h, H, L=9.35, w=8.1):
    """Hand: a 7075 bar of depth h (load direction) and height H, simply supported in the two mid-plate slots (span L,
    the 8.35 mm block + half of a 1 mm slot each side), the block's force F spread over the loaded width w."""
    M = F * (L / 4.0 - w / 8.0)
    return round(M / (H * h * h / 6.0), 1)


def card(out):
    """The picked block for the picture (the linear-thickness best with the 1.5 mm bar: the biggest flat block that
    fits) and the rows of the card chart (energy ratios at the soft end of 98A, 42.3 MPa, W 8.1 mm)."""
    bb = out["best"]["bar"][0]
    bd = out["best"]["dowels"][0]
    out["pick"] = dict(bb["geometry"])
    Fb = {k: (bb[k]["408"]["F_N"], bb[k]["600"]["F_N"]) for k in E98}
    out["bar_1.5_bending_MPa"] = {k: {"408": backer_bending(v[0], 1.5, 3.5), "600": backer_bending(v[1], 1.5, 3.5),
                                      "limit_408_600": [369.8, 460.0]} for k, v in Fb.items()}
    out["bar_2.5_bending_MPa"] = {k: {"408": backer_bending(v[0], 2.5, 4.0), "600": backer_bending(v[1], 2.5, 4.0)}
                                  for k, v in Fb.items()}
    B = out["bound"]
    rows = [
        {"label": "today's round sleeve + 98A\n(ring law, session 14; estimate)", "r408": round((0.40 / 0.416) ** 2, 2),
         "r600": round((0.60 / 0.547) ** 2, 2)},
        {"label": "session 16 ideal flat stop\n(over-generous, see text)", "r408": B["s16_relaxed_b1.5"]["ratio_408_at_42.3_W8.1"],
         "r600": B["s16_relaxed_b1.5"]["ratio_600_at_42.3_W8.1"]},
        {"label": "best flat stop, real clearances,\nany block shape, 2.5 mm backer", "r408": B["real_b2.5"]["ratio_408_at_42.3_W8.1"],
         "r600": B["real_b2.5"]["ratio_600_at_42.3_W8.1"]},
        {"label": "drawn flat block + 1.5 mm bar\n(bar would bend: %.0f MPa > 370)" % out["bar_1.5_bending_MPa"]["soft_gent"]["408"],
         "r408": bb["soft_gent"]["ratio_408"], "r600": bb["soft_gent"]["ratio_600"]},
        {"label": "drawn flat block + two stock\n3 mm dowels", "r408": bd["soft_gent"]["ratio_408"], "r600": bd["soft_gent"]["ratio_600"]},
    ]
    out["card_rows"] = rows
    return out


def report(c, W):
    d = {"geometry": {k: c[k] for k in ("backer", "theta_deg", "r1", "r2", "t1", "t2", "beta_deg")}, "W_mm": W}
    g = (c["r1"], c["r2"], c["t1"], c["t2"])
    for name, E in E98.items():
        d[name] = {"E_c_MPa": E,
                   "ratio_408": round(capacity(E, W, *g, 0.40) / U408, 3),
                   "ratio_600": round(capacity(E, W, *g, 0.60) / U600, 3),
                   "408": law(E, W, *g, U408), "600": law(E, W, *g, U600)}
    return d


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scan"
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    out["_labels"] = __doc__.split("Labels: ")[1].strip()
    if mode == "scan":
        out["scan"] = scan()
        out["best"] = {b: [report(v[0], 8.1), report(v[0], 9.85)] for b, v in out["scan"].items() if v}
        for b, v in out["best"].items():
            print(b, json.dumps(v[0])[:900], flush=True)
    if mode == "bound":
        out["bound"] = bound()
    if mode == "card":
        out = card(out)
        print(json.dumps({k: out[k] for k in ("pick", "bar_1.5_bending_MPa", "bar_2.5_bending_MPa", "card_rows")}, indent=1))
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
