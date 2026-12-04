"""CAD-D5: exact lines and arcs for the trigger halves (TRIG-HW 8.2), frame B (mm, deg).

Pure Python (no numpy / shapely), so the same file is exec'd inside the SolidWorks script and run here.

    python docs/cad/CAD-D5/trigger_d5_geometry.py     -> prints the entities, writes trigger_d5_entities.json

Values: design values from TRIG-HW (docs/handoffs/TRIG-HW.md 8.2, docs/trigger_hw/trig_hw.json), recomputed from
TRIG-HW's own construction (bolt_geometry) to full precision. The existing outline entities (boss R4 about the pivot,
rear edge R40) are passed in from the CAD (read live in SolidWorks, or from trigL_sketch1_before_B.json).
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------- TRIG-HW design values (frame B)
PT = (-215.89, 6.0)              # trigger pivot (TRIG-FIX)
BUSH = (-222.90, 6.50)           # eccentric-bush axis
E = 0.20                         # bush eccentricity
R_BOLT = 2.0
CLEAR = 0.10
SAFE_GAP = 0.08
WALL = 1.5
OT_REL = 20.5
GROOVE_D = 2.6
PLUNGER_D, PLUNGER_LEN_TRIGHW, CHANNEL_LEN = 2.8, 5.0, 24.4
DE_SPRING = 3.8
WALL_T = 1.2                     # 7075 wall round the channel (TRIG-HW)
R_BLEND = 1.1                    # lock 6: internal corners >= R1.1
R_RELIEF = 0.6                   # spring-seat corner reliefs (R0.6 strict minimum, CAD-D5 round 3)
# CAD-D5 decision 3: plunger 6.5 long, spring seat moved so the spring keeps TRIG-HW's installed 24.66 mm
PLUNGER_LEN = 6.5
L_SPRING_REST = 24.66


def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def norm(a): return math.hypot(a[0], a[1])
def unit(a): n = norm(a); return (a[0] / n, a[1] / n)
def polar(c, r, deg): return (c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg)))
def ang(c, p): return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def circle_circle(c1, r1, c2, r2, hint):
    d = norm(sub(c2, c1))
    a = (d * d + r1 * r1 - r2 * r2) / (2 * d)
    h = math.sqrt(max(r1 * r1 - a * a, 0.0))
    u = unit(sub(c2, c1)); v = (-u[1], u[0])
    base = add(c1, mul(u, a))
    s = [add(base, mul(v, h)), add(base, mul(v, -h))]
    return min(s, key=lambda p: norm(sub(p, hint)))


def circle_line(c, r, q, d, hint):
    """Circle (c, r) with the line q + t d (d unit)."""
    w = sub(q, c)
    b = dot(w, d); cc = dot(w, w) - r * r
    disc = math.sqrt(max(b * b - cc, 0.0))
    s = [add(q, mul(d, -b + disc)), add(q, mul(d, -b - disc))]
    return min(s, key=lambda p: norm(sub(p, hint)))


def bolt():
    """TRIG-HW bolt_geometry(), exact."""
    rhat = unit(sub(BUSH, PT))
    C0 = add(BUSH, mul(rhat, E))
    rb = norm(sub(C0, PT))
    phi0 = ang(PT, C0)
    rc = rb - E / 2
    half = R_BOLT + CLEAR + E / 2
    # rest end: the slot's rest-end cap just contains the bolt disc -> cap centre angle a0 with
    # |C0 - cap| + R_BOLT = half (TRIG-HW bisection, solved in closed form)
    # cap centre at PT + rc (cos a, sin a); distance to C0 = half - R_BOLT = 0.2
    dist = half - R_BOLT
    # law of cosines: dist^2 = rb^2 + rc^2 - 2 rb rc cos(da)
    da = math.degrees(math.acos((rb * rb + rc * rc - dist * dist) / (2 * rb * rc)))
    a0 = phi0 + da
    a1 = phi0 + OT_REL - da
    return {"C0": C0, "rb": rb, "phi0": phi0, "rc": rc, "half": half, "a0": a0, "a1": a1,
            "C1": polar(PT, rc, a0), "C2": polar(PT, rc, a1), "rhat": rhat}


def channel(bg):
    tang = unit((-(bg["C0"][1] - PT[1]), bg["C0"][0] - PT[0]))     # CCW tangent, toward overtravel
    p0 = add(bg["C0"], mul(tang, R_BOLT))
    n_rear = (tang[1], -tang[0])                                   # unit normal pointing to the rear (-x)
    return {"d": tang, "p0": p0, "n": n_rear,
            "pm": add(p0, mul(tang, PLUNGER_LEN_TRIGHW + 0.5)),
            "p1_trighw": add(p0, mul(tang, PLUNGER_LEN_TRIGHW + CHANNEL_LEN + 0.5)),
            "p1": add(p0, mul(tang, PLUNGER_LEN + L_SPRING_REST))}


def outline(boss_c, boss_r, r40_c, r40_r):
    """New rear outline chain of Sketch1 (frame B), from the boss arc to the rear edge arc.

    Returns the entities in order and the two trim points on the existing arcs."""
    bg = bolt(); ch = channel(bg)
    Rout = bg["rc"] + bg["half"] + WALL           # 10.8278
    Rcap = bg["half"] + WALL                      # 3.70
    C1, C2 = bg["C1"], bg["C2"]
    d, n, p0 = ch["d"], ch["n"], ch["p0"]
    w1 = PLUNGER_D / 2 + 0.05 + WALL_T            # 2.65
    w2 = DE_SPRING / 2 + 0.05 + WALL_T            # 3.15
    r = R_BLEND
    ents = []
    # blend 1: boss (convex) / cap1 (convex), concave fillet above the junction
    F1 = circle_circle(boss_c, boss_r + r, C1, Rcap + r, hint=(-219.6, 10.5))
    t_boss = add(boss_c, mul(unit(sub(F1, boss_c)), boss_r))
    t_c1a = add(C1, mul(unit(sub(F1, C1)), Rcap))
    ents.append(("A", "blend1 R1.1", F1, r, t_boss, t_c1a, "cw"))
    out_a = polar(PT, Rout, bg["a0"]); out_b = polar(PT, Rout, bg["a1"])
    ents.append(("A", "cap1 R3.70", C1, Rcap, t_c1a, out_a, "ccw"))
    ents.append(("A", "outer R10.828", PT, Rout, out_a, out_b, "ccw"))
    # blend 2: cap2 (convex) / tower rear line L1 (offset w1, material on the -n side)
    q1 = add(p0, mul(n, w1 + r))
    F2 = circle_line(C2, Rcap + r, q1, d, hint=(-226.9, 2.2))
    t_c2 = add(C2, mul(unit(sub(F2, C2)), Rcap))
    t_l1a = add(F2, mul(n, -r))
    ents.append(("A", "cap2 R3.70", C2, Rcap, out_b, t_c2, "ccw"))
    ents.append(("A", "blend2 R1.1", F2, r, t_c2, t_l1a, "cw"))
    # S-curve 2.65 -> 3.15, ending on L2 at t = 5.5 (the wide wall is reached where the spring section starts)
    h = w2 - w1
    s = math.sqrt(4 * r * r - (2 * r - h) ** 2)
    tB = PLUNGER_LEN_TRIGHW + 0.5
    cB = add(p0, add(mul(d, tB), mul(n, w2 - r)))                 # convex arc, centre in the material
    cA = add(p0, add(mul(d, tB - s), mul(n, w1 + r)))             # concave arc, centre in the void
    t_l1b = add(cA, mul(n, -r))
    mid = add(cA, mul(unit(sub(cB, cA)), r))
    t_l2a = add(cB, mul(n, r))
    ents.append(("L", "tower rear 2.65", t_l1a, t_l1b))
    ents.append(("A", "S-curve concave R1.1", cA, r, t_l1b, mid, "cw"))
    ents.append(("A", "S-curve convex R1.1", cB, r, mid, t_l2a, "ccw"))
    # blend 3: L2 (offset w2) / rear edge R40 (concave: the material is outside that circle)
    q3 = add(p0, mul(n, w2 + r))
    F3 = circle_line(r40_c, r40_r - r, q3, d, hint=(-224.0, -14.0))
    t_l2b = add(F3, mul(n, -r))
    t_r40 = add(r40_c, mul(unit(sub(F3, r40_c)), r40_r))
    ents.append(("L", "tower rear 3.15", t_l2a, t_l2b))
    ents.append(("A", "blend3 R1.1", F3, r, t_l2b, t_r40, "cw"))
    return {"bolt": bg, "channel": ch, "entities": ents, "boss_trim": t_boss, "r40_trim": t_r40,
            "Rout": Rout, "Rcap": Rcap, "w1": w1, "w2": w2}


def slot_left(bg):
    """TriggerLeft through slot: annulus rc +- half from a0 to a1, caps R half at C1, C2."""
    ri, ro = bg["rc"] - bg["half"], bg["rc"] + bg["half"]
    C1, C2 = bg["C1"], bg["C2"]
    return [("A", "slot outer", PT, ro, polar(PT, ro, bg["a0"]), polar(PT, ro, bg["a1"]), "ccw"),
            ("A", "slot cap OT", C2, bg["half"], polar(PT, ro, bg["a1"]), polar(PT, ri, bg["a1"]), "ccw"),
            ("A", "slot inner", PT, ri, polar(PT, ri, bg["a1"]), polar(PT, ri, bg["a0"]), "cw"),
            ("A", "slot cap rest", C1, bg["half"], polar(PT, ri, bg["a0"]), polar(PT, ro, bg["a0"]), "ccw")]


def keyhole_right(bg, r_blend=0.3):
    """TriggerRight keyhole: obround pocket R(2+gap) from C0 to C0 - e rhat, plus a groove slot about PT
    (rc +- (1.3 + clear + e/2)) from phi0 to phi0 + OT_REL + 1, convex blends R0.3 where the slot meets the pocket."""
    C0, rhat = bg["C0"], bg["rhat"]
    A = sub(C0, mul(rhat, E))                      # = BUSH
    Rp = R_BOLT + SAFE_GAP                         # 2.08
    hw = GROOVE_D / 2 + CLEAR + E / 2              # 1.50
    rc = bg["rc"]
    ri, ro = rc - hw, rc + hw
    g0, g1 = bg["phi0"], bg["phi0"] + OT_REL + 1.0
    G0, G1 = polar(PT, rc, g0), polar(PT, rc, g1)
    # pocket = union of two discs Rp at C0 and A plus the band between (tangent lines along rhat)
    v = (-rhat[1], rhat[0])
    # slot sides meet the pocket circles; convex blend R0.3 (material corner) at each junction:
    # fillet circle in the material, tangent externally to the pocket circle and to the slot side circle.
    # outer side (ro, material outside the ro circle -> concave void boundary ... material outside): the fillet
    # centre sits at ro + r from PT and Rp + r from the pocket disc centre that the side meets.
    def meet(rr):
        """The pocket disc whose circle forms the union boundary where the slot wall rr leaves the pocket."""
        for c, other in ((C0, A), (A, C0)):
            p = circle_circle(PT, rr, c, Rp, hint=polar(PT, rr, g0 + 15))
            if norm(sub(p, other)) >= Rp - 1e-9:
                return c, p
        raise ValueError("no pocket junction")
    co, p_out = meet(ro)
    ci, p_in = meet(ri)
    Fo = circle_circle(PT, ro + r_blend, co, Rp + r_blend, hint=p_out)
    Fi = circle_circle(PT, ri - r_blend, ci, Rp + r_blend, hint=p_in)
    to_slot = add(PT, mul(unit(sub(Fo, PT)), ro)); to_pock = add(co, mul(unit(sub(Fo, co)), Rp))
    ti_slot = add(PT, mul(unit(sub(Fi, PT)), ri)); ti_pock = add(ci, mul(unit(sub(Fi, ci)), Rp))
    return {"A": A, "C0": C0, "Rp": Rp, "ri": ri, "ro": ro, "hw": hw, "G0": G0, "G1": G1, "g1": g1,
            "Fo": Fo, "Fi": Fi, "to_slot": to_slot, "to_pock": to_pock, "ti_slot": ti_slot, "ti_pock": ti_pock,
            "v": v}


def channel_profile(ch, r=R_BLEND):
    """Spring channel (pocket 1.95 deep from y 0 in each half): narrow 2.9 from C0 (inside the slot / keyhole void)
    to t = 5.5, R1.1 transition to 3.9, flat spring seat at p1 with R0.6 corner reliefs past it."""
    d, n, p0 = ch["d"], ch["n"], ch["p0"]
    a, b = PLUNGER_D / 2 + 0.05, DE_SPRING / 2 + 0.05             # 1.45, 1.95
    tS, tE = -R_BOLT, PLUNGER_LEN + L_SPRING_REST                  # start at C0, seat at p1
    tm = PLUNGER_LEN_TRIGHW + 0.5
    s = math.sqrt(r * r - (a - (b - r)) ** 2)
    P = lambda t, o: add(p0, add(mul(d, t), mul(n, o)))
    side = []
    for sg in (1, -1):
        side.append({"start": P(tS, sg * a), "kink": P(tm, sg * a), "tc": P(tm + s, sg * (b - r)),
                     "tw": P(tm + s, sg * b), "sc": P(tE - r, sg * (b - r)), "se": P(tE - r, sg * b),
                     "sb": P(tE, sg * (b - r))})
    return {"a": a, "b": b, "tS": tS, "tE": tE, "tm": tm, "s": s, "sides": side, "seat": P(tE, 0.0)}


def main():
    here = Path(__file__).resolve().parent
    before = json.loads((here / "trigL_sketch1_before_B.json").read_text())
    boss = [e for e in before if e[0] == "A" and abs(e[2] - 4.0) < 1e-6 and abs(e[3][0] + 215.89) < 1e-3][0]
    r40 = [e for e in before if e[0] == "A" and abs(e[2] - 40.0) < 1e-6][0]
    o = outline(tuple(boss[3]), boss[2], tuple(r40[3]), r40[2])
    bg, ch = o["bolt"], o["channel"]
    kh = keyhole_right(bg); cp = channel_profile(ch)
    rnd = lambda p: [round(p[0], 4), round(p[1], 4)]
    res = {"bolt": {k: (rnd(v) if isinstance(v, tuple) else round(v, 5)) for k, v in bg.items()},
           "channel": {k: rnd(v) for k, v in ch.items()},
           "outline": [[e[0], e[1]] + [rnd(x) if isinstance(x, tuple) else (round(x, 4) if isinstance(x, float) else x)
                                       for x in e[2:]] for e in o["entities"]],
           "trim": {"boss": rnd(o["boss_trim"]), "r40": rnd(o["r40_trim"])},
           "slot_left": [[e[0], e[1]] + [rnd(x) if isinstance(x, tuple) else (round(x, 4) if isinstance(x, float) else x)
                                         for x in e[2:]] for e in slot_left(bg)],
           "keyhole_right": {k: (rnd(v) if isinstance(v, tuple) else round(v, 5)) for k, v in kh.items()},
           "channel_profile": {"a": cp["a"], "b": cp["b"], "tS": cp["tS"], "tE": round(cp["tE"], 4), "tm": cp["tm"],
                               "seat": rnd(cp["seat"])}}
    (here / "trigger_d5_entities.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()


def thinning_profile(screw_c, r_sep, front_pt, a_exit=225.0, x_rear=-240.0, x_front=-205.0, z_bot=-46.0, ext=6.0):
    """Blade thinning (Cut-Extrude5, 1.5 deep from the outer face): the CAD-D3 separator arc R r_sep about the lower
    M3 screw, from the front-edge point clockwise (in B) to a_exit, then a tangent line to the rear (CAD-D5 decision 5),
    a tangent extension past the front edge, and a closing loop outside the part."""
    a0 = ang(screw_c, front_pt)
    S = polar(screw_c, r_sep, a_exit)
    th = math.radians(a_exit)
    v_cw = (math.sin(th), -math.cos(th))                     # direction of travel, clockwise in B
    Q = add(S, mul(v_cw, (x_rear - S[0]) / v_cw[0]))
    th0 = math.radians(a0)
    v_ccw = (-math.sin(th0), math.cos(th0))                  # leaving the front point the other way
    E1 = add(front_pt, mul(v_ccw, ext))
    E2 = add(E1, mul(v_ccw, (x_front - E1[0]) / v_ccw[0]))
    return {"a0": a0, "S": S, "Q": Q, "E2": E2,
            "entities": [("A", "separator", screw_c, r_sep, front_pt, S, "cw"),
                         ("L", "exit", S, Q), ("L", "rear", Q, (x_rear, z_bot)), ("L", "bottom", (x_rear, z_bot), (x_front, z_bot)),
                         ("L", "front", (x_front, z_bot), E2), ("L", "front ext", E2, front_pt)]}


def channel_entities(ch, r=R_BLEND):
    """Closed loop of the spring channel (frame B): ('L', name, p, q) / ('A', name, c, R, p, q, 'ccw'|'cw')."""
    cp = channel_profile(ch, r)
    d, n, p0 = ch["d"], ch["n"], ch["p0"]
    P = lambda t, o: add(p0, add(mul(d, t), mul(n, o)))
    a, b, tS, tE, tm, s = cp["a"], cp["b"], cp["tS"], cp["tE"], cp["tm"], cp["s"]
    ents = [("L", "start", P(tS, -a), P(tS, a))]
    # rear side (+n): the (t, o) frame is mirrored with respect to B, so (t,o)-clockwise arcs are ccw in B
    ents += [("L", "narrow rear", P(tS, a), P(tm, a)),
             ("A", "transition rear R1.1", P(tm + s, b - r), r, P(tm, a), P(tm + s, b), "ccw"),
             ("L", "wide rear", P(tm + s, b), P(tE, b)),
             # CAD-D5 round 3: the spring's square ground end sits on a flat seat; its corners get R0.6 reliefs past the
             # seat plane (lock 6: a square mating part gets a relief), so the seat stays at tE and the walls stay 1.2
             ("A", "seat relief rear R0.6", P(tE, b - R_RELIEF), R_RELIEF, P(tE, b), P(tE, b - 2 * R_RELIEF), "ccw"),
             ("L", "spring seat", P(tE, b - 2 * R_RELIEF), P(tE, -(b - 2 * R_RELIEF))),
             ("A", "seat relief front R0.6", P(tE, -(b - R_RELIEF)), R_RELIEF, P(tE, -(b - 2 * R_RELIEF)), P(tE, -b), "ccw"),
             ("L", "wide front", P(tE, -b), P(tm + s, -b)),
             ("A", "transition front R1.1", P(tm + s, -(b - r)), r, P(tm + s, -b), P(tm, -a), "ccw"),
             ("L", "narrow front", P(tm, -a), P(tS, -a))]
    return ents


def keyhole_entities(bg, r_blend=0.3):
    """Closed loop of TriggerRight's keyhole (frame B), traversed with the void on the left."""
    kh = keyhole_right(bg, r_blend)
    A, C0, Rp, ri, ro, g1 = kh["A"], kh["C0"], kh["Rp"], kh["ri"], kh["ro"], kh["g1"]
    rhat = bg["rhat"]; up = (-kh["v"][0], -kh["v"][1])        # -v: the side away from the groove
    tA, tC = add(A, mul(up, Rp)), add(C0, mul(up, Rp))
    G1 = kh["G1"]
    o1, i1 = polar(PT, ro, g1), polar(PT, ri, g1)
    hw = kh["hw"]
    return [("A", "pocket inner R2.08", A, Rp, kh["ti_pock"], tA, "ccw"),
            ("L", "pocket flat", tA, tC),
            ("A", "pocket outer R2.08", C0, Rp, tC, kh["to_pock"], "ccw"),
            ("A", "blend outer R0.3", kh["Fo"], r_blend, kh["to_pock"], kh["to_slot"], "cw"),
            ("A", "groove outer", PT, ro, kh["to_slot"], o1, "ccw"),
            ("A", "groove cap R1.5", G1, hw, o1, i1, "ccw"),
            ("A", "groove inner", PT, ri, i1, kh["ti_slot"], "cw"),
            ("A", "blend inner R0.3", kh["Fi"], r_blend, kh["ti_slot"], kh["ti_pock"], "cw")]
