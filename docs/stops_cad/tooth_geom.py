"""STOPS-CAD: the sear tooth of TRIG-STOPS2 redrawn as real lines and arcs (Sear.SLDPRT sketch frame (u, v), as CAD-D2:
x_B = Sx + v, z_B = Sz - u at the latch pose, S = (-195.4327, 9.5901)).
The trimmed outlines of docs/trig_stops2/stops2.json (tooth.*.outline_B_latch_pose) are the allowed region: each new
outline must lie inside (allowed tooth region) U (existing plate), and keep the R3.30 hollow.
    python docs/stops_cad/tooth_geom.py   -> docs/stops_cad/tooth_geom.json
"""
import json
import math
from pathlib import Path

from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
S = (-195.4327, 9.5901)
CC = (-7.862, -2.961)          # hollow centre, part (u, v)
RH = 3.30


def uv(x, z):
    return (S[1] - z, x - S[0])


def pol(c, r, a_deg):
    a = math.radians(a_deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def ang(c, p):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def arc_pts(c, r, a0, a1, n=60):
    return [pol(c, r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def line_line(p, d, q, e):
    den = d[0] * e[1] - d[1] * e[0]
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + t * d[0], p[1] + t * d[1])


def unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n)


def fillet(p_prev, corner, p_next, r):
    """Fillet of radius r between segments corner->p_prev and corner->p_next (straight lines): centre, tangent points."""
    a = unit((p_prev[0] - corner[0], p_prev[1] - corner[1]))
    b = unit((p_next[0] - corner[0], p_next[1] - corner[1]))
    half = math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1]))) / 2
    dist = r / math.tan(half)
    bis = unit((a[0] + b[0], a[1] + b[1]))
    c = (corner[0] + bis[0] * r / math.sin(half), corner[1] + bis[1] * r / math.sin(half))
    return c, (corner[0] + a[0] * dist, corner[1] + a[1] * dist), (corner[0] + b[0] * dist, corner[1] + b[1] * dist)


def tip(P, dline, r_tip):
    """Tip arc centre T: |T-CC| = RH + r_tip, distance r_tip from the line through P along dline (material side)."""
    n = (dline[1], -dline[0])                     # right-hand normal of an upward line = toward +u (material)
    best = None
    for i in range(36000):
        a = 90 + i * 0.001
        T = pol(CC, RH + r_tip, a)
        f = n[0] * (T[0] - P[0]) + n[1] * (T[1] - P[1]) - r_tip
        if best is None or abs(f) < abs(best[0]):
            best = (f, T, a)
    return best[1], best[2], n


def build_centre():
    E20, S21 = (-3.7361, -3.6431), (-3.0041, 0.5273)      # Sketch1: Arc20 end / Arc21 start (Line26's ends)
    d26 = unit((S21[0] - E20[0], S21[1] - E20[1]))
    H1 = pol(CC, RH, 40.0)
    J1 = line_line(E20, d26, H1, unit((H1[0] + 3.466, H1[1] + 2.097)))
    P, dl = (-10.246, 0.495), unit((0.475, 0.823))       # TRIG-STOPS2's left flank, 0.03 inside
    T, aT, n = tip(P, dl, 0.5)
    TP1 = pol(CC, RH, aT)                                 # hollow -> tip arc
    TP2 = (T[0] - n[0] * 0.5, T[1] - n[1] * 0.5)          # tip arc -> left flank
    A = line_line(P, dl, (0, 1.30), (1, 0))
    B, C = (-7.90, 1.80), (-5.00, 1.80)
    fa = fillet(TP2, A, B, 0.5)
    fb = fillet(A, B, C, 0.5)
    fc = fillet(B, C, S21, 0.5)
    fj = fillet(E20, J1, H1, 1.1)
    # concave R1.1 between C->S21 and Arc21 (R3.05 about the pivot (0,0)): centre at 3.05 + 1.1 from the pivot,
    # 1.1 from the line, on the open side
    dcs = unit((S21[0] - C[0], S21[1] - C[1]))
    nl = (-dcs[1], dcs[0])                                # left normal of C->S21 (open side, away from material)
    best = None
    for i in range(20000):
        a = 90 + i * 0.005
        Q = pol((0, 0), 4.15, a)
        f = nl[0] * (Q[0] - C[0]) + nl[1] * (Q[1] - C[1]) - 1.1
        if best is None or abs(f) < abs(best[0]):
            best = (f, Q, a)
    Q = best[1]
    q1 = (Q[0] - nl[0] * 1.1, Q[1] - nl[1] * 1.1)          # on the line
    q2 = pol((0, 0), 3.05, best[2])                         # on Arc21
    ent = [("line", E20, fj[1]), ("arc", fj[0], 1.1, fj[1], fj[2]), ("line", fj[2], H1),
           ("arc", CC, RH, H1, TP1), ("arc", T, 0.5, TP1, TP2), ("line", TP2, fa[1]), ("arc", fa[0], 0.5, fa[1], fa[2]),
           ("line", fa[2], fb[1]), ("arc", fb[0], 0.5, fb[1], fb[2]), ("line", fb[2], fc[1]),
           ("arc", fc[0], 0.5, fc[1], fc[2]), ("line", fc[2], q1), ("arc", Q, 1.1, q1, q2)]
    return ent, {"E20": E20, "S21": S21, "J1": J1, "H1": H1, "T": T, "A": A, "B": B, "C": C, "arc21_new_start": q2}


def fillet_line_circle(P, dirv, open_normal, cc, rc, r, a_lo, a_hi, outside=True):
    """Concave fillet r between a line (through P, along dirv) and a circle (cc, rc) whose material is inside it:
    centre at rc + r from cc and r from the line on the open side."""
    best = None
    n = int((a_hi - a_lo) / 0.002)
    for i in range(n):
        a = a_lo + i * 0.002
        Q = pol(cc, rc + r, a)
        f = open_normal[0] * (Q[0] - P[0]) + open_normal[1] * (Q[1] - P[1]) - r
        if best is None or abs(f) < abs(best[0]):
            best = (f, Q, a)
    Q = best[1]
    return Q, (Q[0] - open_normal[0] * r, Q[1] - open_normal[1] * r), pol(cc, rc, best[2]), best[0]


def build_cheek():
    """Cheek tooth, STOPS-CAD revision 2: the centre plate's tip (nose r0.5 at the same place) and a 50 deg upper flank
    into the head, so the cheeks (|y| 3.5..5.25) keep >= 0.2 mm from the nut-stop sleeve (it spans the inner plate gap,
    y -5.3..+5.3) over the closing swing to +3.2 deg and clear the Tensioner's arms (|y| >= 3.95) on the opening swing.
    TRIG-STOPS2's taller cheek tip (flat end at u -11.05) assumed neither part is in the cheek planes."""
    A3s = (-4.0523, -1.2823)                               # CheekSketch: Arc3 start (Line2's lower end)
    HC, RHEAD = (-5.6006, 3.299), 3.3                       # head Arc2
    H1 = pol(CC, RH, 40.0)
    UF = -10.27                                             # nose reach, as the centre plate's
    cphi = (UF + 0.5 - CC[0]) / (RH + 0.5)
    phi = math.degrees(math.acos(cphi))
    T1 = pol(CC, RH + 0.5, phi)
    TP1 = pol(CC, RH, phi)
    al = math.radians(50.0)
    du = (math.cos(al), math.sin(al))
    n = (-du[1], du[0])                                     # upper-left normal (open side)
    TP2 = (T1[0] + 0.5 * n[0], T1[1] + 0.5 * n[1])
    Qf, q1, q2, res = fillet_line_circle(TP2, du, n, HC, RHEAD, 0.75, 150, 235)
    ent = [("line", A3s, H1), ("arc", CC, RH, H1, TP1), ("arc", T1, 0.5, TP1, TP2), ("line", TP2, q1),
           ("arc", Qf, 0.75, q1, q2)]
    return ent, {"A3s": A3s, "H1": H1, "T1": T1, "TP1": TP1, "TP2": TP2, "arc2_new_end": q2, "fillet_residual": res}


def nut_sleeve_clearance(ent, th_range=(-48.6, 3.2), step=0.1):
    """Least distance from the outline to the nut-stop sleeve (OD 6.5 at B(-192.0, 22.4)) over the sear's swing."""
    pts = sample(ent)
    best = None
    th = th_range[0]
    dx, dz = -192.0 - S[0], 22.4 - S[1]
    while th <= th_range[1] + 1e-9:
        t = math.radians(th)
        # the sleeve centre seen in the sear's part frame at sear angle th (twin sign: + closes)
        pdx = dx * math.cos(t) - dz * math.sin(t)
        pdz = dx * math.sin(t) + dz * math.cos(t)
        c = (-pdz, pdx)
        d = min(math.dist(p, c) for p in pts) - 3.25
        if best is None or d < best[0]:
            best = (d, th)
        th += step
    return {"min_gap_mm": round(best[0], 3), "at_deg": round(best[1], 2)}


def arc_dir(c, r, p0, p1, ccw, n=60):
    a0, a1 = ang(c, p0), ang(c, p1)
    if ccw:
        while a1 <= a0:
            a1 += 360
    else:
        while a1 >= a0:
            a1 -= 360
    return arc_pts(c, r, a0, a1, n)


def old_cheek():
    """CheekSketch's closed outline (read from Sear.SLDPRT 2026-12-15, before this task)."""
    O = (0.0, 0.0)
    pts = arc_dir(O, 3.05, (2.6402, -1.5271), (1.6479, 2.5665), True)
    pts += arc_dir((-5.6006, 3.299), 3.3, (-3.8176, 6.0759), (-7.1649, 0.3933), True)
    pts += arc_dir((-4.55, -2.2069), 1.05, (-4.0523, -1.2823), (-3.5158, -2.3884), False)
    pts += arc_dir((-1.4707, -4.0407), 2.3, (-3.7361, -3.6431), (0.5203, -5.1922), True)
    return Polygon(pts).buffer(0)


def old_centre_local():
    """Sketch1's outline near the tooth: Line26, Arc21 and the pivot side (enough to subtract the old plate)."""
    pts = arc_dir((-1.4707, -4.0407), 2.3, (0.5597, -5.1211), (-3.7361, -3.6431), False)
    pts += arc_dir((0.0, 0.0), 3.05, (-3.0041, 0.5273), (2.0092, 2.2947), False)
    pts += [(2.4164, 1.9382), (7.3474, -2.3795), (2.0158, -4.7075)]
    return Polygon(pts).buffer(0)


def sample(ent):
    pts = []
    for e in ent:
        if e[0] == "line":
            pts += [e[1], e[2]]
        else:
            c, r, p0, p1 = e[1], e[2], e[3], e[4]
            a0, a1 = ang(c, p0), ang(c, p1)
            # shortest way round
            da = (a1 - a0 + 180) % 360 - 180
            pts += arc_pts(c, r, a0, a0 + da, 40)
    return pts


def main():
    d = json.loads((ROOT / "docs/trig_stops2/stops2.json").read_text(encoding="utf-8"))
    allowed = Polygon([uv(x, z) for x, z in d["tooth"]["centre"]["outline_B_latch_pose"]])
    ent, pts = build_centre()
    chain = sample(ent)
    # the new material: chain closed through the old plate boundary (Line26 from S21 back to E20 is the old edge)
    new = Polygon(chain + [pts["S21"], pts["E20"]]).buffer(0)
    old_side = old_centre_local()
    outside_old = new.difference(old_side)
    viol = outside_old.difference(allowed.buffer(0.005))
    # least distance from the new outline (outside the old plate) to the allowed boundary
    out = {"centre": {"entities": [[e[0]] + [list(map(lambda v: round(v, 4), x)) if isinstance(x, tuple) else round(x, 4)
                                             for x in e[1:]] for e in ent],
                      "points": {k: [round(v[0], 4), round(v[1], 4)] for k, v in pts.items()},
                      "added_area_mm2": round(outside_old.area, 3), "allowed_area_mm2": round(allowed.area, 3),
                      "outside_allowed_mm2": round(viol.area, 5)}}
    allowed_k = Polygon([uv(x, z) for x, z in d["tooth"]["cheek"]["outline_B_latch_pose"]])
    ent, pts = build_cheek()
    chain = sample(ent)
    head_pts = [pol((-5.6006, 3.299), 3.3, a) for a in range(int(ang((-5.6006, 3.299), pts["arc2_new_end"])), 242)]
    new = Polygon(chain + head_pts + [pts["A3s"]]).buffer(0)
    new = new.difference(old_cheek())
    viol = new.difference(allowed_k.buffer(0.005))
    out["centre"]["nut_sleeve_clearance"] = nut_sleeve_clearance(build_centre()[0])
    out["cheek"] = {"nut_sleeve_clearance": nut_sleeve_clearance(ent), "entities": [[e[0]] + [list(map(lambda v: round(v, 4), x)) if isinstance(x, tuple) else round(x, 4)
                                         for x in e[1:]] for e in ent],
                    "points": {k: ([round(v[0], 4), round(v[1], 4)] if isinstance(v, tuple) else v) for k, v in pts.items()},
                    "added_area_mm2_incl_old_sliver": round(new.area, 3), "allowed_area_mm2": round(allowed_k.area, 3),
                    "outside_allowed_mm2": round(viol.area, 5), "outside_allowed_bounds": [round(v, 3) for v in viol.bounds] if viol.area else None}
    print(json.dumps(out, indent=1))
    (Path(__file__).with_suffix(".json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
