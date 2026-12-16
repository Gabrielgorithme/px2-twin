"""SEAR-CHK: the sear as drawn in the CAD (STOPS-CAD + SEAR-BUSH session 2, Sear.SLDPRT saved 2026-12-16 09:33).

walls    every hole's minimum wall on each of the three plates (R11: dowel seat wall >= 1.5 mm), from the CAD profiles
         (docs/sear_chk/cad_profiles.json, measured); the lock-pin wall cross-checked against SolidWorks' own
         ClosestDistance (0.1200 / 0.1200 / 1.5500 mm, recorded below).
tooth    the drawn tooth against the tooth TRIG-STOPS2 checked: its sections (the governing cut z 16.5 / -20 deg, and the
         thinnest ligament along the hollow), and TRIG-STOPS2's own cut-line estimate (stops2.tooth_root's method,
         same ring law, same pressure) run on both outlines at its four design states.
law      the stop law re-run with the CAD outlines (-y cheek and centre plate bands), at TRIG-STOPS2's design energies
         and with SEAR-BUSH's heavier roller assembly (energy +x % for the inertia, TRIG-STOPS2's own ratio).
lockpin  the lock pin's load: after SEAR-BUSH the roller axle is in the cheeks, so the latch load no longer crosses the
         centre plate (TRIG-CHK2's 812 N path is gone); the governing load is the stop impact, where the sleeve
         decelerates the whole sear through the centre plate's tooth and the lock pin hands the cheeks' share on.
         Torque split from the CAD mass properties (centre plate, cheeks) and the stock parts' volumes.
scaling  4140 results re-scaled to 7075-T6 and two machinable steels (labelled scaling, not a simulation).

    python docs/sear_chk/sear_chk.py      -> docs/sear_chk/sear_chk.json   (about 1 min, 1 process)
Labels: CAD geometry measured; ring law, energies and forces simulated by TRIG-STOPS2's models (re-run here on the
CAD outline); material data, S-N line, fits assumed; hand estimates marked as such.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import geom2 as G  # noqa: E402
import ring_law as RL  # noqa: E402
import stops2 as S2  # noqa: E402

r3 = lambda v: None if v is None else round(float(v), 3)
r4 = lambda v: None if v is None else round(float(v), 4)
PROF = json.loads((HERE / "cad_profiles.json").read_text())
PS = tuple(PROF["pivot_B"])
LOCK = (-199.4734, 11.0608)             # lock pin Ø1.5, frame B (CAD: part (4.0407, -1.4707))
R_LOCK = math.hypot(LOCK[0] - PS[0], LOCK[1] - PS[1])
SW_CLOSEST = {"centre": 0.1200, "cheek_m": 0.1200, "cheek_p": 1.5500}   # SolidWorks ClosestDistance, mm (measured)
SY, SU = 655.0, 1000.0                  # 4140 Q&T as assumed today (SEAR-7075 / TRIG-STOPS2)
A25K = S2.steel_25k()                   # 734.5 MPa at 25 000 cycles, R 0 (TRIG-STOPS2's line)
STATES = {"408N_floor_54.3": ("floor_54.3", "408.0", 54.3), "600N_floor_54.3": ("floor_54.3", "600.0", 54.3),
          "408N_stiff_143.5": ("win_143.5", "408.0", 143.5), "600N_stiff_143.5": ("win_143.5", "600.0", 143.5)}
S2J = json.loads((ROOT / "docs" / "trig_stops2" / "stops2.json").read_text())


def poly(name):
    d = PROF["plates"][name]
    return Polygon(d["exterior"], d["holes"])


# ------------------------------------------------------------------ walls
def walls():
    out = {}
    for name in ("centre", "cheek_m", "cheek_p"):
        g = poly(name)
        holes = [Polygon(h) for h in g.interiors]
        rows = []
        for h in holes:
            c = h.centroid
            d_eq = 2 * math.sqrt(h.area / math.pi)
            ext = g.exterior.distance(h.exterior)
            others = [h.exterior.distance(o.exterior) for o in holes if o is not h]
            q_h, q_e = nearest_points(h.exterior, g.exterior)
            rows.append({"hole_B": [r4(c.x), r4(c.y)], "d_mm": r3(d_eq), "wall_to_outline_mm": r4(ext),
                         "wall_to_other_holes_mm": r4(min(others)) if others else None,
                         "nearest_outline_point_B": [r4(q_e.x), r4(q_e.y)],
                         "R11_1.5": "pass" if min([ext] + others) >= 1.5 else "FAIL"})
        out[name] = rows
    lp = {}
    for name, rows in out.items():
        row = min(rows, key=lambda r: math.hypot(r["hole_B"][0] - LOCK[0], r["hole_B"][1] - LOCK[1]))
        dx, dz = row["nearest_outline_point_B"][0] - LOCK[0], row["nearest_outline_point_B"][1] - LOCK[1]
        lp[name] = {"shapely_mm": row["wall_to_outline_mm"], "solidworks_mm": SW_CLOSEST[name],
                    "direction_from_pin_deg_B": round(math.degrees(math.atan2(dz, dx)), 1)}
    return out, lp


# ------------------------------------------------------------------ tooth
def old_centre():
    """The centre plate TRIG-STOPS2 checked: its CAD-D2 plate with the lobe step (geom2.plates) + its own tooth."""
    P = G.plates()
    oc = Polygon(S2J["tooth"]["centre"]["outline_B_latch_pose"]).buffer(0)
    return P["centre"].union(oc), oc


def window():
    oc = Polygon(S2J["tooth"]["centre"]["outline_B_latch_pose"]).buffer(0)
    return oc.bounds


def sections(g, tb):
    xm = 0.5 * (tb[0] + tb[2])
    win = box(tb[0] - 1.0, tb[1] - 1.0, tb[2] + 1.0, tb[3] + 1.0)
    b = math.radians(-20.0)
    ux, uz = math.cos(b), math.sin(b)
    L = LineString([(xm - 20 * ux, 16.5 - 20 * uz), (xm + 20 * ux, 16.5 + 20 * uz)])
    cut = L.intersection(g).intersection(win)
    # thinnest ligament from the hollow (R3.30 arc) to the far outline, along the hollow
    hc = (-195.4327 + 2.973, 9.5901 + 7.862)       # CAD hollow centre (centre plate), frame B
    lig = []
    for th in np.arange(0.0, 360.0, 1.0):
        u = (math.cos(math.radians(th)), math.sin(math.radians(th)))
        ray = LineString([(hc[0] + 3.28 * u[0], hc[1] + 3.28 * u[1]), (hc[0] + 9.0 * u[0], hc[1] + 9.0 * u[1])])
        s = ray.intersection(g)
        segs = [x for x in getattr(s, "geoms", [s]) if x.length > 0]
        if not segs:
            continue
        first = min(segs, key=lambda x: Point(hc).distance(x))
        if Point(hc).distance(first) < 3.36:          # starts on the hollow's surface
            lig.append((first.length, th))
    lig.sort()
    return {"governing_cut_z16.5_m20deg_mm": r3(cut.length), "hollow_ligament_min_mm": r3(lig[0][0]) if lig else None,
            "hollow_ligament_at_deg": lig[0][1] if lig else None,
            "hollow_ligament_<1.6mm_span_deg": [min(t for w, t in lig if w < 1.6), max(t for w, t in lig if w < 1.6)]
            if any(w < 1.6 for w, _ in lig) else None}


def pressure(g, R, a, E_c, w=G.W_CENTRE):
    """Ring-law pressure on plate g at twin angle a, as tooth_root: points and forces back in the latch-pose frame."""
    placed = RL.place(g, G.PS, a)
    d = R.interference(placed, R.c)
    p = E_c * d / R.tw
    dF = p * w * R.R_o * R.dpsi
    idx = np.nonzero(d)[0]
    pts = [(R.c[0] + (R.R_o - d[i]) * R.cos[i], R.c[1] + (R.R_o - d[i]) * R.sin[i]) for i in idx]
    Fs = [(dF[i] * R.cos[i], dF[i] * R.sin[i]) for i in idx]
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P0 = [affinity.rotate(Point(q), a, origin=G.PS) for q in pts]
    F0 = [(fx * ca - fz * sa, fx * sa + fz * ca) for fx, fz in Fs]
    return P0, F0


HC = (-195.4327 - 2.973, 9.5901 + 7.862)       # CAD hollow centre, frame B


def cutline(g, P0, F0, tb, t=7.0, wide=0):
    """stops2.tooth_root's cut-line estimate on outline g (same cuts, same window)."""
    xm = 0.5 * (tb[0] + tb[2])
    win = box(tb[0] - 1.0, tb[1] - 1.0, tb[2] + 1.0, tb[3] + 1.0)
    best = None
    for z in np.arange(tb[1] + 0.5, tb[3] - 0.3, 0.25):
        for beta in range(-40 - wide, 41 + wide, 10):
            ux, uz = math.cos(math.radians(beta)), math.sin(math.radians(beta))
            L = LineString([(xm - 20 * ux, z - 20 * uz), (xm + 20 * ux, z + 20 * uz)])
            seg = L.intersection(g).intersection(win)
            if seg.is_empty or seg.length < 0.2:
                continue
            side = lambda q: ux * (q.y - z) - uz * (q.x - xm)
            s_piv = side(Point(G.PS))
            far = [(q, f) for q, f in zip(P0, F0) if side(q) * s_piv < 0]
            if not far:
                continue
            m = seg.centroid
            M = sum((q.x - m.x) * f[1] - (q.y - m.y) * f[0] for q, f in far)
            Nn = sum(-f[0] * uz + f[1] * ux for q, f in far)
            ell = seg.length
            sig = 6 * abs(M) / (t * ell ** 2) + abs(Nn) / (t * ell)
            if best is None or sig > best["sigma_MPa"]:
                best = {"sigma_MPa": round(sig, 1), "cut_z": r3(z), "cut_deg": beta, "section_mm": r3(ell),
                        "M_Nmm": round(M, 1)}
    return best


def arc(P0, F0):
    """Angles (deg, about the CAD hollow centre) of the loaded arc: the span carrying 90 % of the force, and its centre."""
    ang = np.array([math.degrees(math.atan2(q.y - HC[1], q.x - HC[0])) for q in P0])
    f = np.array([math.hypot(*v) for v in F0])
    o = np.argsort(ang)
    c = np.cumsum(f[o]) / f.sum()
    return [round(float(ang[o][np.searchsorted(c, 0.05)]), 1), round(float(ang[o][min(np.searchsorted(c, 0.95), len(o) - 1)]), 1),
            round(float(np.degrees(np.arctan2((f * np.sin(np.radians(ang))).sum(), (f * np.cos(np.radians(ang))).sum()))), 1)]


def resultant(P0, F0):
    Fx, Fz = sum(f[0] for f in F0), sum(f[1] for f in F0)
    T = sum((q.x - G.PS[0]) * f[1] - (q.y - G.PS[1]) * f[0] for q, f in zip(P0, F0))
    # a point on the line of action: the pressure centre (moment-weighted along the force line)
    return Fx, Fz, T


# ------------------------------------------------------------------ inertia
RHO = 7.85e-6                    # kg/mm3


def inertia():
    """kg m2 about the sear pivot. Plates: CAD mass properties (density 7850). Stock parts: CAD volumes / sizes."""
    pl = {}
    for k, d in PROF["plates"].items():
        cx, cz = d["centroid_B"]
        m = d["mass_g_steel_7850"] * 1e-3
        pl[k] = d["Izz_centroid_kg_m2"] + m * ((cx - PS[0]) ** 2 + (cz - PS[1]) ** 2) * 1e-6
    ax = (-195.4327 - 6.4122, 9.5901 - 8.9442)
    r_ax = math.hypot(ax[0] - PS[0], ax[1] - PS[1])
    stock = {   # name: (volume mm3, radius from pivot mm, own radius for the spin term or None)
        "nose dowel 3x10": (math.pi * 1.5 ** 2 * 10.0, 6.5, 1.5),
        "lock pin 1.5x10": (math.pi * 0.75 ** 2 * 10.0, R_LOCK, 0.75),
        "roller DIN 179 4x7x6 (SEAR-BUSH)": (154.676, r_ax, None),      # spins free on its needles: m r^2 only
        "needles 9 x 1x5.8": (9 * 4.555, r_ax, None),
        "axle 2x10.3": (32.358, r_ax, 1.0),
        "washers 2 x M2": (2 * math.pi / 4 * (5.0 ** 2 - 2.2 ** 2) * 0.3, r_ax, None)}
    st = {}
    for k, (v, r, a) in stock.items():
        m = RHO * v
        st[k] = m * (r ** 2 + (0.5 * a * a if a else 0.0)) * 1e-6
    I_c = pl["centre"]
    I_tot = sum(pl.values()) + sum(st.values())
    # the roller assembly TRIG-STOPS2 had (Ø6 x 5 tire, 9 x 1x4.8 needles, Ø2 x 7 axle) at the old axle (0.02 mm off)
    old = (RHO * (math.pi / 4 * (36 - 16) * 5.0 + 9 * math.pi / 4 * 4.8 + math.pi * 7.0) * r_ax ** 2 * 1e-6)
    new = st["roller DIN 179 4x7x6 (SEAR-BUSH)"] + st["needles 9 x 1x5.8"] + st["axle 2x10.3"] + st["washers 2 x M2"]
    return {"plates_kg_m2": pl, "stock_kg_m2": st, "I_centre": I_c, "I_total": I_tot, "I_cheek_side": I_tot - I_c,
            "roller_assembly_old_kg_m2": old, "roller_assembly_new_kg_m2": new,
            "I_trig_stops2_kg_m2": S2J["inertia"]["I_sear_with_tooth_kg_m2"]}


# ------------------------------------------------------------------ main
def main():
    out = {"_labels": "CAD geometry measured (read-only, Sear.SLDPRT 2026-12-16 09:33, SEAR-BUSH session 2); sleeve "
                      "law, energies and pressures simulated (TRIG-STOPS2's 2D ring law on the CAD outline); material "
                      "data, S-N line, fits assumed; 'hand' = hand estimate",
           "cad_version": "Sear.SLDPRT as saved by SEAR-BUSH session 2 (2026-12-16 09:33; branch run2/SEAR-BUSH "
                          "035a951e, not merged; STOPS-CAD 465a3957 underneath); STEP OneDrive/PX2/STEP/Sear.step 10:22"}
    rows, lp = walls()
    out["walls_all_holes"] = rows
    out["lock_pin_wall"] = lp

    # ---- tooth: old vs CAD
    tb = window()
    g_new = poly("centre")
    g_old, _ = old_centre()
    out["tooth_sections"] = {"old_TRIG-STOPS2": sections(g_old, tb), "CAD": sections(g_new, tb),
                             "added_area_mm2": {"old": r3(S2J["tooth"]["centre"]["trimmed_area_mm2"]),
                                                "CAD (STOPS-CAD log)": 14.22}}
    R = S2.ring()
    tooth = {}
    for key, (lawk, Fk, E_c) in STATES.items():
        a = S2J["design"][lawk][Fk]["deepest_deg"]
        row = {"deepest_deg": a, "TRIG-STOPS2_F_N": S2J["design"][lawk][Fk]["F_N"]}
        for nm, g in (("old", g_old), ("CAD", g_new)):
            P0, F0 = pressure(g, R, a, E_c)
            Fx, Fz, T = resultant(P0, F0)
            row[nm] = {"cutline": cutline(g, P0, F0, tb), "cutline_cuts_to_+-60deg": cutline(g, P0, F0, tb, wide=20),
                       "loaded_arc_deg_about_hollow": arc(P0, F0), "F_centre_N": round(math.hypot(Fx, Fz), 1),
                       "F_centre_B": [round(Fx, 1), round(Fz, 1)], "T_centre_Nmm": round(T, 1)}
        P1, F1 = pressure(poly("cheek_m"), R, a, E_c, w=G.W_CHEEK)
        Fx1, Fz1, T1 = resultant(P1, F1)
        row["CAD"]["F_cheek_m_N"] = round(math.hypot(Fx1, Fz1), 1)
        row["CAD"]["T_cheek_m_Nmm"] = round(T1, 1)
        row["CAD"]["share_centre"] = r3(row["CAD"]["T_centre_Nmm"] / (row["CAD"]["T_centre_Nmm"] + T1))
        tooth[key] = row
        print(key, "cut-line old %.1f / CAD %.1f MPa; F centre %.0f N" % (row["old"]["cutline"]["sigma_MPa"],
              row["CAD"]["cutline"]["sigma_MPa"], row["CAD"]["F_centre_N"]), flush=True)
    out["tooth_cutline"] = tooth

    # ---- stop law with the CAD outlines and the new inertia
    I = inertia()
    out["inertia"] = {k: (v if not isinstance(v, dict) else {kk: float("%.4g" % vv) for kk, vv in v.items()})
                      for k, v in I.items()}
    dI = (I["I_total"] - I["I_trig_stops2_kg_m2"]) / I["I_trig_stops2_kg_m2"]      # whole sear now vs TRIG-STOPS2's
    e_fac = 1.0 + dI * (0.06 / 0.236)          # TRIG-STOPS2: +23.6 % inertia -> +6 % design energy at 600 N
    out["energy_factor_roller"] = {"dI_over_I": r4(dI), "energy_factor": r4(e_fac),
                                   "basis": "TRIG-STOPS2: the tooth's +23.6 % inertia added 6 % energy at 600 N (assumed linear)"}
    B = [(poly("cheek_m"), G.W_CHEEK), (g_new, G.W_CENTRE)]
    law = {}
    for key, (lawk, Fk, E_c) in STATES.items():
        rows_l = S2.law(R, B, E_c)
        E0 = S2J["design_energy_J"][Fk]
        law[key] = {"TRIG-STOPS2": {k: S2J["design"][lawk][Fk][k] for k in ("deepest_deg", "strain", "F_N", "arm_mm")},
                    "CAD_outline": S2.at_energy(rows_l, E0), "CAD_outline_x_energy_factor": S2.at_energy(rows_l, E0 * e_fac)}
        print("law", key, law[key]["CAD_outline"].get("F_N"), law[key]["CAD_outline_x_energy_factor"].get("F_N"), flush=True)
    out["stop_law_CAD"] = law

    # ---- lock pin at the stop impact
    lpin = {}
    for key in STATES:
        L = law[key]["CAD_outline_x_energy_factor"]
        F, arm = L["F_N"], L["arm_mm"]
        T = F * arm
        share = tooth[key]["CAD"]["share_centre"]
        alpha = T / I["I_total"]                     # N mm / kg m2 ... units: T [N mm], I [kg m2] -> scale below
        T_c = share * T
        T_inert_c = I["I_centre"] / I["I_total"] * T
        T_lp = T_c - T_inert_c
        F_t = T_lp / R_LOCK
        # radial share bound: the lock pin also takes half the centre plate's net force (press fit sharing with pivot)
        Fc_net = share * F
        F_bound = math.hypot(F_t, 0.5 * Fc_net)
        lpin[key] = {"F_sleeve_N": F, "T_sleeve_Nmm": round(T, 1), "share_centre": share,
                     "T_into_centre_Nmm": round(T_c, 1), "T_centre_own_inertia_Nmm": round(T_inert_c, 1),
                     "T_through_lock_pin_Nmm": round(T_lp, 1), "F_lock_pin_tangential_N": round(F_t, 1),
                     "F_lock_pin_bound_N (+ half the centre plate's net force)": round(F_bound, 1)}
        for nm, Fp in (("tangential", F_t), ("bound", F_bound)):
            lpin[key][nm] = {"bearing_centre_MPa": round(Fp / (1.5 * 7.0), 1),
                             "bearing_cheek_MPa": round(Fp / 2 / (1.5 * 1.75), 1),
                             "pin_double_shear_MPa": round(Fp / (2 * math.pi * 0.75 ** 2), 1)}
    lpin["latch_517_600N"] = ("after SEAR-BUSH the nose dowel and the roller axle are both in the cheeks: the latch torque "
                              "closes inside the cheeks and the centre plate carries no latch load (no axle hole, "
                              "no nose dowel: CAD cylinders). TRIG-CHK2's 812 N (cheek torque handed to the centre "
                              "plate's roller fork) no longer applies; the release kick is bounded by I_centre/I_total "
                              "x the nut torque, below the stop impact")
    rel = 1012.0 * 6.5 * math.sin(math.radians(33.0)) * I["I_centre"] / I["I_total"] / R_LOCK
    lpin["release_kick_600N_bound_N"] = round(rel, 1)
    out["lock_pin_load"] = lpin

    # press fit of the Ø1.5 ISO 8734 (m6) in an H7 hole: worst interference 0.008 mm -> hoop strain in a thin ligament
    d_int = 0.008
    eps = d_int / 1.5
    out["lock_pin_press_fit_hand"] = {"fit": "ISO 8734 m6 (+0.002/+0.008) in H7 (0/+0.010): -0.008 .. +0.008 mm",
                                      "hoop_strain_thin_ligament_at_0.008": r4(eps),
                                      "sigma_if_elastic_MPa": round(210000 * eps, 0), "Sy": SY,
                                      "note": "a 0.12 mm ligament cannot hold the hole round against the pin: it "
                                              "follows the pin's expansion (hand)"}
    out["allowables"] = {"Sy_4140": SY, "Su_4140": SU, "fatigue_25k_R0_4140": r3(A25K)}
    (HERE / "sear_chk.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("lock_pin_wall", "tooth_sections", "inertia", "energy_factor_roller")}, indent=1, default=float))
    print(json.dumps(lpin, indent=1))


if __name__ == "__main__":
    main()
