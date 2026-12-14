"""SEAR-7075B: SEAR-7075's static, fatigue, wear and press-fit rows re-judged with today's inputs, plus design S's rows.

Today's inputs, each with its source:
- design life 5 000 shots, metal fatigue at 25 000 cycles (DESIGN_LOCK §2, Gabriel 12-14; was 1e5);
- static rows at 600 N against the 7075-T6/T651 guaranteed minimum Rp0.2 460 MPa (spec SEAR-7075B item 3; was typical
  503), typical 503 kept beside it;
- loads, stresses and deflections unchanged: SEAR-7075's (docs/sear_7075/sear7075_checks.json, sear7075_fe.json:
  FE-TRIG sub-model, CalculiX keys 6a1c3cb035f6b4c5 / 1bed47fb85d23aa3);
- same S-N model: Basquin sf' 1466 MPa, b -0.143 (Dowling Table 9.1), Marin ka 0.838 machined (Shigley), R = 0, SWT;
  Kt 3 at pin-loaded holes (Peterson), fretting 1.5 at pressed pins (Schijve ch. 15);
- design S (TRIG-STOPS): sear spring leg on a 2.0 mm rib (docs/trig_stops/sear_session4.json springs.final), release
  impact of the stop sleeve on the sear (TRIG-STOPS' design energies, and this task's 7075 release run
  docs/sear_7075b/sear7075b_release.json), contact point and plate layout from the twin generator and the CAD-D2 read
  (data/cad_snapshots/2026-12-03_CAD-D2_sear.json: the centre plate ends at z 12.6, the head above it is the cheeks).

    python docs/sear_7075b/sear7075b_checks.py   -> docs/sear_7075b/sear7075b_checks.json
Labels per row; nothing is measured.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = json.loads((ROOT / "docs" / "sear_7075" / "sear7075_checks.json").read_text(encoding="utf-8"))
REL = json.loads((HERE / "sear7075b_release.json").read_text(encoding="utf-8"))["runs"]
S4 = json.loads((ROOT / "docs" / "trig_stops" / "sear_session4.json").read_text(encoding="utf-8"))

SF_, B_, KA = 1466.0, -0.143, 0.838
SY_MIN, SY_TYP, SU_MIN = 460.0, 503.0, 540.0
N_LIFE = 25000.0            # 5 000 shots x scatter factor 5 on life (DESIGN_LOCK §2)
N_OLD = 1.0e5


def smax_allow(N):
    return math.sqrt(2.0) * SF_ * (2 * N) ** B_ * KA


def life(smax):
    return 0.5 * (smax / math.sqrt(2.0) / KA / SF_) ** (1.0 / B_)


def main():
    lim = smax_allow(N_LIFE)
    out = {"inputs": {"N_cycles": N_LIFE, "smax_allow_R0_MPa": round(lim, 1), "smax_allow_1e5_MPa": round(smax_allow(N_OLD), 1),
                      "smax_allow_5000_MPa": round(smax_allow(5000.0), 1),
                      "scatter": "factor 5 on life on the median Basquin curve (DESIGN_LOCK); equals 5^0.143 = %.3f on "
                                 "stress. Dowling's constants are a fit to smooth-specimen data (median); no separate "
                                 "stress scatter band is added." % (5 ** 0.143),
                      "Sy_min": SY_MIN, "Sy_typ": SY_TYP,
                      "Sy_min_src": "EN AW-7075 T651 plate 6-12.5 mm Rp0.2 >= 460 / Rm >= 540 (EN 485-2, as SEAR-7075 "
                                    "cited it); ASTM B209 / MMPDS T6 sheet 1-3.2 mm Fty >= 476: 460 governs both"}}
    rows = []

    def add(rid, check, val, limit, note, label, kind):
        rows.append({"id": rid, "check": check, "kind": kind, "value": round(val, 1 if limit > 10 else 3), "limit": round(limit, 1 if limit > 10 else 3),
                     "u": round(val / limit, 3), "pass": val <= limit, "note": note, "label": label})

    # ---------------- static rows at 600 N, against the guaranteed minimum (SEAR-7075 values, load-driven)
    st = {r["check"]: r for r in OLD["rows"] if r["kind"] == "static"}
    take = [("S1", "cheek root bending at the nose dowel (R9d), 600 N +3 %", SY_MIN),
            ("S2", "nose-dowel hole bearing, 2 cheeks x 1.75 (R9b)", 250.0),
            ("S3a", "lock-pin hole bearing, centre plate 7.0", 250.0),
            ("S3b", "lock-pin hole bearing, each cheek 1.75 (double shear, 406 N)", 250.0),
            ("S4", "lock-pin tear-out", SY_MIN / math.sqrt(3)),
            ("S5", "pivot boss wall 1.525: lug net x Kt 3", SY_MIN),
            ("S6", "pivot bore bearing, average over 10.5", 250.0),
            ("S7", "roller lug ring 1.0 x fork walls 0.9: net x Kt 3", SY_MIN),
            ("S8", "fork wall bearing on the Ø2 axle", 250.0)]
    for rid, k, limv in take:
        v = st[k]["al_MPa"]
        add(rid, k, v, limv, "SEAR-7075 value; typical-Sy u %.2f" % (v / (SY_TYP if limv == SY_MIN else limv)),
            st[k]["label"], "static")
    fe = {r["check"]: r for r in OLD["rows"] if r["kind"] == "static" and "3D FE" in r["check"] or "pivot bore, cheek" in r["check"]}
    s9 = [r for r in OLD["rows"] if r["check"].startswith("upper cheek peak")][0]["al_MPa"] * 1.03
    add("S9'", "upper cheek peak, 3D FE fine-mesh equivalent x 1.03 envelope, 600 N", s9, SY_MIN,
        "typical-Sy u %.3f; cheeks 1.75 -> 1.85 (centre plate 7.0 -> 6.8, nut side clearance 0.35-0.40 -> 0.15-0.20 "
        "total) scales it by 1.75/1.85 to %.0f (u %.2f): at the line, not a margin (assumed 1/t scaling)" % (
            s9 / SY_TYP, s9 * 1.75 / 1.85, s9 * 1.75 / 1.85 / SY_MIN),
        "simulated (FE, SEAR-7075 key 1bed47fb85d23aa3)", "static")
    s10 = [r for r in OLD["rows"] if r["check"].startswith("centre plate peak")][0]["al_MPa"]
    s11 = [r for r in OLD["rows"] if r["check"].startswith("fork lug")][0]["al_MPa"]
    add("S10", "centre plate peak (3D FE), 600 N", s10, SY_MIN, "", "simulated (FE)", "static")
    add("S11", "fork lug (3D FE), 600 N", s11, SY_MIN, "", "simulated (FE)", "static")
    add("S12", "pivot bore, cheek interior, pin in contact (FE-TRIG steel value, upper bound for 7075), 600 N", 473.5,
        SY_MIN, "first element layer 527.9 (u %.2f); typical-Sy u %.2f; 1.85 cheeks: %.0f" % (
            527.9 / SY_MIN, 473.5 / SY_TYP, 473.5 * 1.75 / 1.85),
        "simulated (FE-TRIG, steel) / assumed for 7075", "static")

    # ---------------- fatigue at 25 000 cycles, 517 N, R = 0 (SEAR-7075 stresses)
    fat = [r for r in OLD["rows"] if r["kind"] == "fatigue"]
    ids = ["F1", "F2", "F3", "F4", "F5", "F6"]
    for rid, r in zip(ids, fat):
        v = r["al_MPa"]
        note = "life %.3g cycles (1e5 limit %.1f: u %.2f)" % (life(v), smax_allow(N_OLD), v / smax_allow(N_OLD))
        if rid == "F5":
            ring = (327.5 / 2) / (2 * 1.5 * 0.9) * 3.0 * 1.5
            note += "; lug R2.5 (ring 1.5, the B2 outline): %.0f MPa, u %.2f" % (ring, ring / lim)
        if rid in ("F3", "F4", "F5"):
            note += "; without the fretting factor: %.0f MPa" % (v / 1.5)
        add(rid, r["check"], v, lim, note, r["label"], "fatigue")

    # ---------------- design S: spring leg on the rib (+y cheek corner, 1.75 + 0.25 of the centre plate)
    fin = S4["springs"]["final"]
    leg = 7.0
    F_latch = fin["latch_closing_Nmm"] / leg
    F_max = fin["T_max_Nmm"] / leg
    t_rib, L_rib, b_rib = 1.75, 1.328, 3.0     # cheek alone; protrusion = trim depth; root length along the arc (assumed >= 3.0)
    sig_rib = 6 * F_max * L_rib / (t_rib * b_rib ** 2)
    add("D1", "design S rib under the spring leg: in-plane bending of the 1.33 mm step, cheek 1.75 alone, at T_max %.0f N mm "
        "(%.1f N)" % (fin["T_max_Nmm"], F_max), sig_rib, lim,
        "latch leg force %.1f N; bound: whole leg force tangential at the step's full depth" % F_latch,
        "assumed (hand; spring torque simulated, TRIG-STOPS)", "fatigue")
    # leg tip on the rib corner: plastic flat that carries T_max at the 7075 hardness (shakedown size of the seat)
    H_al, H_st = 1470.0, 2900.0
    out["rib_seat"] = {"F_latch_N": round(F_latch, 2), "F_max_N": round(F_max, 2),
                       "flat_mm2_7075": round(F_max / H_al, 4), "flat_mm2_4140": round(F_max / H_st, 4),
                       "label": "assumed (the sharp seat corner flattens until the area carries the leg force at the "
                                "hardness, then shakes down)"}
    # Archard wear of the seat by the leg: per shot the leg slides at most the contact arc twice (open + cocking)
    slide = 2 * 6.34 * math.radians(46.5)       # mm per shot, bound: contact radius x deepest swing, twice
    F_avg = 0.5 * (fin["latch_closing_Nmm"] + fin["T_max_Nmm"]) / leg
    w_track = 0.3                                # mm, worn track width on the 2.0 rib (assumed)
    wear = {}
    for mat, H, ks in (("7075", H_al, {"greased": 1e-5, "dry": 1e-4}), ("4140", H_st, {"greased": 1e-6, "dry": 1e-5})):
        for cond, k in ks.items():
            V = k * F_avg * slide * N_LIFE / H
            wear[f"{mat}_{cond}"] = {"V_mm3_25000": round(V, 4), "depth_mm_25000": round(V / (w_track * slide / 2), 4),
                                     "depth_mm_5000": round(V / 5 / (w_track * slide / 2), 4)}
    out["rib_wear"] = {"slide_per_shot_mm_bound": round(slide, 2), "F_avg_N": round(F_avg, 2), "track_mm": [w_track, round(slide / 2, 2)],
                       "cases": wear, "leg_reach_margin": "2.0 deg at 600 N on the soft TPU end (TRIG-STOPS); 0.1 mm "
                       "off the seat corner at r 6.3 mm is about 0.9 deg",
                       "label": "assumed (Archard, k order of magnitude as SEAR-7075 W1/W2)"}

    # ---------------- design S: the stop sleeve on the sear at the release (TRIG-STOPS loads)
    # contact point on the sear outline at -33.98 deg: B(-195.48, 15.93) in the sear's latch-pose frame, 6.34 mm
    # above the pivot, force direction (0.881, -0.474), arm 5.561 mm (TRIG-STOPS 5.562). That point is on the cheeks'
    # nose arm: the centre plate ends 3.19 mm lower (generator) / at z 12.6 (CAD-D2 read). The sleeve covers
    # y -5.25..+2.85, so it bears on the -y cheek alone (1.75 mm), not on 8.1 mm of sear.
    sec = {"z_mm": 13.6, "b_mm": 7.49, "M_per_F_mm": 0.87, "sig_per_F_MPa_per_N_t1.75": 0.089}   # worst cheek-only section
    imp = {}
    for mat in ("4140", "7075"):
        for tag in ("TPU95A_assumed", "measured_146.2"):
            d = REL[f"{mat}_{tag}"]["design"]
            imp[f"{mat}_{tag}"] = {F: {"F_N": d[F]["F_N"], "cheek_bending_MPa": round(d[F]["F_N"] * sec["sig_per_F_MPa_per_N_t1.75"], 1),
                                       "line_load_N_per_mm_on_1.75": round(d[F]["F_N"] / 1.75, 1),
                                       "line_load_N_per_mm_on_8.1": round(d[F]["F_N"] / 8.1, 1)} for F in d}
    out["impact"] = {"contact_B": [-195.481, 15.932], "arm_mm": 5.561, "plates_at_contact": "cheeks only (centre plate "
                     "3.19 mm below, generator; z <= 12.6, CAD-D2)", "sleeve_covers_y": [-5.25, 2.85],
                     "loaded_width_mm": 1.75, "TRIG-STOPS_width_mm": 8.1, "section": sec, "cases": imp,
                     "label": "simulated release energies (TRIG-STOPS machinery), assumed TPU law; section by hand"}
    F517 = {}
    for mat in ("4140", "7075"):
        d = REL[f"{mat}_measured_146.2"]["design"]
        F517[mat] = d["408.0"]["F_N"] + (517 - 408) / (600 - 408) * (d["600.0"]["F_N"] - d["408.0"]["F_N"])
    add("D2", "design S impact, -y cheek nose arm, bending at the worst cheek-only section, 517 N (stiff sleeve, "
        "TRIG-STOPS loads)", F517["7075"] * sec["sig_per_F_MPa_per_N_t1.75"], lim,
        "steel sear the same row: %.0f MPa; ON TRIG-STOPS' LOADS, which assume 8.1 mm of contact: on 1.75 mm the sleeve "
        "is %.1fx stiffer-loaded per mm and the law no longer holds (see impact)" % (
            F517["4140"] * sec["sig_per_F_MPa_per_N_t1.75"], 8.1 / 1.75),
        "simulated loads / assumed section", "fatigue")
    d6 = REL["7075_measured_146.2"]["design"]["600.0"]["F_N"]
    add("D3", "design S impact, cheek bending, 600 N once (stiff sleeve, TRIG-STOPS loads)", d6 * sec["sig_per_F_MPa_per_N_t1.75"],
        SY_MIN, "pivot reaction %.0f N < latch pivot load 1430 N (S5/S6 cover the boss)" % d6,
        "simulated loads / assumed section", "static")

    # ---------------- design F (nut stop sleeve) with the sear's inertia: direct base + soft-string envelopes
    import sys
    sys.path.insert(0, str(ROOT / "docs" / "trig_stops"))
    import stops_recommended as SR
    import stop_designs as SD
    rn = SR.REC["nut"]
    SD.STOPS["nut"] = {"a": rn["a"], "w": rn["w"], "R_part": rn["R_part"]}
    SS = json.loads((HERE / "sear7075b_softstring.json").read_text(encoding="utf-8"))
    nut = {}
    for mat in ("4140", "7075"):
        for F0 in ("408", "600"):
            E = max(v["nut_E_max"] for k, v in SS.items() if k.startswith(mat + "_") and k.endswith("_" + F0))
            r = {"E_J": E}
            for Ec in (54.3, 90.7, 143.5):
                s = SD.solve_sleeve(E, rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut", E_c=Ec)
                r[str(Ec)] = {"strain": round(s["strain"], 3), "pin_MPa": round(s["pin_bending_MPa"], 1)}
            nut[f"{mat}_{F0}"] = r
    out["nut_sleeve"] = {"rule": "nut impact energy = max of the base and soft-string envelopes over 18 cases and both "
                                 "sear-sleeve moduli; sleeve design F, TPU at test 0b's floor 54.3 and the window 90.7-143.5 MPa",
                         "limits": "408 N: strain <= 0.40 (long life), pin <= 743 MPa (fatigue); 600 N: strain <= 0.60",
                         "TRIG-STOPS_design_E_J_steel": {"408": 0.1043, "600": 0.2457}, "cases": nut,
                         "label": "simulated energies, assumed TPU law (TRIG-STOPS)"}
    for mat in ("4140", "7075"):
        r = nut[f"{mat}_408"]
        add(f"N1_{mat}", "design F nut sleeve, 408 N, strain at the window's soft end 90.7 MPa (sear %s)" % mat,
            r["90.7"]["strain"], 0.40, "E %.4f J; at test 0b's floor 54.3: %.3f; pin at 143.5: %.0f MPa (743)" % (
                r["E_J"], r["54.3"]["strain"], r["143.5"]["pin_MPa"]), "simulated / assumed", "fatigue")
        r6 = nut[f"{mat}_600"]
        add(f"N2_{mat}", "design F nut sleeve, 600 N, strain at test 0b's floor 54.3 MPa (sear %s)" % mat,
            r6["54.3"]["strain"], 0.60, "E %.4f J; pin at 143.5: %.0f MPa" % (r6["E_J"], r6["143.5"]["pin_MPa"]),
            "simulated / assumed", "static")

    out["rows"] = rows
    (HERE / "sear7075b_checks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["inputs"], indent=0))
    for r in rows:
        print(f"{r['id']:7s} {r['kind']:8s} {r['value']:7.3f} / {r['limit']:7.3f} u {r['u']:.3f} {'pass' if r['pass'] else 'FAIL'}  {r['check'][:60]} | {r['note'][:110]}")
    print(json.dumps({k: out[k] for k in ("rib_seat", "rib_wear")}, indent=0))
    print(json.dumps(out["impact"]["cases"], indent=0)[:1500])


if __name__ == "__main__":
    main()
