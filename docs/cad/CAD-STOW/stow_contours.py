"""CAD-STOW: the three stow cut-outs as lines and true arcs (frame B, x-z), fitted to the regions they must contain.

    python docs/cad/CAD-STOW/stow_req.py        # first (mesh sweep -> scratch/cad_stow/req.json)
    python docs/cad/CAD-STOW/stow_contours.py   # -> docs/cad/CAD-STOW/stow_contours.json

1. MidPocket (master sketch in SliderBody_SlotMaster, cut through MidPlateV2 and IgliCoating): the lower-front corner
   (Line3 / Arc3 R0.6 / Arc4 R6) becomes one bowl arc tangent to the front wall Line2 (extended) and one line
   tangent to the bowl and to the rear wall Arc5; the top-rear corner (Arc6 R0.5 / Line4) becomes one line from
   Arc5 to the pocket's top line z 23.5 (air). Must contain the head's outer-layer sweep + 0.30 (MID-BR section 3).
2. MidPlateV2 groove (pocket from the inner face, floor |y| 6.20): a radial edge at the fin end (about the slot arc
   centre), an R0.5 convex round, the rear-tail arc and its tangent line up into the air above z 23.0; then air
   (above the body top, in the pocket, in the slot), and one in-material arc at the lower front between the slot
   and the pocket bowl. Must contain the tooth/head sweep + 0.30 and MID-BR's fin trim (MID-BR section 2).
3. FrontSpacer notch (through): a lower line from the rear face, an end arc, an upper arc into the R5.8 cut-out.
   Must contain the lane sweep + 0.50 (MID-BR section 4, CAR-W's clearance).
Every arc is fitted with its material side known; the excess over the required region and over MID-BR's outline
(in material) is reported. Labels: CAD geometry (mesh sweep), design.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize
from shapely import wkt
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REQ = json.loads((ROOT / "scratch" / "cad_stow" / "req.json").read_text(encoding="utf-8"))
MB = json.loads((ROOT / "docs" / "carriage" / "MID-BR" / "groove_outline.json").read_text(encoding="utf-8"))
OUT = HERE / "stow_contours.json"

# CAD master sketch geometry (SliderBody_SlotMaster, read by API; B x = part Y - 235.88673, B z = -part X)
SLOT_C = np.array([-15.2097, 0.0])           # PinPaths Arc1 / Slots Arc3, Arc5 centre
R_PATH, R_OUT = 17.0, 19.166
A5_C, A5_R = np.array([-23.5597, -3.6746]), 30.038879      # MidPocket Arc5 (rear wall)
L2_P, L2_Q = np.array([6.5626, 12.7924]), np.array([5.0544, 10.9573])   # MidPocket Line2 (front lower wall)
TOP_Z = 23.5                                  # MidPocket Line1 (air)
AIR_Z = 23.6                                  # groove closes above the body top (z 23.0)
FS_A3_C, FS_A3_R = np.array([2.2003, 15.0]), 5.8   # FrontBlock Arc3 (FrontSpacer rear cut-out)
FS_REAR_X = 6.4003
OLD_POCKET = [
    ("L", (-9.0067, 23.5), (1.138, 23.5)),
    ("A", (-19.4367, 0.7136), 30.700757, (1.138, 23.5), (6.8374, 16.5947), -1),
    ("A", (4.0132, 14.8877), 3.3, (6.8374, 16.5947), (6.5626, 12.7924), -1),
    ("L", (6.5626, 12.7924), (5.0544, 10.9573)),
    ("A", (4.5909, 11.3383), 0.6, (5.0544, 10.9573), (4.2672, 10.8331), -1),
    ("L", (4.2672, 10.8331), (2.8791, 11.7224)),
    ("A", (6.1159, 16.7744), 6.0, (2.8791, 11.7224), (1.1753, 13.3699), -1),
    ("A", (-23.5597, -3.6746), 30.038879, (1.1753, 13.3699), (-8.7532, 22.4616), 1),
    ("A", (-8.5067, 22.8967), 0.5, (-8.7532, 22.4616), (-9.0067, 22.8967), -1),
    ("L", (-9.0067, 22.8967), (-9.0067, 23.5)),
]


# ------------------------------------------------------------------ helpers
def arc_pts(c, r, p0, p1, sense, step=0.005):
    """Points of the arc from p0 to p1 about c; sense +1 counter-clockwise (x right, z up)."""
    c = np.asarray(c, float)
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    if sense > 0:
        while a1 <= a0:
            a1 += 2 * math.pi
    else:
        while a1 >= a0:
            a1 -= 2 * math.pi
    n = max(8, int(abs(a1 - a0) * r / step))
    t = np.linspace(a0, a1, n)
    return list(zip(c[0] + r * np.cos(t), c[1] + r * np.sin(t)))


def chain_poly(segs):
    pts = []
    for s in segs:
        if s[0] == "L":
            pts += [tuple(map(float, s[1])), tuple(map(float, s[2]))]
        else:
            pts += arc_pts(s[1], s[2], s[3], s[4], s[5])
    return Polygon(pts).buffer(0)


def root_scan(f, a, b, last=False, n=2000):
    ts = np.linspace(a, b, n)
    v = [f(t) for t in ts]
    r = [brentq(f, ts[i], ts[i + 1], xtol=1e-14) for i in range(n - 1) if v[i] * v[i + 1] < 0]
    return r[-1] if last else r[0]


def unit_v(a_deg_from_vertical):
    a = math.radians(a_deg_from_vertical)
    return np.array([math.sin(a), math.cos(a)])


def lower_boundary(region, xs, z0, z1):
    """Lowest z of `region` on vertical lines x (between z0 and z1)."""
    out = []
    for x in xs:
        s = LineString([(x, z0), (x, z1)]).intersection(region)
        gs = [g for g in getattr(s, "geoms", [s]) if not g.is_empty]
        if gs:
            out.append((x, min(g.bounds[1] for g in gs)))
    return np.array(out)


def fit_upper_arc(pts, r_min=1.1, x0=None, above=()):
    """Circle (a, c, R) whose upper arc passes at or below every point, as close as possible (material inside),
    and at or above each point of `above`."""
    xs, zs = pts[:, 0], pts[:, 1]

    def zarc(p, x):
        a, c, R = p
        return c + np.sqrt(np.maximum(R * R - (x - a) ** 2, 0.0))

    def obj(p):
        d = zs - zarc(p, xs)
        pen = np.sum(np.minimum(d, 0.0) ** 2) * 1e6 + (max(0.0, np.max(np.abs(xs - p[0])) - p[2] + 1e-3)) * 1e6
        for xa, za in above:
            pen += min(0.0, zarc(p, np.array([xa]))[0] - za) ** 2 * 1e6
        return np.sum(d) + pen + max(0.0, r_min - p[2]) * 1e6

    best = minimize(obj, x0, method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-9, maxiter=40000))
    return best.x


def check(poly, must, mb, mat):
    """must: region to contain; mb: MID-BR's outline; mat: material section."""
    cut_mat = poly.intersection(mat)
    dmax = 0.0
    for x, z in np.asarray(poly.exterior.coords):
        p = Point(x, z)
        if mat.buffer(-0.02).contains(p) and not mb.contains(p):
            dmax = max(dmax, mb.exterior.distance(p))
    return dict(miss_required_mm2=round(must.difference(poly).area, 4), miss_MID_BR_mm2=round(mb.difference(poly).area, 4),
                cut_in_material_mm2=round(cut_mat.area, 3), extra_over_required_mm2=round(cut_mat.difference(must).area, 3),
                extra_over_MID_BR_mm2=round(cut_mat.difference(mb).area, 3), max_beyond_MID_BR_mm=round(dmax, 3))


# ------------------------------------------------------------------ 1. MidPocket
def tangent_bowl_arc5(cb, rb):
    def f(th):
        p1 = cb + rb * np.array([math.cos(th), math.sin(th)])
        t = np.array([-math.sin(th), math.cos(th)])
        w = A5_C - p1
        return abs(t[0] * w[1] - t[1] * w[0]) - A5_R
    ths = np.linspace(math.pi / 2, 1.5 * math.pi, 2001)
    vals = [f(t) for t in ths]
    sols = []
    for i in range(len(ths) - 1):
        if vals[i] * vals[i + 1] < 0:
            th = brentq(f, ths[i], ths[i + 1], xtol=1e-14)
            p1 = cb + rb * np.array([math.cos(th), math.sin(th)])
            t = np.array([-math.sin(th), math.cos(th)])
            p2 = p1 + t * ((A5_C - p1) @ t)
            if -3 < p2[0] < 3:
                sols.append((p1, p2))
    return max(sols, key=lambda s: s[1][1])


def pocket(rb, s_b, q2_deg, q_deg, top_x):
    """Lower-front corner: Line2 runs down to a bowl arc of radius rb tangent to it (touch point s_b mm along Line2
    from its old lower end, negative = extended), and a straight wall tangent to the bowl rises to Arc5, leaving it
    at polar angle q2_deg (about Arc5's centre; a material-convex corner). Top-rear corner: a straight wall from
    Arc5 at polar angle q_deg to the pocket's top line z 23.5 (air) at x top_x."""
    u = (L2_P - L2_Q) / np.linalg.norm(L2_P - L2_Q)
    n_in = np.array([u[1], -u[0]])
    if n_in @ (np.array([3.0, 13.0]) - L2_Q) < 0:
        n_in = -n_in
    tb = L2_Q + s_b * u
    cb = tb + rb * n_in
    a2 = math.radians(q2_deg)
    q2 = A5_C + A5_R * np.array([math.cos(a2), math.sin(a2)])
    dv = q2 - cb
    dd = np.linalg.norm(dv)
    phi = math.atan2(dv[1], dv[0]) + math.acos(rb / dd)
    tt = cb + rb * np.array([math.cos(phi), math.sin(phi)])
    a = math.radians(q_deg)
    q = A5_C + A5_R * np.array([math.cos(a), math.sin(a)])
    t = np.array([top_x, TOP_Z])
    segs = [("L", t, (1.138, 23.5)), OLD_POCKET[1], OLD_POCKET[2],
            ("L", L2_P, tb), ("A", cb, rb, tb, tt, -1), ("L", tt, q2), ("A", A5_C, A5_R, q2, q, 1), ("L", q, t)]
    tdir = q2 - tt
    a5tan = np.array([-(q2 - A5_C)[1], (q2 - A5_C)[0]])
    kink = math.degrees(math.acos(abs(tdir @ a5tan) / np.linalg.norm(tdir) / np.linalg.norm(a5tan)))
    geo = dict(bowl_centre=cb.round(4).tolist(), bowl_r=rb, line2_new_end=tb.round(4).tolist(),
               line2_extended_mm=round(-s_b, 4), bowl_wall_touch=tt.round(4).tolist(),
               arc5_new_lower_end=q2.round(4).tolist(), lower_wall_kink_to_arc5_deg=round(kink, 3),
               lower_wall_len=round(float(np.linalg.norm(tdir)), 4),
               arc5_new_upper_end=q.round(4).tolist(), top_line_new_rear_end=t.tolist(),
               top_rear_line_angle_deg=round(math.degrees(math.atan2(t[1] - q[1], t[0] - q[0])), 3))
    return chain_poly(segs), geo


# ------------------------------------------------------------------ 2. groove
def groove(nose, tail, hump, pk_geo):
    """nose = (x_tangent, rn): material-convex round of radius rn at the fin end, internally tangent to the tail
    circle at the tail point of abscissa x_tangent, running down into the slot; tail = (a, c, R) material-inside
    circle of the rear tail; hump = (a, c, R) material-inside circle of the lower front."""
    tc, tr = np.array(tail[:2]), tail[2]
    xt, rn = nose
    p_tail = np.array([xt, tc[1] + math.sqrt(tr * tr - (xt - tc[0]) ** 2)])
    rc = tc + (p_tail - tc) / tr * (tr - rn)
    gn = lambda th: np.linalg.norm(rc + rn * np.array([math.cos(th), math.sin(th)]) - SLOT_C) - 18.6
    thn = root_scan(gn, math.radians(-200), math.radians(0), last=True)
    p_line = rc + rn * np.array([math.cos(thn), math.sin(thn)])
    a_fin = math.degrees(math.atan2(p_line[0] - SLOT_C[0], p_line[1] - SLOT_C[1]))
    uf = unit_v(a_fin)
    r_round = rn
    # tail: arc to where its tangent is at angle t_deg, then the tangent line up to z AIR_Z
    # (the arc reaches z 23.0 at the rear; the line continues in air)
    x23 = tc[0] + math.sqrt(tr * tr - (23.0 - tc[1]) ** 2)   # the crossing nearest the fin end
    p_t23 = np.array([x23, 23.0])
    tan = np.array([-(p_t23[1] - tc[1]), p_t23[0] - tc[0]])
    tan = tan / np.linalg.norm(tan)
    if tan[0] > 0:
        tan = -tan
    p_air = np.array([x23, AIR_Z])             # straight up from the body top, in air
    hc, hr = np.array(hump[:2]), hump[2]
    # hump arc from inside the slot (crossing R 18.6, between the flanks) to inside the pocket bowl
    g = lambda th: np.linalg.norm(hc + hr * np.array([math.cos(th), math.sin(th)]) - SLOT_C) - 18.6
    th0 = root_scan(g, math.radians(90), math.radians(270), last=False)
    p_h0 = hc + hr * np.array([math.cos(th0), math.sin(th0)])
    bowl_c, bowl_r = np.array(pk_geo["bowl_centre"]), pk_geo["bowl_r"]
    gb = lambda th: np.linalg.norm(hc + hr * np.array([math.cos(th), math.sin(th)]) - bowl_c) - (bowl_r - 0.35)
    th1 = root_scan(gb, math.radians(-60), math.radians(150), last=True)
    p_h1 = hc + hr * np.array([math.cos(th1), math.sin(th1)])
    p_f17 = SLOT_C + R_PATH * uf
    a_h0 = math.degrees(math.atan2(p_h0[0] - SLOT_C[0], p_h0[1] - SLOT_C[1]))
    p_s17 = SLOT_C + R_PATH * unit_v(a_h0 + 1.0)
    in_pocket = np.array([3.2, 15.5])
    segs = [("L", p_f17, p_line), ("A", rc, rn, p_line, p_tail, 1), ("A", tc, tr, p_tail, p_t23, 1),
            ("L", p_t23, p_air), ("L", p_air, (-7.6, AIR_Z)), ("L", (-7.6, AIR_Z), in_pocket), ("L", in_pocket, p_h1),
            ("A", hc, hr, p_h1, p_h0, 1), ("L", p_h0, p_s17), ("A", SLOT_C, R_PATH, p_s17, p_f17, 1)]
    geo = dict(fin_line_deg=round(a_fin, 3), nose_in_slot=p_line.round(4).tolist(), nose_centre=rc.round(4).tolist(),
               nose_r=rn, tail_centre=tc.round(4).tolist(), tail_r=round(tr, 4), tail_touch=p_tail.round(4).tolist(),
               tail_at_z23=p_t23.round(4).tolist(), tail_line_angle_deg=round(math.degrees(math.atan2(tan[1], tan[0])), 3),
               hump_centre=hc.round(4).tolist(), hump_r=round(hr, 4), hump_in_slot=p_h0.round(4).tolist(),
               hump_in_bowl=p_h1.round(4).tolist())
    return chain_poly(segs), geo


# ------------------------------------------------------------------ 3. FrontSpacer notch
def notch(low_dir_deg, low_through, e_r, up, x_back=5.6):
    """Lower line through low_through at low_dir_deg (from +x); end arc radius e_r tangent to it and internally
    tangent to the upper circle up = (a, c, R) (notch inside it)."""
    d = np.array([math.cos(math.radians(low_dir_deg)), math.sin(math.radians(low_dir_deg))])
    p0 = np.asarray(low_through, float)
    nl = np.array([-d[1], d[0]])               # left of the line going up-front = notch side
    uc, ur = np.array(up[:2]), up[2]
    # end centre: on the line offset by e_r (notch side), at distance ur - e_r from uc (front-most solution)
    f = lambda s: np.linalg.norm(p0 + s * d + e_r * nl - uc) - (ur - e_r)
    ss = np.linspace(0, 20, 4001)
    vals = [f(s) for s in ss]
    sols = [brentq(f, ss[i], ss[i + 1]) for i in range(len(ss) - 1) if vals[i] * vals[i + 1] < 0]
    s = max(sols)
    ec = p0 + s * d + e_r * nl
    t_low = p0 + s * d
    t_up = uc + (ec - uc) / np.linalg.norm(ec - uc) * ur
    # upper arc crosses the R5.8 cut-out circle (into air), then on 0.4 mm
    ang = np.linspace(0, 2 * math.pi, 72001)
    ring = uc[None, :] + ur * np.c_[np.cos(ang), np.sin(ang)]
    dd = np.abs(np.linalg.norm(ring - FS_A3_C, axis=1) - FS_A3_R)
    ok = (ring[:, 1] > 15.0) & (ring[:, 0] < 8.5) & (ring[:, 0] > 6.4)
    i = int(np.argmin(np.where(ok, dd, 9)))
    p_x = ring[i]
    a_x = math.atan2(p_x[1] - uc[1], p_x[0] - uc[0]) + 0.4 / ur
    p_air = uc + ur * np.array([math.cos(a_x), math.sin(a_x)])
    p_back = p0 + d * ((x_back - p0[0]) / d[0])
    p_rear = p0 + d * ((FS_REAR_X - p0[0]) / d[0])
    segs = [("L", p_back, t_low), ("A", ec, e_r, t_low, t_up, 1), ("A", uc, ur, t_up, p_air, 1),
            ("L", p_air, (x_back, p_air[1])), ("L", (x_back, p_air[1]), p_back)]
    geo = dict(lower_dir_deg=low_dir_deg, lower_at_rear_face=p_rear.round(4).tolist(), lower_touch=t_low.round(4).tolist(),
               end_centre=ec.round(4).tolist(), end_r=e_r, upper_centre=uc.round(4).tolist(), upper_r=round(ur, 4),
               upper_touch=t_up.round(4).tolist(), upper_meets_R5_8=p_x.round(4).tolist())
    return chain_poly(segs), geo


def main():
    inner = wkt.loads(REQ["inner"]).union(wkt.loads(REQ["fin"]))
    outer = wkt.loads(REQ["outer"])
    mat_in, mat_out = wkt.loads(REQ["mat_in"]), wkt.loads(REQ["mat_out"])
    fs05, fs_sec = wkt.loads(REQ["fs_req05"]), wkt.loads(REQ["fs_sec"])
    mb_in = Polygon(MB["groove_inner"]["pieces"][0]["outline_B"]).buffer(0)
    mb_out = unary_union([Polygon(p["outline_B"]) for p in MB["outer_through"]["pieces"]])
    mb_fs = Polygon(MB["frontspacer_notch"]["pieces"][0]["outline_B"]).buffer(0)
    old = chain_poly(OLD_POCKET)
    res = {"old_pocket_mm2": round(old.area, 3)}

    # 1. pocket: smallest bowl that keeps the outer sweep inside
    lower = outer.intersection(Point(3.0, 11.5).buffer(4.0))
    upper = outer.difference(Point(3.0, 11.5).buffer(4.0))
    zone = Point(3.0, 11.5).buffer(4.0)
    cache = ROOT / "scratch" / "cad_stow" / "pocket_best.json"
    best = json.loads(cache.read_text()) if cache.exists() else None
    for rb in [] if best else np.arange(1.1, 1.61, 0.05):
        for s_b in np.arange(-1.5, 0.31, 0.05):
            for q2 in np.arange(34.0, 40.01, 0.1):
                try:
                    pk, gk = pocket(round(rb, 2), round(s_b, 2), round(q2, 2), 59.0, -11.5)
                except ValueError:
                    continue
                if lower.difference(pk).area < 2e-4:
                    ex = pk.intersection(zone).difference(old).area
                    if best is None or ex < best[0]:
                        best = (ex, round(rb, 2), round(s_b, 2), round(q2, 2))
    cache.write_text(json.dumps(best))
    _, rb, s_b, q2 = best
    cache_q = ROOT / "scratch" / "cad_stow" / "pocket_top_best.json"
    best_q = json.loads(cache_q.read_text()) if cache_q.exists() else None
    for q in [] if best_q else np.arange(57.0, 61.01, 0.05):
        for tx in np.arange(-12.0, -9.49, 0.05):
            pk, gk = pocket(rb, s_b, q2, round(q, 2), round(tx, 2))
            if upper.difference(pk).area < 2e-4:
                ex = pk.difference(old).area
                if best_q is None or ex < best_q[0]:
                    best_q = (ex, round(q, 2), round(tx, 2))
    cache_q.write_text(json.dumps(best_q))
    pk, gk = pocket(rb, s_b, q2, best_q[1], best_q[2])
    res["pocket_params"] = dict(rb=rb, s_b=s_b, q2_deg=q2, q_deg=best_q[1], top_x=best_q[2])
    res["pocket"] = dict(geometry=gk, new_minus_old_mm2=round(pk.difference(old).area, 3),
                         old_not_in_new_mm2=round(old.difference(pk).area, 5),
                         **check(pk, outer.union(old.intersection(mat_out)), mb_out.union(old), mat_out))

    # 2. groove
    xs = np.arange(-24.25, -11.69, 0.05)
    tb = lower_boundary(inner, xs, 19.0, 23.2)
    tail = fit_upper_arc(tb, x0=[-27.0, -40.0, 63.0], above=[(-24.45, 23.0)])
    tail = [round(tail[0], 2), round(tail[1], 2), round(tail[2], 2)]
    while np.any(tb[:, 1] - (tail[1] + np.sqrt(tail[2] ** 2 - (tb[:, 0] - tail[0]) ** 2)) < -1e-4):
        tail[1] = round(tail[1] - 0.01, 2)
    res["tail_fit"] = dict(circle=tail, z_at_x_m24_45=round(tail[1] + math.sqrt(tail[2] ** 2 - (-24.45 - tail[0]) ** 2), 4),
                           max_gap_mm=round(float(np.max(tb[:, 1] - (tail[1] + np.sqrt(tail[2] ** 2 - (tb[:, 0] - tail[0]) ** 2)))), 4))
    slot = Point(*SLOT_C).buffer(R_OUT, 4096).difference(Point(*SLOT_C).buffer(14.9, 4096))   # CAD slot: air
    inner = inner.difference(slot)
    hb = lower_boundary(inner.difference(pk), np.arange(1.15, 3.31, 0.01), 9.0, 12.0)
    hump = fit_upper_arc(hb, x0=[3.0, 9.0, 1.7])
    hump = [round(hump[0], 2), round(hump[1], 2), round(hump[2], 2)]
    while np.any(hb[:, 1] - (hump[1] + np.sqrt(np.maximum(hump[2] ** 2 - (hb[:, 0] - hump[0]) ** 2, 0))) < -1e-4):
        hump[1] = round(hump[1] - 0.01, 2)
    zone = Point(-11.6, 19.3).buffer(1.5)
    noses = []
    for rn in (0.5, 0.6, 0.8, 1.0, 1.2, 1.5):
        for xt in np.arange(-12.4, -11.0, 0.02):
            try:
                gv, gg = groove((round(xt, 2), rn), tail, hump, gk)
            except Exception:
                continue
            u = gv.union(pk)
            if inner.difference(u).intersection(zone).area < 2e-4:
                noses.append((u.intersection(mat_in).intersection(zone).difference(inner).area, rn, round(xt, 2)))
    _, rn, xt = min(noses)
    gv, gg = groove((xt, rn), tail, hump, gk)
    res["groove"] = dict(geometry=gg, **check(gv.union(pk), inner, mb_in.union(pk), mat_in))
    res["groove"]["groove_alone_in_material_mm2"] = round(gv.difference(pk).intersection(mat_in).area, 3)

    # 3. notch
    lb = np.asarray(fs05.exterior.coords)
    d0 = math.degrees(math.atan2(9.13 - 1.52, 10.82 - 6.51))
    # lower line: support line of the required region at MID-BR's direction (+-1 deg, least area)
    upts = np.array([q for q in lb if q[1] > 11.0 and q[0] > 7.5 and q[1] < 17.5 and
                     (q - np.array([7.5, 17.3])) @ np.array([0.9, 0.42]) > -0.2])

    def enclose(p):
        dd = np.linalg.norm(upts - p[:2], axis=1)
        return np.sum(p[2] - dd) + np.sum(np.maximum(dd - p[2], 0) ** 2) * 1e6

    fit = minimize(enclose, [2.0, 11.0, 8.0], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-10, maxiter=40000)).x
    up = [round(fit[0], 2), round(fit[1], 2), round(fit[2], 2)]
    while np.any(np.linalg.norm(upts - np.array(up[:2]), axis=1) > up[2] + 1e-4):
        up[2] = round(up[2] + 0.01, 2)
    best_n = None
    for ddeg in np.arange(round(d0) - 1.0, round(d0) + 1.01, 0.1):
        d = np.array([math.cos(math.radians(ddeg)), math.sin(math.radians(ddeg))])
        nl = np.array([-d[1], d[0]])
        off = min((p - np.array([6.5, 1.5])) @ nl for p in lb)
        p0 = np.array([6.5, 1.5]) + off * nl
        p0 = p0 + d * ((FS_REAR_X - p0[0]) / d[0])
        for er in (1.1, 1.15, 1.2, 1.25, 1.3, 1.4, 1.5):
            try:
                nt, ng = notch(round(ddeg, 2), p0, er, up)
            except Exception:
                continue
            if fs05.difference(nt).area < 2e-4:
                ex = nt.intersection(fs_sec).area
                if best_n is None or ex < best_n[0]:
                    best_n = (ex, round(ddeg, 2), p0, er, up)
    res["notch_upper_fit"] = dict(circle=up, points=len(upts))
    _, ddeg, p0, er, up = best_n
    nt, ng = notch(ddeg, p0, er, up)
    res["notch"] = dict(geometry=ng, **check(nt, fs05, mb_fs, fs_sec))
    holes = [Polygon(i) for i in fs_sec.interiors]
    res["notch"]["wall_to_M3_holes_mm_mesh"] = [round(nt.distance(h), 3) for h in holes]
    hole_cad = [Point(10.3003, 18.0).buffer(1.6, 256), Point(9.5003, 1.0).buffer(1.6, 256)]
    res["notch"]["wall_to_M3_holes_mm_cad"] = [round(nt.distance(h), 3) for h in hole_cad]
    res["notch"]["fs_req03_in_notch_missing_mm2"] = round(wkt.loads(REQ["fs_req"]).difference(nt).area, 4)
    return res


if __name__ == "__main__":
    r = main()
    OUT.write_text(json.dumps(r, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(r, indent=1))
