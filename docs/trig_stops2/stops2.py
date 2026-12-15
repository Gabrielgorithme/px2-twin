"""TRIG-STOPS2: design S's sear stop reworked so the impact is taken on enough sleeve (the -y cheek alone is crushed).

verify   design S as TRIG-STOPS drew it, on the CAD plates (CAD-D2 readback) with the lobe step: which plates meet the
         sleeve, where, and its stop law (ring_law, the cheek's real rounded head) at the reel floor.
geom     the new parts. (1) A TOOTH on the sear's three plates (one 2D outline added to the centre plate's profile and
         to the cheeks' sketch, mirrored): a cradle R 3.30 round the sleeve's place at twin -33.6 deg, filled down to
         the centre plate, trimmed to keep 0.2 mm from every other part over the sear's reachable swing (-47..+3.5 deg)
         and from the nut's relative sweep (centre plate only: the nut is 6.6 wide). (2) The sleeve made ECCENTRIC: the
         same OD 6.5 at the same place, the Ø3 dowel 0.4 mm off its centre, so the wall facing the sear is 2.15 mm.
laws     stop torque against sear angle at bench-test-0b moduli (floor 54.3, TPU 95A 40 / 60 / 90 as assumed, window
         90.7 / 143.5) with the dowel's bending in series.
release  release_model.run with design F at the nut, design S's spring (sear_session4: stock d 1.2, 7.0 mm leg, Ø3 pin
         D seated, closing curve zero past -50.0), the new stop law and the sear's inertia with the tooth, at 331 / 408
         / 600 N x bolts 0 / 154 / 400 gr x contact damping 0 / 0.05 (18 cases), for the floor and the stiff end; EA 160
         kN factor runs at 331 and 600 N. Design energy = envelope x factor (408 uses the 331 factor), as TRIG-STOPS.
design   energy method on each law: deepest angle, sleeve strain, force, dowel bending; margins to the TPU limits
         (0.40 long life at 408 N, 0.60 once at 600 N), the dowel (743 MPa infinite life as TRIG-STOPS; 25 000-cycle
         value beside it) and the leg's reach (-48.5 deg, 6.9 mm leg).
sens     one input at a time at the floor, 408 / 600 N: sleeve OD +-0.1, eccentricity +-0.1, its direction +-15 deg,
         the cradle's place +-0.05 mm, the sleeve turned on its dowel until a neighbour stops it, sear inertia +-20 %.
checks   nut sleeve (design F) at this run's nut energies; tooth root bending; -y cheek bending; sleeve rotation limit;
         plate walls at the moved dowel hole; bare dowel (sleeve missing).
    python docs/trig_stops2/stops2.py   -> docs/trig_stops2/stops2.json  (about 10 min, 1 process)
Labels: geometry and dynamics simulated (2D, frame B); the layer law, TPU limits, moduli, restitution, steel and dowel
data assumed; nothing measured.
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE, ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import geom2 as G  # noqa: E402
import ring_law as RL  # noqa: E402

T0 = time.time()
PHI_C, GAP, HALF_ARC, H_TOOTH = -33.6, 0.05, 80.0, 1.5
ECC, ECC_DEG = 0.4, 52.0
E_FLOOR, E_WIN = 54.3, (90.7, 143.5)
STRAIN_LONG, STRAIN_MAX, PIN_743, REACH = 0.40, 0.60, 743.0, -48.5
RHO = 7.85e-6                                    # kg/mm3, steel
T_CENTRE, T_CHEEK = 7.0, 1.75
A_DOWEL, W_LOAD = 6.0, G.W_SLEEVE               # dowel half span (inner plate faces y +-6) and loaded length
KB = RL.k_bend(3.0, A_DOWEL, W_LOAD)
ANG = np.concatenate([np.arange(-33.4, -36.0, -0.1), np.arange(-36.0, -48.01, -0.25)])


def log(*a):
    print("[%5.0fs]" % (time.time() - T0), *a, flush=True)


def r3(v):
    return round(float(v), 3)


def dowel_sigma(F):
    return F / 2 * (A_DOWEL - W_LOAD / 4) / (math.pi * 3.0 ** 3 / 32)


def dowel_25k():
    """Hardened ISO 8734 dowel at 25 000 cycles, R 0 (assumed): S-N line from 0.9 Rm at 1e3 to Se 520 at 1e6
    (TRIG-STOPS' Se), Goodman to R 0 with Rm 1300."""
    Rm, Se = 1300.0, 520.0
    Sa = 0.9 * Rm * (25.0) ** (math.log10(Se / (0.9 * Rm)) / 3.0)
    return 2.0 / (1.0 / Sa + 1.0 / Rm)


def steel_25k():
    """4140 Q&T plate (SEAR-7075's data: Su 1000, Sy 655) at 25 000 cycles, R 0 (assumed): S-N line from 0.9 Su at 1e3
    to Se = 0.5 Su x 0.78 (machined) x 0.9 (size) at 1e6, Goodman to R 0."""
    Su = 1000.0
    Se = 0.5 * Su * 0.78 * 0.9
    Sa = 0.9 * Su * (25.0) ** (math.log10(Se / (0.9 * Su)) / 3.0)
    return 2.0 / (1.0 / Sa + 1.0 / Su)


# ------------------------------------------------------------------ geometry
def build():
    P = G.plates()
    Fc, Fk = G.forbidden(band="centre"), G.forbidden(band="cheek")
    tc, ic = G.tooth_final(PHI_C, GAP, HALF_ARC, H_TOOTH, forb=Fc)
    tk, ik = G.tooth_final(PHI_C, GAP, HALF_ARC, H_TOOTH, forb=Fk)
    return P, {"centre": tc, "cheek": tk}, {"centre": ic, "cheek": ik}, (Fc, Fk)


def bands(P, teeth, which="new"):
    if which == "designS":
        return [(P["cheek_m"], G.W_CHEEK), (P["centre"], G.W_CENTRE)]
    return [(P["cheek_m"].union(teeth["cheek"]), G.W_CHEEK), (P["centre"].union(teeth["centre"]), G.W_CENTRE)]


def ring(od_delta=0.0, ecc=ECC, ecc_deg=ECC_DEG, c=None):
    return RL.Ring(c or G.C_SL, G.R_O + od_delta / 2, G.T_WALL + od_delta / 2, ecc=ecc, ecc_deg=ecc_deg)


def law(R, B, E_c, angles=ANG):
    rows, E, prev, pa = [], 0.0, 0.0, None
    for a in angles:
        r = RL.load(R, [(RL.place(g, G.PS, a), w) for g, w in B], G.PS, E_c, KB)
        T = r["T_close_Nmm"]
        if pa is not None:
            E += 0.5 * (T + prev) * math.radians(pa - a)
        prev, pa = T, a
        rows.append({"deg": round(float(a), 3), "T_Nmm": T, "E_mJ": E, "strain": r["strain"], "F_N": r["F_N"],
                     "arm_mm": r["arm_mm"]})
    return rows


def first_contact(rows):
    for r in rows:
        if r["T_Nmm"] > 1e-3:
            return r["deg"]
    return None


def at_energy(rows, E_J):
    """Energy method: the angle at which the stop has taken E_J, and the state there (linear between table rows)."""
    for i, r in enumerate(rows):
        if r["E_mJ"] >= E_J * 1e3:
            q = rows[i - 1]
            f = (E_J * 1e3 - q["E_mJ"]) / max(r["E_mJ"] - q["E_mJ"], 1e-12)
            g = lambda k: q[k] + f * (r[k] - q[k])
            F = g("F_N")
            return {"deepest_deg": round(g("deg"), 2), "strain": r3(g("strain")), "F_N": round(F, 1),
                    "dowel_MPa": round(dowel_sigma(F), 1), "arm_mm": r3(g("arm_mm")), "margin_to_reach_deg": round(g("deg") - REACH, 2)}
    return {"deepest_deg": None, "strain": r3(rows[-1]["strain"]), "note": "not stopped by %.1f deg" % rows[-1]["deg"]}


# ------------------------------------------------------------------ release
def release_setup():
    import release_model as RMOD
    import sear_session4 as S4
    import sear_stepped_lobe as SSL
    import stops_recommended as SR
    u = (math.cos(math.radians(258.4)), math.sin(math.radians(258.4)))      # sear_session4.json leg push at 0 deg
    off = (S4.DI_STOCK - S4.PIN_D_NEW) / 2
    pd = (S4.PD0[0] + off * u[0], S4.PD0[1] + off * u[1])
    rows_f = S4.track(S4.LEG, pd)
    fin, curve = S4.tune(S4.STOCK, rows_f, S4.balance_T0(S4.STOCK, rows_f))
    SSL.patch_release_spring(curve, fin["reach_deg"])
    st = json.loads((ROOT / "docs" / "trig_stops" / "stops_recommended.json").read_text(encoding="utf-8"))["statics"]["nut"]
    ns = (st["angle_sleeve"], st["contact_arm_mm"])
    cn, _, _ = SR.sleeve_law(SR.REC["nut"])
    return RMOD, SR, {"spring": {k: fin[k] for k in ("latch_closing_Nmm", "T_max_Nmm", "sigma_max_MPa", "reach_deg")},
                      "ns": ns, "cn": cn}


def curve_from(rows):
    a0 = first_contact(rows)
    d = np.array([math.radians(a0 - r["deg"]) for r in rows if r["deg"] <= a0])
    T = np.array([r["T_Nmm"] for r in rows if r["deg"] <= a0])
    slope = (T[-1] - T[-2]) / (d[-1] - d[-2])

    def curve(pen_m):                       # arm 1 mm: pen_m = dphi(rad) x 1e-3, force (N) = torque (N mm)
        x = pen_m * 1e3
        if x <= d[-1]:
            return float(np.interp(x, d, T))
        return float(T[-1] + slope * 5.0 * (x - d[-1]))
    return curve, a0


def release(RMOD, SR, setup, rows, I_sear, tag):
    curve, a0 = curve_from(rows)
    kw = dict(curve_nut=setup["cn"], curve_sear=curve, nut_stop=setup["ns"], sear_stop=(-a0, 1.0), e_stop=SR.E_REST,
              I_sear=I_sear)
    cases = []
    for F0 in (331.0, 408.0, 600.0):
        for gr in (0.0, 154.0, 400.0):
            for z in (0.0, 0.05):
                r = RMOD.run(F0, gr, RMOD.K_HARD, zeta=z, **kw)
                d = r["sear"]
                row = {"F0_N": F0, "bolt_gr": gr, "zeta": z, "nut_E_J": r["nut"].get("E_impact_J"),
                       "sear_E_J": d.get("E_impact_J")}
                if d.get("pen_mm") is not None:
                    dphi = math.degrees(d["pen_mm"])        # arm 1 mm: pen_mm = dphi in rad
                    row["sear_max_deg"] = round(a0 - dphi, 2)
                    row["sear_stop_T_Nmm"] = round(d["peak_force_N"], 1)
                cases.append(row)
        log(tag, F0, "sear E max %.4f" % max(c["sear_E_J"] or 0 for c in cases if c["F0_N"] == F0),
            "nut E max %.4f" % max(c["nut_E_J"] or 0 for c in cases if c["F0_N"] == F0))
    fac, fac_n = {}, {}
    for F0 in (331.0, 600.0):
        b = RMOD.run(F0, 154.0, RMOD.K_HARD, **kw)
        s = RMOD.run(F0, 154.0, RMOD.K_HARD, k_str=RMOD.INPUTS["k_str_N_per_mm"]["value"] * 160.0 / 300.0, **kw)
        fac[F0] = max(1.0, s["sear"]["E_impact_J"] / b["sear"]["E_impact_J"])
        fac_n[F0] = max(1.0, s["nut"]["E_impact_J"] / b["nut"]["E_impact_J"])
    design = {}
    for F0 in (331.0, 408.0, 600.0):
        Fs = 331.0 if F0 == 408.0 else F0
        env = max(c["sear_E_J"] for c in cases if c["F0_N"] == F0 and c["sear_E_J"] is not None)
        nenv = max(c["nut_E_J"] or 0 for c in cases if c["F0_N"] == F0)
        design[str(F0)] = {"sear_E_env_J": round(env, 4), "sear_E_design_J": round(env * fac[Fs], 4),
                           "nut_E_env_J": round(nenv, 4), "nut_E_design_J": round(nenv * fac_n[Fs], 4),
                           "dyn_deepest_deg": min(c.get("sear_max_deg", 0) for c in cases if c["F0_N"] == F0)}
    return {"first_contact_deg": a0, "EA160_factor": {str(k): round(v, 3) for k, v in fac.items()},
            "EA160_factor_nut": {str(k): round(v, 3) for k, v in fac_n.items()}, "design": design, "cases": cases}


def tooth_inertia(teeth):
    """kg m2 added by the tooth about the sear pivot: centre plate 7.0 + two cheeks 1.75 (mirrored sketch)."""
    def J(poly):
        tri = shapely_triangles(poly)
        return sum(t.area * ((t.centroid.x - G.PS[0]) ** 2 + (t.centroid.y - G.PS[1]) ** 2) for t in tri)
    Jc, Jk = J(teeth["centre"]), J(teeth["cheek"])
    m = RHO * (T_CENTRE * teeth["centre"].area + 2 * T_CHEEK * teeth["cheek"].area)
    return RHO * (T_CENTRE * Jc + 2 * T_CHEEK * Jk) * 1e-6, m * 1e3


def shapely_triangles(poly):
    from shapely.ops import triangulate
    out = []
    for g in getattr(poly, "geoms", [poly]):
        fine = g.segmentize(0.25)
        out += [t for t in triangulate(fine) if g.contains(t.representative_point())]
    return out


# ------------------------------------------------------------------ checks
def tooth_root(P, teeth, R, a, E_c):
    """Bending + direct stress across cut lines through the centre plate's tooth at sear angle a (latch-pose frame):
    each cut takes the pressure resultant on the cradle beyond it (the side away from the pivot); cut lines at -40..+40
    deg from the horizontal through points down the tooth; section = the cut's length inside the plate near the tooth."""
    poly_c = P["centre"].union(teeth["centre"])
    c = R.c
    placed = RL.place(poly_c, G.PS, a)
    d = R.interference(placed, c)
    p = E_c * d / R.tw
    dF = p * G.W_CENTRE * R.R_o * R.dpsi
    pts = [(c[0] + (R.R_o - d[i]) * R.cos[i], c[1] + (R.R_o - d[i]) * R.sin[i]) for i in np.nonzero(d)[0]]
    Fs = [(dF[i] * R.cos[i], dF[i] * R.sin[i]) for i in np.nonzero(d)[0]]
    # back to the latch-pose frame
    back = lambda q: affinity.rotate(Point(q), a, origin=G.PS)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P0 = [back(q) for q in pts]
    F0 = [(fx * ca - fz * sa, fx * sa + fz * ca) for fx, fz in Fs]
    tb = teeth["centre"].bounds
    xm = 0.5 * (tb[0] + tb[2])
    win = box(tb[0] - 1.0, tb[1] - 1.0, tb[2] + 1.0, tb[3] + 1.0)
    best = None
    for z in np.arange(tb[1] + 0.5, tb[3] - 0.3, 0.25):
        for beta in range(-40, 41, 10):
            ux, uz = math.cos(math.radians(beta)), math.sin(math.radians(beta))
            L = LineString([(xm - 20 * ux, z - 20 * uz), (xm + 20 * ux, z + 20 * uz)])
            seg = L.intersection(poly_c).intersection(win)
            if seg.is_empty or seg.length < 0.2:
                continue
            side = lambda q: ux * (q.y - z) - uz * (q.x - xm)
            s_piv = side(Point(G.PS))
            far = [(q, f) for q, f in zip(P0, F0) if side(q) * s_piv < 0]
            if not far:
                continue
            m = seg.centroid
            M = sum((q.x - m.x) * f[1] - (q.y - m.y) * f[0] for q, f in far)
            Nn = sum(-f[0] * uz + f[1] * ux for q, f in far)      # normal to the cut
            Fx, Fz = sum(f[0] for _, f in far), sum(f[1] for _, f in far)
            ell = seg.length
            sig = 6 * abs(M) / (T_CENTRE * ell ** 2) + abs(Nn) / (T_CENTRE * ell)
            if best is None or sig > best["sigma_MPa"]:
                best = {"sigma_MPa": round(sig, 1), "cut_z": r3(z), "cut_deg": beta, "section_mm": r3(ell),
                        "M_Nmm": round(M, 1), "F_beyond_N": round(math.hypot(Fx, Fz), 1)}
    return best


def sleeve_rotation(teeth):
    """The eccentric sleeve turned on its dowel by th: its outer circle moves (centre on a circle of radius ECC about the
    dowel). The angle at which it meets the Tensioner or design S's coil (2D; they bound the turn), both ways."""
    E = G.env()
    dow = (G.C_SL[0] - ECC * math.cos(math.radians(ECC_DEG)), G.C_SL[1] - ECC * math.sin(math.radians(ECC_DEG)))
    out = {}
    for sgn in (1, -1):
        for th in np.arange(0.0, 181.0, 1.0):
            a = math.radians(ECC_DEG + sgn * th)
            c = (dow[0] + ECC * math.cos(a), dow[1] + ECC * math.sin(a))
            sl = Point(c).buffer(G.R_O, 128)
            hit = [k for k in ("tensioner", "coil_designS") if sl.distance(E[k]) <= 0.0]
            if hit:
                out["ccw" if sgn > 0 else "cw"] = {"stopped_at_deg": float(th), "by": hit, "outer_centre_B": [r3(c[0]), r3(c[1])]}
                break
        else:
            out["ccw" if sgn > 0 else "cw"] = {"stopped_at_deg": None}
    return dow, out


def main():
    out = {"_labels": "geometry and dynamics simulated (2D, frame B); layer law, TPU limits, moduli, restitution, steel "
                      "and dowel data assumed; nothing measured"}
    P, teeth, tinfo, forb = build()
    log("geometry", {k: v["trimmed_area_mm2"] for k, v in tinfo.items()})
    Fc, Fk = forb
    sil = P["cheek_m"].union(P["centre"])
    out["tooth"] = {k: {**tinfo[k], "bounds_B_latch_pose": [r3(v) for v in teeth[k].bounds],
                        "outline_B_latch_pose": [[r3(x), r3(z)] for x, z in teeth[k].simplify(0.02).exterior.coords],
                        "inside_forbidden_mm2": round(teeth[k].intersection(Fc if k == "centre" else Fk).area, 4)}
                    for k in teeth}
    out["tooth"]["mass_g_and_inertia"] = None
    J, m = tooth_inertia(teeth)
    out["tooth"]["mass_g_and_inertia"] = {"mass_added_g": round(m, 3), "I_added_kg_m2": J}
    # nut clearance (centre tooth) over the release table, the open band and the closed band
    nut, npos = G.nut_rel_sweep()
    out["tooth"]["clear_to_nut_rel_sweep_mm"] = r3(teeth["centre"].distance(nut))
    import hw_geom as H
    nutg = H.nut_B().simplify(0.02)
    closed = min(teeth["centre"].distance(affinity.rotate(H.place(nutg, "nut", th), s, origin=G.PS))
                 for th in (-2.0, -1.0, 0.0, 1.0) for s in (0.0, 1.0, 2.0, 3.5))
    out["tooth"]["clear_to_nut_closed_band_mm"] = r3(closed)
    # sleeve on the closing side: the tooth must not meet the sleeve before the head does
    sl = Point(G.C_SL).buffer(G.R_O, 256)
    gaps = [(a, RL.place(teeth["centre"].union(teeth["cheek"]), G.PS, a).distance(sl)) for a in np.arange(3.5, -33.0, -0.5)]
    g = min(gaps, key=lambda t: t[1])
    out["tooth"]["min_gap_to_sleeve_closing_side"] = {"deg": float(g[0]), "mm": r3(g[1])}

    # ---- verify: design S as drawn
    R0 = RL.Ring(G.C_SL, G.R_O, G.T_WALL)
    Bs = bands(P, teeth, "designS")
    rows_s = law(R0, Bs, E_FLOOR, np.concatenate([np.arange(-33.4, -36.0, -0.1), np.arange(-36.0, -52.01, -0.5)]))
    out["verify"] = {"first_contact_deg": first_contact(rows_s),
                     "centre_plate_gap_at_first_contact_mm": r3(RL.place(P["centre"], G.PS, -33.96).distance(sl)),
                     "law_floor_tail": rows_s[-1],
                     "note": "design S as drawn: only the -y cheek (1.75 mm, rounded head) meets the sleeve"}
    log("verify", out["verify"]["first_contact_deg"], out["verify"]["law_floor_tail"]["strain"])

    # ---- laws
    R = ring()
    B = bands(P, teeth)
    moduli = {"floor_54.3": E_FLOOR, "TPU95A_soft_40": 40.0, "TPU95A_60": 60.0, "TPU95A_stiff_90": 90.0,
              "win_90.7": E_WIN[0], "win_143.5": E_WIN[1], "E_120": 120.0}
    laws = {k: law(R, B, v) for k, v in moduli.items()}
    log("laws", {k: first_contact(v) for k, v in laws.items()})
    out["laws"] = {k: [{kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in r.items()} for r in v[::4]]
                   for k, v in laws.items()}

    # ---- release
    RMOD, SR, setup = release_setup()
    I0 = RMOD.INPUTS["I_sear_kg_m2"]["value"]
    I1 = I0 + J
    out["inertia"] = {"I_sear_designS_kg_m2": I0, "I_sear_with_tooth_kg_m2": I1, "ratio": r3(I1 / I0)}
    out["spring"] = setup["spring"]
    rel = {"floor_54.3": release(RMOD, SR, setup, laws["floor_54.3"], I1, "floor"),
           "win_143.5": release(RMOD, SR, setup, laws["win_143.5"], I1, "stiff")}
    rel_I0 = release(RMOD, SR, setup, laws["floor_54.3"], I0, "floor_I0")
    out["release"] = rel
    out["release_without_tooth_inertia"] = {"design": rel_I0["design"]}
    Ed = {F: max(r["design"][F]["sear_E_design_J"] for r in rel.values()) for F in ("331.0", "408.0", "600.0")}
    out["design_energy_J"] = Ed

    # ---- design rows
    rows = {}
    for k, v in laws.items():
        rows[k] = {F: at_energy(v, Ed[F]) for F in Ed}
    out["design"] = rows
    # window: the measured modulus where the dowel reaches 743 at 408 N (interpolated over the laws)
    Es = sorted((moduli[k], rows[k]["408.0"]["dowel_MPa"]) for k in moduli if rows[k]["408.0"].get("dowel_MPa"))
    xs, ys = [e for e, _ in Es], [s for _, s in Es]
    out["window"] = {"dowel_743_at_408N_E_c_MPa": round(float(np.interp(PIN_743, ys, xs)), 1) if ys[-1] >= PIN_743 else "> %.1f" % xs[-1],
                     "dowel_25k_allowable_MPa": round(dowel_25k(), 1),
                     "dowel_25k_at_408N_E_c_MPa": round(float(np.interp(dowel_25k(), ys, xs)), 1) if ys[-1] >= dowel_25k() else "> %.1f" % xs[-1],
                     "strain_0.40_at_408N_E_c_MPa": round(float(np.interp(-STRAIN_LONG, [-rows[k]["408.0"]["strain"] for k in sorted(moduli, key=moduli.get)],
                                                                         sorted(moduli.values()))), 1)}
    log("design", json.dumps({k: rows[k] for k in ("floor_54.3", "win_143.5")}))

    # ---- sensitivity at the floor
    def sens_case(Rx, Bx=B):
        lw = law(Rx, Bx, E_FLOOR)
        return {F: at_energy(lw, Ed[F]) for F in ("408.0", "600.0")}, first_contact(lw)
    dow, rot = sleeve_rotation(teeth)
    sens = {}
    for name, Rx in (("OD +0.1", ring(od_delta=0.1)), ("OD -0.1", ring(od_delta=-0.1)), ("ecc 0.3", ring(ecc=0.3)),
                     ("ecc 0.5", ring(ecc=0.5)), ("ecc dir 37", ring(ecc_deg=ECC_DEG - 15)), ("ecc dir 67", ring(ecc_deg=ECC_DEG + 15))):
        r, a0 = sens_case(Rx)
        sens[name] = {"first_contact_deg": a0, **{F: {k: r[F].get(k) for k in ("strain", "deepest_deg", "F_N")} for F in r}}
        log("sens", name, sens[name])
    for k, v in rot.items():
        if v.get("stopped_at_deg"):
            th = v["stopped_at_deg"] * (1 if k == "ccw" else -1)
            c = tuple(v["outer_centre_B"])
            r, a0 = sens_case(RL.Ring(c, G.R_O, G.T_WALL, ecc=ECC, ecc_deg=ECC_DEG + th))
            sens[f"sleeve turned {k} to its stop"] = {"first_contact_deg": a0, **{F: {kk: r[F].get(kk) for kk in ("strain", "deepest_deg", "F_N")} for F in r}}
            log("sens", k, sens[f"sleeve turned {k} to its stop"])
    for name, dz in (("cradle 0.05 nearer", 0.05), ("cradle 0.05 farther", -0.05)):
        tcx, _ = G.tooth_final(PHI_C, GAP - dz, HALF_ARC, H_TOOTH, forb=Fc)
        tkx, _ = G.tooth_final(PHI_C, GAP - dz, HALF_ARC, H_TOOTH, forb=Fk)
        r, a0 = sens_case(R, [(P["cheek_m"].union(tkx), G.W_CHEEK), (P["centre"].union(tcx), G.W_CENTRE)])
        sens[name] = {"first_contact_deg": a0, **{F: {k: r[F].get(k) for k in ("strain", "deepest_deg", "F_N")} for F in r}}
        log("sens", name, sens[name])
    sens["I_sear +-20 % (energy)"] = {"note": "the sear's impact energy scales about linearly with I_sear over +-20 % (TRIG-STOPS "
                                      "release_model sensitivity); the release above already carries the tooth's inertia: see "
                                      "release_without_tooth_inertia for the effect of +%.0f %%" % (100 * (I1 / I0 - 1))}
    out["sensitivity_floor"] = sens

    # ---- checks
    lw6 = laws["win_143.5"]
    deep6 = rows["win_143.5"]["600.0"]["deepest_deg"]
    deep4 = rows["win_143.5"]["408.0"]["deepest_deg"]
    out["checks"] = {
        "tooth_root_600N_stiff_end": tooth_root(P, teeth, R, deep6, E_WIN[1]),
        "tooth_root_408N_stiff_end": tooth_root(P, teeth, R, deep4, E_WIN[1]),
        "steel_4140_25k_R0_allowable_MPa": round(steel_25k(), 1), "steel_4140_Sy_MPa": 655.0,
        "sleeve_rotation": {"dowel_B": [r3(dow[0]), r3(dow[1])], **rot},
        "plate_walls_dowel_hole": None, "bare_dowel": None}
    import trig_hw as T
    lig = T.ligament(dow, 1.5)
    out["checks"]["plate_walls_dowel_hole"] = {k: (v["any_edge"] if v else None) for k, v in lig.items()}
    pin = Point(dow).buffer(1.5, 128)
    sear_new = P["cheek_m"].union(teeth["cheek"]).union(P["centre"].union(teeth["centre"]))
    out["checks"]["bare_dowel"] = {"first_contact_deg_tooth_or_head": T.first_contact_deg(sear_new, "sear", pin, -33.0, -60.0, 0.05)}
    # cheek share of the force at the 600 N stiff-end deepest angle
    r6 = RL.load(R, [(RL.place(B[0][0], G.PS, deep6), B[0][1])], G.PS, E_WIN[1], KB)
    out["checks"]["cheek_force_600N_stiff_N"] = round(r6["F_N"], 1)
    out["checks"]["cheek_bending_600N_stiff_MPa"] = round(r6["F_N"] * 0.089, 1)   # SEAR-7075B's cheek-only section, 0.089 MPa/N
    # design F (nut sleeve) at this run's nut energies, floor and window ends
    import stop_designs as SD
    rn = SR.REC["nut"]
    SD.STOPS["nut"] = {"a": rn["a"], "w": rn["w"], "R_part": rn["R_part"]}
    En = {F: max(r["design"][F]["nut_E_design_J"] for r in rel.values()) for F in Ed}
    nut_rows = {}
    for E_c in (E_FLOOR, E_WIN[0], E_WIN[1]):
        nut_rows[str(E_c)] = {F: {"E_design_J": En[F], **{k: r3(v) for k, v in SD.solve_sleeve(En[F], rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut", E_c=E_c).items()
                                                        if k in ("strain", "pin_bending_MPa", "F_N")}} for F in En}
    out["checks"]["nut_sleeve_designF"] = nut_rows
    (HERE / "stops2.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    log("done")


if __name__ == "__main__":
    main()
