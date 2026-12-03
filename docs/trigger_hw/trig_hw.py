"""TRIG-HW: the small parts the latch needs, sized in frame B (mm, N, MPa, deg).

What it computes (every outline from hw_geom.py; nothing in px2_twin is edited):
  bolt     safety-stop bolt (rest stop + overtravel stop + cross-bolt safety in one Ø4 bolt that slides in two
           eccentric bushes): the trigger's ring around it (TriggerLeft slot, TriggerRight keyhole), adjustment,
           safe travel, clearances over the whole trigger travel, loads and stresses
  stops    sear stop pin (close +2 deg / open stop) and nut open-stop pin: positions solved as free arcs in each
           part's own frame, ligaments to the plate edges, clearances to every other sweep (midarm included)
  springs  trigger torsion spring (in a cavity of the trigger boss, on the trigger pin) and sear torsion spring
           (on a cross pin, its leg under the sear lobe): torques over the motion, wire stress, approach balance
  pins     pivot pins: forces from the latched statics at 600 N (proof) and 331-408 N (STR-03 real load),
           bending stress of through-hardened h6 dowels in plates reamed in one pass
  impact   release-impact energy estimate at the nut and sear open stops (assumed, outside the twin)

    python docs/trigger_hw/trig_hw.py            -> docs/trigger_hw/trig_hw.json (+ layout figure)
Labels: angles, loads from the 2D twin = simulated; outlines = design values; stresses, springs, impact = assumed
(hand calculations); nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import nearest_points, unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hw_geom as H  # noqa: E402

ROOT = HERE.parents[1]
OUT = HERE / "trig_hw.json"

PT = np.array(H.PIV["trigger"])
PS = np.array(H.PIV["sear"])
PN = np.array(H.PIV["nut"])
LEVER_DOWEL = Point(-229.89, 6.0).buffer(1.5, 64)
MIDARM_EYE_GROWTH = 0.75          # TRIG-22 eye R4.75 vs the R4.0 eye of the envelope sweep

# ------------------------------------------------------------------ design values (frame B)
BOLT = {
    "bush_axis": (-222.90, 6.50),   # eccentric-bush axis, reamed Ø6.5 H7 through both plate stacks
    "e": 0.20,                       # bush eccentricity
    "d": 4.0,                        # bolt Ø4 h6, hardened
    "groove_d": 2.6,                 # Fire groove (TriggerRight band)
    "ot_rel_deg": 20.5,              # overtravel stop, measured from the rest contact
    "clear": 0.10,                   # radial clearance bolt / slot
    "safe_gap": 0.08,                # TriggerRight keyhole: free travel with the safety on (tangential)
    "wall": 1.5,                     # 7075 wall round the slot
    "bush_d": 6.5,
}
SEAR_STOP = {"c": (-200.05, 14.44), "d": 2.0}
NUT_STOP = {"c": (-191.0, 20.2), "d": 2.0}
PIN_C = {"c": (-216.0, 13.2), "d": 2.0}        # reaction pin of both springs
PIN_D = {"c": (-208.0, 12.0), "d": 2.0}        # sear-spring coil pin
LEG_S1 = 7.0                                    # sear-spring working leg, from the coil axis
# trigger return spring: compression spring in a channel down the trigger blade (both halves, straddling y 0),
# pushing a Ø2.8 plunger onto the safety-stop bolt along the slot tangent; torque = force x bolt radius
TRIG_SPRING = {"d": 0.7, "De": 3.8, "n_active": 27.0, "L0": 31.5, "F_rest": 20.8, "G": 81500.0,
               "channel_len": 24.4, "plunger_d": 2.8, "plunger_len": 5.0}
SEAR_SPRING = {"d": 1.2, "D": 4.2, "n": 3.0, "T0": 34.6}      # torque at sear latched (0 deg), N mm
E_WIRE = 206000.0
RM = {0.6: 2490.0, 0.65: 2470.0, 0.7: 2440.0, 0.8: 2400.0, 0.9: 2360.0, 1.0: 2230.0, 1.1: 2210.0, 1.2: 2180.0}     # EN 10270-1 DH min tensile, MPa (assumed table)


def rot(p, origin, deg):
    """Rotate point p about origin by +deg (CCW in B)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, z = p[0] - origin[0], p[1] - origin[1]
    return (origin[0] + c * x - s * z, origin[1] + s * x + c * z)


def plates():
    P = H.plates()
    return P["SliderBody_MidPlateV2-1"], P["SliderBody_MidPlate2-1"], P["SliderBody_OutPlateV2-1"]


def ligament(c, r):
    """Least wall from a hole (centre c, radius r) to the edge of each plate it crosses (mm): to any edge of
    today's plate (old holes included) and to the outer edge only (the retired holes left out)."""
    out = {}
    for name, g in zip(("MidPlateV2", "MidPlate2", "OutPlateV2"), plates()):
        pt = Point(c)
        filled = Polygon(g.exterior) if g.geom_type == "Polygon" else g
        if not filled.contains(pt):
            out[name] = None
            continue
        ext = g.exterior if g.geom_type == "Polygon" else g.boundary
        out[name] = {"any_edge": round(g.boundary.distance(pt) - r, 3), "outer_edge": round(ext.distance(pt) - r, 3)}
    return out


def stop_sensitivity(geom, part, c, r, hi_lo, d=0.05):
    """Stop angle change for a hole position error of d (mm) in x and z (worst of the four)."""
    base = first_contact_deg(geom, part, Point(c).buffer(r, 128), 0.0, hi_lo, 0.005)
    worst = 0.0
    for dx, dz in ((d, 0), (-d, 0), (0, d), (0, -d)):
        a = first_contact_deg(geom, part, Point((c[0] + dx, c[1] + dz)).buffer(r, 128), 0.0, hi_lo, 0.005)
        if a is not None and base is not None:
            worst = max(worst, abs(a - base))
    return round(worst, 3)


def tensioner():
    env = json.loads((ROOT / "data" / "cad_snapshots" / "2026-11-30_trigger_zone_envelope.json").read_text())
    for n in env["neighbours"]:
        if n["name"] == "Tensioner-1":
            return unary_union([Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for s in n["y_slabs"]
                                if s["y1"] > -5.5 and s["y0"] < 5.5 for p in s["section_B_clipped"]])


def midarm_sweep():
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
    import envelope_check as E
    acc = []
    for x in np.arange(-183.52, -120, 0.25):
        for m in E.pose_midarm(x):
            if E.y_overlap((-5.5, 5.5), m["y"]):
                acc.append(m["posed"])
    return unary_union(acc).buffer(0)


# ------------------------------------------------------------------ 1. safety-stop bolt and the trigger ring
def bolt_geometry():
    A = np.array(BOLT["bush_axis"])
    rhat = (A - PT) / np.linalg.norm(A - PT)
    C0 = A + BOLT["e"] * rhat                      # nominal setting: offset radial outward (mid of the range)
    rb = float(np.linalg.norm(C0 - PT))
    phi0 = math.degrees(math.atan2(C0[1] - PT[1], C0[0] - PT[0]))
    R = BOLT["d"] / 2
    c = BOLT["clear"]
    rc = rb - BOLT["e"] / 2                         # slot centreline: covers the bolt's radial travel 0..-e
    half = R + c + BOLT["e"] / 2
    # in the trigger frame the bolt centre moves CCW (+phi) when the trigger is pulled
    dphi_c = math.degrees(c / rb)

    def arc_band(r_mid, hw, a0, a1, n=200):
        ang = np.radians(np.linspace(a0, a1, n))
        line = LineString([(PT[0] + r_mid * math.cos(a), PT[1] + r_mid * math.sin(a)) for a in ang])
        return line.buffer(hw, 64)

    disc0 = Point(C0).buffer(R, 128)
    # TriggerLeft (band A, y 0..5.25): slot over the travel; its rest end is placed so that the rest-end wall
    # touches the bolt exactly (rest contact at 0 deg), its far end is the overtravel stop
    lo, hi = -2.0, 2.0
    for _ in range(50):
        mid = (lo + hi) / 2
        sl = arc_band(rc, half, phi0 + mid, phi0 + BOLT["ot_rel_deg"] + mid)
        if Point(C0).buffer(R - 1e-4, 128).within(sl):
            lo = mid
        else:
            hi = mid
    a_start = lo
    # far end: the end cap sits a_start beyond the bolt centre, as at the rest end, so the overtravel contact
    # falls at ot_rel_deg from the rest contact
    slotA = arc_band(rc, half, phi0 + a_start, phi0 + BOLT["ot_rel_deg"] - a_start)
    # TriggerRight (band B, y -5.25..0): keyhole = pocket for the full Ø4 at rest (union of R+gap discs along the
    # bolt's radial adjustment travel, so the safe gap stays the same at every bush setting) + a groove slot for
    # the Ø2.6 groove over the travel
    g = BOLT["safe_gap"]
    rhat = (C0 - PT) / rb
    pocket = unary_union([Point(C0 - t * rhat).buffer(R + g, 128) for t in np.linspace(0, BOLT["e"], 9)])
    gslot = arc_band(rc, BOLT["groove_d"] / 2 + c + BOLT["e"] / 2, phi0, phi0 + BOLT["ot_rel_deg"] + 1.0)
    keyhole = unary_union([pocket, gslot])
    ring = unary_union([slotA, keyhole]).buffer(BOLT["wall"], 64)
    return {"A": A, "C0": C0, "rb": rb, "phi0": phi0, "slotA": slotA, "keyhole": keyhole, "ring": ring,
            "pocket": pocket, "gslot": gslot, "half": half, "rc": rc, "slot_start_deg": a_start}


def first_contact_deg(moving, part, obstacle, a0, a1, step=0.02):
    """First twin angle from a0 toward a1 at which `moving` (rest-pose geometry of `part`) touches `obstacle`."""
    n = int(abs(a1 - a0) / step) + 1
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        if H.place(moving, part, a).intersects(obstacle):
            return round(a, 3)
    return None


def bolt_checks(bg, trig_new, others):
    out = {}
    C0, A, e, R = bg["C0"], bg["A"], BOLT["e"], BOLT["d"] / 2
    disc = Point(C0).buffer(R, 128)
    # trigger halves: TriggerLeft = trigger + ring - slotA ; TriggerRight = trigger + ring - keyhole
    tl = trig_new.difference(bg["slotA"])
    tr = trig_new.difference(bg["keyhole"])
    out["rest_gap_TL_mm"] = round(tl.distance(disc), 4)
    out["ot_contact_TL_deg"] = first_contact_deg(tl, "trigger", disc, 0.5, 30)
    # rest: the trigger pushed back (negative twin angle) meets the bolt at once
    out["rest_contact_TL_deg"] = first_contact_deg(tl, "trigger", disc, 0.0, -2.0, 0.005)
    out["safe_travel_TR_deg"] = first_contact_deg(tr, "trigger", disc, 0.0, 5.0, 0.005)
    groove = Point(C0).buffer(BOLT["groove_d"] / 2, 128)
    out["fire_TR_groove_free_to_deg"] = first_contact_deg(tr, "trigger", groove, 0.0, 30.0)
    # adjustment: bolt centre for bush rotation beta (0 = nominal), trigger rest angle change
    rhat = (A - PT) / np.linalg.norm(A - PT)
    that = np.array([rhat[1], -rhat[0]])           # tangential direction of a CW (pull) motion at the bolt
    rows = []
    for beta in (-90, -67, -45, 0, 45, 67, 90):
        b = math.radians(beta)
        Cb = A + e * (math.cos(b) * rhat + math.sin(b) * that)
        d_rest = -math.degrees(float(np.dot(Cb - C0, that)) / bg["rb"])   # + = rest moves toward pull
        rows.append({"bush_beta_deg": beta, "bolt_B": [round(float(v), 4) for v in Cb],
                     "rest_shift_deg": round(-d_rest, 3), "radial_shift_mm": round(float(np.dot(Cb - C0, rhat)), 3)})
    out["adjust"] = rows
    out["adjust_range_deg"] = round(math.degrees(e / bg["rb"]), 3)
    out["adjust_deg_per_bush_deg_at_nominal"] = round(math.degrees(e / bg["rb"]) * math.pi / 180, 5)
    # clearances of the new trigger over its whole travel (0 .. overtravel at the far end of the adjustment)
    ot_max = BOLT["ot_rel_deg"] + out["adjust_range_deg"] + 0.2
    swt = H.sweep(trig_new, "trigger", -out["adjust_range_deg"], ot_max, 0.5)
    out["trigger_sweep_deg"] = [round(-out["adjust_range_deg"], 2), round(ot_max, 2)]
    out["clear_to"] = {k: round(swt.distance(g), 3) for k, g in others.items()}
    out["ring_wall_min_mm"] = BOLT["wall"]
    out["ligaments_bush"] = ligament(tuple(A), BOLT["bush_d"] / 2)
    for nm, c in (("trigger_pivot_hole", PT), ("lever_dowel_hole", np.array((-229.89, 6.0)))):
        out[f"bush_to_{nm}_mm"] = round(float(np.linalg.norm(A - c)) - BOLT["bush_d"] / 2 - 1.5, 3)
    return out, tl, tr


# ------------------------------------------------------------------ 2. stop pins
def stop_angles(geom, part, c, r, lo, hi, step=0.01):
    """Twin angles at which the part, rotating from 0 toward hi and toward lo, first touches the pin."""
    pin = Point(c).buffer(r, 128)
    return {"closing_or_+": first_contact_deg(geom, part, pin, 0.0, hi, step),
            "opening_or_-": first_contact_deg(geom, part, pin, 0.0, lo, step)}


# ------------------------------------------------------------------ 3. springs
def torsion(sp):
    d, D, n = sp["d"], sp["D"], sp["n"]
    Rrad = E_WIRE * d ** 4 / (64 * D * n)          # N mm / rad
    C = D / d
    Ki = (4 * C * C - C - 1) / (4 * C * (C - 1))
    return {"rate_Nmm_per_deg": round(Rrad * math.pi / 180, 4), "C": round(C, 2), "Ki": round(Ki, 3),
            "OD": round(D + d, 2), "ID": round(D - d, 2), "body_len": round((n + 1.0) * d, 2)}


def compression(sp, rb):
    d, De = sp["d"], sp["De"]
    D = De - d
    C = D / d
    Kw = (4 * C - 1) / (4 * C - 4) + 0.615 / C
    k = sp["G"] * d ** 4 / (8 * D ** 3 * sp["n_active"])
    solid = (sp["n_active"] + 2) * d
    pre = sp["F_rest"] / k
    out = {"D_mean": round(D, 3), "C": round(C, 2), "Kw": round(Kw, 3), "k_N_per_mm": round(k, 3),
           "solid_mm": round(solid, 2), "preload_mm": round(pre, 2), "L_installed_rest": round(sp["L0"] - pre, 2)}

    def F(theta):
        return sp["F_rest"] + k * rb * math.radians(theta)
    out["F"] = {f"{a:g}deg": round(F(a), 2) for a in (0.0, 3.0, 15.3, 17.52, 22.1)}
    out["T_Nmm"] = {f"{a:g}deg": round(F(a) * rb, 1) for a in (0.0, 3.0, 15.3, 17.52, 22.1)}
    out["L_at_22.1deg"] = round(out["L_installed_rest"] - rb * math.radians(22.1), 2)
    out["margin_to_solid_mm"] = round(out["L_at_22.1deg"] - solid, 2)
    tau = lambda f: 8 * f * D * Kw / (math.pi * d ** 3)
    out["tau_MPa_rest_and_22deg"] = [round(tau(F(0.0)), 0), round(tau(F(22.1)), 0)]
    out["tau_per_shot_MPa"] = [round(tau(F(0.0)), 0), round(tau(F(15.3)), 0)]
    return out, lambda t: F(t) * rb


def sigma_b(M, d, Ki):
    return Ki * 32 * M / (math.pi * d ** 3)


def leg_contact(seg_origin, leg_len, target, a_from, a_to, step=0.05):
    """Rotate a straight leg (from seg_origin, angle a in deg, B frame) from a_from to a_to until it touches target.
    Returns (angle, contact point) or (None, None)."""
    n = int(abs(a_to - a_from) / step) + 1
    for k in range(n + 1):
        a = a_from + (a_to - a_from) * k / n
        tip = (seg_origin[0] + leg_len * math.cos(math.radians(a)), seg_origin[1] + leg_len * math.sin(math.radians(a)))
        L = LineString([seg_origin, tip])
        if L.intersects(target):
            q = L.intersection(target)
            p = nearest_points(Point(seg_origin), q)[1]
            return a, (p.x, p.y)
    return None, None


def sear_spring_curve(S_nut_band):
    """Sear spring on pin D, straight working leg under the sear lobe. For sear angles -36..+2.5: leg angle,
    contact point, sear torque per N mm of spring torque."""
    D = np.array(PIN_D["c"])
    rows = []
    for s in np.arange(-36.0, 2.51, 0.5):
        sp = H.place(S_nut_band, "sear", float(s))
        a, p = leg_contact(tuple(D), LEG_S1, sp, -55.0, 15.0)
        if a is None:
            rows.append({"sear_deg": round(float(s), 2), "leg_deg": None})
            continue
        L = math.hypot(p[0] - D[0], p[1] - D[1])
        nrm = (-math.sin(math.radians(a)), math.cos(math.radians(a)))       # force on the sear: leg pushes "up"
        r = (p[0] - PS[0], p[1] - PS[1])
        tau_per_F = r[0] * nrm[1] - r[1] * nrm[0]      # CCW + ; closing the sear is CW (negative)
        rows.append({"sear_deg": round(float(s), 2), "leg_deg": round(a, 2), "contact_B": [round(p[0], 3), round(p[1], 3)],
                     "lever_mm": round(L, 3), "sear_closing_Nmm_per_spring_Nmm": round(-tau_per_F / L, 4)})
    return rows



def approach_balance(trig, sear, t_spring):
    """Cocking: the trigger rests on the roller (twin: 15.5 -> 17.5 -> 0 deg). For each sear angle, the trigger angle
    where it touches the sear, and the torque its spring then puts on the sear through that contact (+ = opening).
    t_spring(t) = trigger spring torque at trigger angle t (N mm)."""
    rows = []
    for s in np.arange(-31.0, 2.01, 0.5):
        sp = H.place(sear, "sear", float(s))
        t = None
        for k in range(0, 2601):
            a = 26.0 - k * 0.01
            if H.place(trig, "trigger", a).intersects(sp):
                t = a + 0.01
                break
        if t is None or t <= 0.011:
            rows.append({"sear_deg": round(float(s), 2), "trigger_deg": 0.0, "sear_opening_Nmm": 0.0})
            continue
        tp = H.place(trig, "trigger", t)
        q1, q2 = nearest_points(tp, sp)
        n = np.array([q2.x - q1.x, q2.y - q1.y])
        n = n / (np.linalg.norm(n) + 1e-12)            # from trigger to sear
        p = np.array([(q1.x + q2.x) / 2, (q1.y + q2.y) / 2])
        arm_t = (p - PT)[0] * n[1] - (p - PT)[1] * n[0]
        if arm_t <= 1e-6:
            rows.append({"sear_deg": round(float(s), 2), "trigger_deg": round(t, 2), "sear_opening_Nmm": None,
                         "note": "contact does not hold the trigger off home"})
            continue
        F = t_spring(t) / arm_t
        tau_s = ((p - PS)[0] * n[1] - (p - PS)[1] * n[0]) * F
        rows.append({"sear_deg": round(float(s), 2), "trigger_deg": round(t, 2), "contact_B": [round(p[0], 3), round(p[1], 3)],
                     "F_N": round(F, 3), "sear_opening_Nmm": round(tau_s, 3)})
    return rows

# ------------------------------------------------------------------ 4. pivot pins
def pin_forces(F_string):
    """Pin reactions from the latched statics (TRIG-NUT 600 N mu 0.30 mu_st 0.005 latched frame, scaled)."""
    k = F_string / 600.0
    N_ns, N_st, mu = 1012.3 * k, 380.4 * k, 0.30
    n_ns = np.array([-0.0428, 0.9991])          # normal nut -> sear
    t_ns = np.array([n_ns[1], -n_ns[0]])
    n_st = np.array([0.9637, -0.2668])          # normal into the block (force on the trigger)
    Fs = np.array([F_string, 0.0])              # string on the nut, along +x at the seat (arm 8.954)
    out = {}
    nut, sear = [], []
    for sgn in (-1, 1):
        f_on_sear = N_ns * n_ns + sgn * mu * N_ns * t_ns
        nut.append(float(np.linalg.norm(Fs - f_on_sear)))
        sear.append(float(np.linalg.norm(f_on_sear - N_st * n_st)))
    out["nut_N"] = round(max(nut), 1)
    out["sear_N"] = round(max(sear), 1)
    # trigger: block force + rest-stop reaction (at rest) or finger (pulled); bound by |N_st| + 45 N finger x 1.2
    out["trigger_N"] = round(float(np.linalg.norm(N_st * n_st)) + 45.0 * 1.2, 1)
    return out


def pin_bending(F, half_span, width, d):
    """Simply supported between the plate faces (+0.5 mm into the bore), load spread over the part width."""
    a = half_span + 0.5
    M = F / 2 * (a - width / 4)
    Z = math.pi * d ** 3 / 32
    return round(M, 1), round(M / Z, 1)


# ------------------------------------------------------------------ 5. release impact (assumed)
def impact():
    """Rotational energy the nut and the sear carry into their open stops at release (assumed hand estimate)."""
    # nut: steel, 6.6 thick, polar moment about the pivot from the outline
    N = H.nut_B()
    minx, minz, maxx, maxz = N.bounds
    xs, zs = np.arange(minx, maxx, 0.05), np.arange(minz, maxz, 0.05)
    X, Z = np.meshgrid(xs, zs)
    pts = shapely.points(X.ravel(), Z.ravel())
    ins = shapely.contains(N, pts)
    r2 = ((X.ravel() - PN[0]) ** 2 + (Z.ravel() - PN[1]) ** 2)[ins]
    I_nut = r2.sum() * 0.0025 * 6.6 * 7.85e-6 * 1e-6          # kg m2
    m_eq = I_nut / (8.954e-3) ** 2                             # at the string seat arm
    rows = []
    for F, m_eff, s_sep in ((400.0, 0.040, 3.6e-3), (600.0, 0.025, 3.6e-3)):
        a = F / m_eff
        v = math.sqrt(2 * a * s_sep)
        w = v / 8.954e-3
        rows.append({"F_N": F, "m_eff_kg": m_eff, "string_travel_at_separation_mm": s_sep * 1e3,
                     "string_speed_mps": round(v, 2), "nut_omega_rad_s": round(w, 0),
                     "nut_energy_J": round(0.5 * I_nut * w * w, 3)})
    # hard Ø2 stop: pin span 8 mm centre load, stiffness and peak force
    d = 2.0
    I = math.pi * d ** 4 / 64
    k = 48 * 210000 * I / 8.0 ** 3 * 1e3                       # N/m
    E = rows[0]["nut_energy_J"]
    Fpk = math.sqrt(2 * E * k)
    sig = Fpk * 8.0 / 4 / (math.pi * d ** 3 / 32)
    return {"I_nut_kg_m2": I_nut, "m_eq_at_seat_g": round(m_eq * 1e3, 2), "cases": rows,
            "hard_d2_stop": {"k_N_per_m": round(k, 0), "peak_N": round(Fpk, 0), "bending_MPa": round(sig, 0)},
            "elastomer_needed_mm3": round(E / (0.5 * 5.0e6 * 0.3) * 1e9, 0)}


# ------------------------------------------------------------------ main
def main():
    T = H.trigger_B()
    S = H.sear_B()
    Snb = H.sear_vs_nut_B()
    N = H.nut_B()
    Ten = tensioner()
    mid = midarm_sweep().buffer(MIDARM_EYE_GROWTH)
    res = {"provenance": "angles and loads simulated (2D latch twin, TRIG-FIX/TRIG-NUT); outlines design values; "
                         "stresses, springs and impact assumed (hand calculations); nothing measured",
           "design": {"bolt": BOLT, "sear_stop": SEAR_STOP, "nut_stop": NUT_STOP, "pin_C": PIN_C, "pin_D": PIN_D,
                      "trigger_spring": TRIG_SPRING, "sear_spring": SEAR_SPRING}}

    # 1. bolt
    bg = bolt_geometry()
    # spring channel: from the bolt's overtravel side along the slot tangent, plunger + spring, in a 7075 tower
    tang = np.array([-(bg["C0"] - PT)[1], (bg["C0"] - PT)[0]]) / bg["rb"]      # CCW tangent (toward overtravel)
    p0 = bg["C0"] + tang * (BOLT["d"] / 2)
    p1 = p0 + tang * (TRIG_SPRING["plunger_len"] + TRIG_SPRING["channel_len"] + 0.5)
    chan = LineString([tuple(p0), tuple(p1)])
    pm_ = p0 + tang * (TRIG_SPRING["plunger_len"] + 0.5)
    WALL_T = 1.2                                    # 7075 wall round the channel (lock 6: Ø2 tool, >= R1.1 corners)
    tower = unary_union([LineString([tuple(p0), tuple(pm_)]).buffer(TRIG_SPRING["plunger_d"] / 2 + 0.05 + WALL_T, cap_style=2),
                         LineString([tuple(pm_), tuple(p1)]).buffer(TRIG_SPRING["De"] / 2 + 0.05 + WALL_T, cap_style=2)])
    trig_new = unary_union([T, bg["ring"], tower]).buffer(0)
    res["trigger_channel"] = {"start_B": [round(float(v), 4) for v in p0], "end_B": [round(float(v), 4) for v in p1],
                              "direction": [round(float(v), 4) for v in tang],
                              "width_spring": round(TRIG_SPRING["De"] + 0.1, 2), "width_plunger": TRIG_SPRING["plunger_d"] + 0.1,
                              "depth_each_half_from_y0": round((TRIG_SPRING["De"] + 0.1) / 2, 3),
                              "tower_added_mm2": round(unary_union([T, tower]).area - T.area, 2)}
    pins = {k: Point(v["c"]).buffer(v["d"] / 2, 64) for k, v in
            (("sear_stop", SEAR_STOP), ("nut_stop", NUT_STOP), ("pin_C", PIN_C), ("pin_D", PIN_D))}
    others = {"lever_dowel": LEVER_DOWEL, "tensioner": Ten, **pins}
    bc, tl, tr = bolt_checks(bg, trig_new, others)
    res["bolt"] = {"bush_axis_B": [round(float(v), 4) for v in bg["A"]], "bolt_nominal_B": [round(float(v), 4) for v in bg["C0"]],
                   "r_from_trigger_pivot_mm": round(bg["rb"], 4), "phi0_deg": round(bg["phi0"], 3),
                   "slot_centre_radius_mm": round(bg["rc"], 4), "slot_half_width_mm": round(bg["half"], 3),
                   "ring_added_area_mm2": round(trig_new.area - T.area, 3), **bc}
    # rest-stop and safety loads
    tau_latch = (534.8, 721.4)                                   # TRIG-FIX finger-torque span = latch push at rest
    tau_spring0 = TRIG_SPRING["F_rest"] * bg["rb"]
    res["bolt"]["rest_load_N"] = [round((t + tau_spring0) / bg["rb"], 1) for t in tau_latch]
    arm_groove = (26.08, 32.16)
    res["bolt"]["safe_load_N_at_150N_finger"] = round(150.0 * arm_groove[1] / bg["rb"], 1)
    res["bolt"]["ot_load_N_at_150N_finger"] = round(150.0 * arm_groove[1] / bg["rb"], 1)
    # bolt bending: Fire (overtravel on TriggerLeft band, groove in TriggerRight band) and Safe
    def bolt_M(P, y_load, y_sec, sup=6.0):
        RR = P * (sup - (-y_load)) / (2 * sup) if False else None
        # supports at y = +-sup (bush inner faces 5.5 + 0.5), point load at y_load; moment at y_sec
        Rl = P * (sup - y_load) / (2 * sup)                    # reaction at y = -sup
        Rr = P - Rl
        if y_sec <= y_load:
            return Rl * (y_sec + sup)
        return Rr * (sup - y_sec)
    Zg = math.pi * BOLT["groove_d"] ** 3 / 32
    Zb = math.pi * BOLT["d"] ** 3 / 32
    P = res["bolt"]["ot_load_N_at_150N_finger"]
    res["bolt"]["stress_MPa"] = {
        "fire_overtravel_150N_at_groove_end": round(bolt_M(P, 2.6, 0.3) / Zg, 0),
        "safe_150N_at_groove_end": round(bolt_M(P, -1.4, -2.7) / Zg, 0),
        "safe_150N_full_section": round(bolt_M(P, -1.4, -1.4) / Zb, 0),
        "fire_overtravel_45N_at_groove_end": round(bolt_M(P * 45 / 150, 2.6, 0.3) / Zg, 0),
        "rest_max_at_groove_end": round(bolt_M(max(res["bolt"]["rest_load_N"]), 2.6, 0.3) / Zg, 0)}
    # Hertz-free bearing: TriggerRight keyhole conformal contact (R 2.0 in R 2.0+gap) and TriggerLeft rest contact
    res["bolt"]["bearing_MPa"] = {"safe_150N_TR_2.7mm_engaged": round(P / (2.7 * BOLT["d"]), 1),
                                  "rest_TL_max": round(max(res["bolt"]["rest_load_N"]) / (2.5 * BOLT["d"]), 1)}

    # 2. stops
    res["sear_stop"] = {**stop_angles(S, "sear", SEAR_STOP["c"], SEAR_STOP["d"] / 2, -45.0, 6.0),
                        "ligament": ligament(SEAR_STOP["c"], SEAR_STOP["d"] / 2)}
    res["nut_stop"] = {**stop_angles(N, "nut", NUT_STOP["c"], NUT_STOP["d"] / 2, -15.0, 70.0),
                       "ligament": ligament(NUT_STOP["c"], NUT_STOP["d"] / 2)}
    swS = H.sweep(S, "sear", -36.0, 2.5, 0.5)
    swN = H.sweep(N, "nut", -15.0, 46.0, 1.0)
    swT = H.sweep(trig_new, "trigger", -1.7, 22.4, 0.5)
    for key, c, d in (("sear_stop", SEAR_STOP["c"], SEAR_STOP["d"]), ("nut_stop", NUT_STOP["c"], NUT_STOP["d"]),
                      ("pin_C", PIN_C["c"], PIN_C["d"]), ("pin_D", PIN_D["c"], PIN_D["d"])):
        pin = Point(c).buffer(d / 2, 64)
        res.setdefault(key, {})["clear_mm"] = {
            "trigger_sweep": round(pin.distance(swT), 3),
            "sear_sweep_-36..+2.5": round(pin.distance(swS), 3) if key != "sear_stop" else "stop",
            "nut_sweep_-15..46": round(pin.distance(swN), 3) if key != "nut_stop" else "stop",
            "midarm_sweep_R4.75": round(pin.distance(mid), 3), "tensioner": round(pin.distance(Ten), 3)}
        res[key]["ligament"] = ligament(c, d / 2)
    # sear stop: where the sear touches it, and the sear rest on the nut (twin -30.96/-31.07)
    res["sear_stop"]["sear_rest_on_nut_deg"] = -31.07
    res["sear_stop"]["deg_per_0.05mm_hole_error"] = {
        "close": stop_sensitivity(S, "sear", SEAR_STOP["c"], SEAR_STOP["d"] / 2, 6.0),
        "open": stop_sensitivity(S, "sear", SEAR_STOP["c"], SEAR_STOP["d"] / 2, -45.0)}
    res["nut_stop"]["deg_per_0.05mm_hole_error"] = stop_sensitivity(N, "nut", NUT_STOP["c"], NUT_STOP["d"] / 2, 70.0)

    # 3. springs
    tc, T_t = compression(TRIG_SPRING, bg["rb"])
    tc["Rm_MPa"] = RM[TRIG_SPRING["d"]]
    tc["tau_over_Rm"] = round(tc["tau_MPa_rest_and_22deg"][1] / tc["Rm_MPa"], 3)
    res["trigger_spring"] = tc
    # the twin's latch rows (TRIG-FIX, TRIG-CHK1, TRIG-NUT) ran with the preset's constant 150 N mm
    res["trigger_spring"]["vs_twin_150Nmm"] = {"rest": round(T_t(0.0) - 150.0, 1), "at_3deg": round(T_t(3.0) - 150.0, 1)}

    sc = sear_spring_curve(Snb)
    ss = torsion(SEAR_SPRING)
    s0 = [r for r in sc if r["sear_deg"] == 0.0][0]
    rows = []
    for r in sc:
        if r.get("leg_deg") is None:
            continue
        defl = s0["leg_deg"] - r["leg_deg"]                       # leg pushed down = winding
        T = SEAR_SPRING["T0"] + ss["rate_Nmm_per_deg"] * defl
        rows.append({**r, "spring_Nmm": round(T, 2), "sear_closing_Nmm": round(T * r["sear_closing_Nmm_per_spring_Nmm"], 2)})
    Tmax_s = max(r["spring_Nmm"] for r in rows)
    res["sear_spring"] = {**ss, "curve": rows, "T_max": Tmax_s,
                          "sigma_max_MPa": round(sigma_b(Tmax_s, SEAR_SPRING["d"], ss["Ki"]), 0),
                          "Rm_MPa": RM[SEAR_SPRING["d"]]}

    ab = approach_balance(trig_new, Snb, T_t)
    close_at = {r["sear_deg"]: r["sear_closing_Nmm"] for r in rows}
    worst = None
    for r in ab:
        c = close_at.get(r["sear_deg"])
        if c is None or r.get("sear_opening_Nmm") is None:
            continue
        r["sear_spring_closing_Nmm"] = c
        r["ratio_closing_to_opening"] = round(c / r["sear_opening_Nmm"], 2) if r["sear_opening_Nmm"] > 1e-6 else None
        if r["ratio_closing_to_opening"] is not None and (worst is None or r["ratio_closing_to_opening"] < worst["ratio_closing_to_opening"]):
            worst = r
    res["approach_balance"] = {"rows": ab, "worst": worst}

    # 4. pins
    pins_out = {}
    for F in (600.0, 517.0, 408.0, 331.0):
        pf = pin_forces(F)
        row = {"forces_N": pf}
        row["nut_pin"] = pin_bending(pf["nut_N"], 3.5, 6.6, 3.0)
        row["sear_pin"] = pin_bending(pf["sear_N"], 5.5, 10.5, 3.0)
        row["trigger_pin"] = pin_bending(pf["trigger_N"], 5.5, 10.5, 3.0)
        row["nose_dowel"] = pin_bending(1012.3 * F / 600 * 1.044, 3.5, 6.4, 3.0)
        pins_out[f"{F:g}N"] = row
    res["pins"] = pins_out
    res["impact"] = impact()
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    figure(T, trig_new, tl, tr, bg, S, N, Ten, mid)
    return res


def figure(T, trig_new, tl, tr, bg, S, N, Ten, mid):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(15, 9))

    def draw(g, **k):
        for p in getattr(g, "geoms", [g]):
            if p.is_empty or p.geom_type != "Polygon":
                continue
            x, y = p.exterior.xy
            ax.plot(x, y, **k)
            for i in p.interiors:
                x, y = i.xy
                ax.plot(x, y, **k)
    for nm, g in zip(("MidPlateV2", "MidPlate2", "OutPlateV2"), plates()):
        draw(g, color="0.75", lw=0.6)
    draw(Ten, color="pink", lw=0.8)
    draw(mid, color="orange", lw=0.6, ls=":")
    draw(tl, color="c", lw=1.4)
    draw(tr, color="teal", lw=0.8, ls="--")
    draw(H.place(tl, "trigger", 20.5), color="c", lw=0.6, ls=":")
    draw(S, color="m", lw=1.2)
    draw(H.place(S, "sear", -34.8), color="m", lw=0.5, ls=":")
    draw(N, color="r", lw=1.2)
    draw(H.place(N, "nut", 51.65), color="r", lw=0.5, ls=":")
    draw(Point(bg["C0"]).buffer(BOLT["d"] / 2), color="k", lw=1.5)
    draw(Point(bg["A"]).buffer(BOLT["bush_d"] / 2), color="k", lw=0.6, ls="--")
    for c, lab in ((SEAR_STOP, "sear stop"), (NUT_STOP, "nut stop"), (PIN_C, "C"), (PIN_D, "D")):
        draw(Point(c["c"]).buffer(c["d"] / 2), color="b", lw=1.2)
        ax.annotate(lab, c["c"], fontsize=7, color="b", xytext=(3, 3), textcoords="offset points")
    ax.annotate("safety-stop bolt", bg["C0"], fontsize=7, xytext=(-30, -20), textcoords="offset points")
    ax.set_xlim(-232, -170)
    ax.set_ylim(-8, 30)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3)
    ax.set_title("TRIG-HW layout, frame B (rest pose solid; trigger 20.5, sear -34.8, nut 51.65 dotted)", fontsize=9)
    fig.savefig(HERE / "trig_hw_layout.png", dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: v for k, v in r.items() if k not in ("design",)}, indent=1, default=float)[:6000])
