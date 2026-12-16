"""PINS-SIMPLE: checks for HW-SIMPLIFY ideas I2, I3, I5, I8 (hand checks on CAD-measured geometry).

Writes pins_simple.json next to this file. Every number carries a label:
  cad      = measured in Gabriel's SolidWorks assembly on 2026-12-15 (PINS-SIMPLE session, PX2 Load/Preload)
  assumed  = a handbook or catalogue value, or a hand formula
  simulated= from an audited twin result (file named)
Run: python -m docs.pins_simple.pins_simple   (or python docs/pins_simple/pins_simple.py)
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).with_suffix(".json")
r = {}

# ---------------------------------------------------------------- I2: release-block pin from P06 music wire
# CAD: TriggerLeft / TriggerRight blind Ø1.0 holes, each 1.2 deep (B y 3.5..4.7 and -4.7..-3.5);
# TriggerReleaseBlock Ø1.10 through hole, 7.0 long (B y -3.5..3.5). Cavity = 1.2 + 7.0 + 1.2.
cav = 1.2 + 7.0 + 1.2
L_nom, L_tol = 9.2, 0.1
L_min, L_max = L_nom - L_tol, L_nom + L_tol
d_w, d_w_tol = 1.00, 0.015          # assumed: EN 10270-1 music wire tolerance at Ø1.0 (±0.015 taken as the worst)
hole_blk = 1.10
eng_min = L_min - 7.0 - 1.2          # wire pushed fully into one half: what is left in the other half
end_float = (cav - L_max, cav - L_min)
# Straightness: the wire is held at both ends in the Ø1.0 holes; it may bow inside the block's Ø1.10 hole by up
# to the radial clearance without touching. A bigger bow is pressed straight and pushes the block sideways.
c_rad = (hole_blk - (d_w + d_w_tol)) / 2
E = 206000.0
I = math.pi * d_w ** 4 / 64
def bow_force(s):                    # centre-loaded beam pinned at its ends over the cavity length
    return max(0.0, 48 * E * I * (s - c_rad) / cav ** 3)
R_min_coil = L_nom ** 2 / (8 * c_rad)  # smallest natural bend radius whose sagitta over 9.2 fits the clearance
r["I2"] = {
    "verdict": "applied",
    "pin_load_N": {"value": 0.0, "label": "simulated (TRIG-NOBLOCK: 0 N at all 7 roller points; HW-SIMPLIFY I2)"},
    "cavity_mm": {"value": round(cav, 2), "label": "cad"},
    "wire_length_mm": {"value": [round(L_min, 2), round(L_max, 2)], "label": "assumed (garage cut 9.2 +-0.1)"},
    "end_float_mm": {"value": [round(v, 2) for v in end_float], "label": "cad + assumed"},
    "min_engagement_in_a_half_mm": {"value": round(eng_min, 2), "label": "cad + assumed",
                                    "note": "0.9 d; the pin only captures the block, the halves close over it"},
    "block_hole_radial_clearance_mm": {"value": round(c_rad, 4), "label": "cad + assumed (wire at +0.015)"},
    "max_bow_mm": {"value": round(c_rad, 3), "label": "assumed",
                   "bench_check": "caliper across the bowed piece (jaws flat on it) reads <= 1.05"},
    "natural_bend_radius_needed_mm": {"value": round(R_min_coil, 0), "label": "assumed (sagitta L^2/8R)"},
    "push_on_block_if_bow_0p10_N": {"value": round(bow_force(0.10), 1), "label": "assumed (beam 48EI/L^3)"},
    "wire_strength_vs_dowel": {"value": "Rm about 2000-2400 MPa (music wire) vs 1300 (hardened dowel)",
                               "label": "assumed"},
}

# ---------------------------------------------------------------- I3: BoltHold pivot on an M2 x 10 screw
ear_t = 2.5                    # cad: BoltHoldBracket ear thickness (B y -7.55..-5.05)
arm_t = 3.0                    # cad: BoltHoldArm plate = bore length (B y -1.55..+1.45)
d_major = (1.886, 1.981)       # assumed: M2 6g major diameter range (the arm turns on the thread crests)
d_major_typ = 1.93             # assumed: a typical screw, mid-band
# The arm hole is Ø2.0 H7 reamed (T01 reamer, as before PINS-SIMPLE), not the spec's Ø2.1 drilled (Decision 3).
holes = {"2.0 H7 reamed (chosen)": (2.000, 2.010), "2.1 drilled (spec, rejected)": (2.10, 2.13)}
# A bore of length L on a pin with diametral clearance c tilts until it touches at both ends,
# diagonally: +-c/L EACH WAY about any axis normal to the screw (round 1 wrongly halved this).
def tilt_each_way(c):
    return c / arm_t
# cad: pivot B(-206.0, -0.05, 35.5) -> foot pad lowest line centre B(-162.635, -0.05, 27.709); pad bottom is an R3
# cylinder about y, flat line y -1.35..+1.25 about the bolt axis y 0, side edges R0.2.
foot_dx, foot_dz = 43.365, -4.791
lever_y = math.hypot(foot_dx, foot_dz)     # rock about z moves the foot dx*t sideways, about x dz*t: worst combined
pad_half_flat, pad_edge_r, shaft_r = 1.25, 0.2, 2.5   # 1.25: the shorter side of the flat (+y), worst
bolt_side_play = 0.25          # cad: tang 2.5 in the 3.0 nut groove, +-0.25 (BOLT-G F3), the bolt end under the foot
gap_tang = 0.15                # cad: pad lowest point above the tang top with the arm on its stop (BOLT-G 3.1)
F_pivot = 4.0                  # assumed upper bound (HW-BUY S5: pivot load < 4 N)
tau_5052 = 0.6 * 228           # assumed: 5052-H32 ultimate shear about 0.6 Rm
A_strip = 0.5 * math.pi * 2.0 * ear_t      # assumed: half the cylinder at the major diameter over the engagement
P_foot = 1.54                 # assumed/simulated: foot force on the shaft (BOLT-G established)
def contact_deg(shift, bolt_shift=0.0):
    """Angle off the shaft crown of the pad's contact when the foot is `shift` mm sideways."""
    off = abs(shift) + bolt_shift - pad_half_flat
    return 0.0 if off <= 0 else math.degrees(math.asin(min(1.0, off / (shaft_r + pad_edge_r))))
rock = {}
for name, (h_lo, h_hi) in holes.items():
    c_worst = h_hi - d_major[0]
    c_typ = (h_lo + h_hi) / 2 - d_major_typ
    c_min = h_lo - d_major[1]
    t = tilt_each_way(c_worst)
    shift = lever_y * t
    phi = contact_deg(shift)
    phi_b = contact_deg(shift, bolt_side_play)
    rock[name] = {
        "diametral_play_mm": {"min": round(c_min, 3), "typical": round(c_typ, 3), "worst": round(c_worst, 3)},
        "rock_each_way_rad": {"typical": round(tilt_each_way(c_typ), 4), "worst": round(t, 4)},
        "foot_side_shift_each_way_mm": {"typical": round(lever_y * tilt_each_way(c_typ), 2), "worst": round(shift, 2)},
        "contact_off_crown_deg": {"typical": round(contact_deg(lever_y * tilt_each_way(c_typ)), 1),
                                  "worst": round(phi, 1), "worst_with_bolt_0p25_away": round(phi_b, 1)},
        "hold_down_fraction_worst": round(math.cos(math.radians(phi_b)), 3),
        "side_push_on_bolt_worst_N": round(P_foot * math.sin(math.radians(phi_b)), 2),
        "tang_gap_worst_mm": round(gap_tang - 1.5 * t, 3),
    }
r["I3"] = {
    "verdict": "applied",
    "ear_hole": {"value": "Ø2.0 -> Ø1.6 tap drill, tapped M2 (BoltHoldBracket Sketch_EarHoles D3)", "label": "cad"},
    "arm_hole": {"value": "Ø2.0 H7 reamed, unchanged from before PINS-SIMPLE (BoltHoldArm Sketch_Profile D3 2.0; "
                          "round 1's Ø2.1 reverted 12-16)", "label": "cad"},
    "free_turn_min_play_mm": {"value": round(2.000 - d_major[1], 3), "label": "assumed (H7 low end vs max 6g crest)",
                              "bench_check": "arm turns by its own weight on the screw before the spring goes in; "
                                             "if not, try another M2 x 10 from the kit. Never open the hole past 2.0 H7"},
    "thread_engagement_mm": {"value": ear_t, "ratio_to_d": round(ear_t / 2.0, 2), "label": "cad"},
    "tip_past_ear_face_mm": {"value": 0.8, "label": "cad (screw B y -8.35..+3.65, ear outer face -7.55)"},
    "head_gap_to_arm_mm": {"value": 0.2, "label": "cad (mate Distance_M2Head_Arm, as the e-clip was)"},
    "thread_strip_capacity_N": {"value": round(tau_5052 * A_strip), "vs_load_N": F_pivot,
                                "margin": round(tau_5052 * A_strip / F_pivot), "label": "assumed (hand)"},
    "bearing_on_ear_MPa": {"value": round(F_pivot / (2.0 * ear_t), 2), "label": "assumed (hand)"},
    "arm_ligament_to_set_screw_hole_mm": {"value": round(3.0 - 0.8 - 1.0, 2), "label": "cad (unchanged)"},
    "arm_boss_wall_mm": {"value": round(2.2 - 1.0, 2), "label": "cad (unchanged)"},
    "ear_ligament_to_stop_hole_mm": {"value": round(math.hypot(3.0, 2.5) - 0.8 - 1.0, 3), "was": 1.905, "label": "cad"},
    "spring_bore_radial_clearance_mm": {"value": round((3.5 - d_major[1]) / 2, 3), "was": 0.75, "label": "cad + assumed"},
    "rock": {"value": rock, "label": "assumed (hand: tilt +-c/L, CAD geometry of pad, pivot and bolt)"},
    "rock_check_cad": {"value": "Ø2.0 hole, arm turned +-0.0413 rad about z and about x at the pivot (PX2 Load, 12-16): "
                                "pad flat line y -3.139..-0.542 / +0.442..+3.039 (about z), pad low point 27.709 -> "
                                "27.662 (about x, tang gap 0.150 -> 0.103); nearest parts stop pin 2x10 0.639 "
                                "(0.700 at rest), BoltFletch 2.121, bracket 3.295, BoltGuide 4.284, MidPlateV2 4.722, "
                                "string 6.494 mm; zero only for the screw (bearing), set screw, spring and bolt "
                                "(designed, also at rest); transform restored to 2.2e-16", "label": "cad"},
    "screw_clearances_mm": {"value": {"Bolt_B250": 23.68, "BoltGuide": 34.25, "BoltHoldSpring": 0.46,
                                      "2x10 Dowel-2 (stop pin)": 0.91, "M2x4 SetScrew": 0.97, "Tensioner": 10.5},
                            "label": "cad (PX2 Load, IMeasure)"},
    "interference": {"value": "Load and Preload: M2x10 in the bracket's Ø1.6 tap hole 2.827 mm3 (modelled "
                              "thread, same convention as the M2x4 set screw 3.219); nothing else new",
                     "label": "cad"},
    "M3_rejected": {"value": "ligament to the arm's M2 hole 1.2 -> 0.6 mm with a Ø3.2 hole (HW-SIMPLIFY)",
                    "label": "cad"},
}

# ---------------------------------------------------------------- I5: 2 x 25 at bought length (6 x 26 dropped)
r["I5"] = {
    "verdict": "applied to pin C (StopPin2x24-3, the only Ø2 x 24 left in the CAD after STOPS-CAD)",
    "pin": {"value": "Ø2 x 24 -> Ø2 x 25, ends B y +-12.5, flush with both OutPlateV2 outer faces", "label": "cad"},
    "holes": {"value": "Ø2 through in all four plates (outer plates 2.0 thick): no bore depth to set", "label": "cad"},
    "lever_sweep_min_gap_mm": {"value": 9.71, "label": "cad",
                               "note": "A. Arm-1 turned about the lever pivot -15..+135 deg from stow in 15 deg "
                                       "steps (alpha 7 -> 139.7 is the + side): PlateArm / PlateArm_ M at "
                                       ">= 9.71 mm from the pin over the real travel. The crank plates pass over the "
                                       "pin end only if turned -60..-105 deg, i.e. up through the bow, which the "
                                       "lever cannot do; even there the gap is the 0.1 mm plate-face gap"},
    "other_neighbours_mm": {"value": {"Tensioner": 1.40, "HandleLeft/Right": 4.72, "DetentWire": 2.96,
                                      "TriggerLeft/Right": 2.20, "SearSpring": 0.016},
                            "label": "cad", "note": "SearSpring leg S2 rests under pin C by design, mid-span, "
                                                    "not at the ends"},
    "interference": {"value": "none for StopPin2x24-3 in Load or Preload", "label": "cad"},
    "length_tolerance_note": {"value": "if a pin measures over 25.2, centre it: each end is then <= 0.1 proud, "
                                       "inside the 1.40 mm to the Tensioner", "label": "assumed"},
    "6x26_half": {"value": "dropped by the coordinator 12-14 (cam axles are NRB 6 x 25 needle rollers)",
                  "label": "assumed"},
}

# ---------------------------------------------------------------- I8: eccentric bushes fitted on assembly
k_nom = 1.585                  # deg of rest per sin(bush turn) at offset 0.200 (TRIG-HW)
e_nom = 0.200
rest = {"set point (TRIG-HOLD)": -0.33, "fallback (bench sheet section 3)": -0.52, "never past": -0.67}
table = []
for e in (0.17, 0.18, 0.19, 0.20, 0.21, 0.22, 0.23):
    k = k_nom * e / e_nom
    row = {"offset_mm": e, "range_deg": round(k, 3)}
    for name, rr in rest.items():
        row[name] = round(math.degrees(math.asin(-rr / k)), 1)
    table.append(row)
# A mark angle written for 0.200 applied to a 0.23 bush:
over = round(-k_nom * 0.23 / e_nom * math.sin(math.radians(25.0)), 3)
r["I8"] = {
    "verdict": "applied as a drawing note and a bench rule written as the rest angle",
    "drawing_note": {"value": "OD: mill to turn by hand in the reamed plate hole, no shake; bore Ø4 H7; "
                              "offset 0.20 +-0.03; both bushes in the same set-up", "label": "assumed"},
    "adjust_range_deg": {"value": [round(k_nom * 0.17 / e_nom, 2), round(k_nom * 0.23 / e_nom, 2)],
                         "label": "assumed (1.585 x e / 0.200, TRIG-HW)"},
    "why_the_rule_is_an_angle": {"value": f"25 deg of mark on a 0.23 bush gives rest {over} deg, past the "
                                          "-0.74 deg creep limit (bench sheet section 3); the mark limit must "
                                          "follow the measured offset", "label": "assumed (hand)"},
    "mark_table_deg_down": {"value": table, "label": "assumed (asin(rest / (1.585 e/0.2)))"},
    "OD_clearance_effect": {"value": "0.02 mm diametral float = 0.01 mm of bolt = 0.08 deg of rest at r 7.23 "
                                     "before threadlocking; the bushes are locked after setting", "label": "assumed"},
    "overtravel_at_extremes": {"value": round(20.51 - k_nom * 0.23 / e_nom, 2), "limit": 18.0,
                               "label": "assumed (TRIG-HW 20.51 deg nominal)"},
}

OUT.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
if __name__ == "__main__":
    for k, v in r.items():
        print(k, v["verdict"])
    for row in table:
        print(row)
    print("I2 bend radius needed", round(R_min_coil), "mm; push at 0.10 bow", round(bow_force(0.10), 1), "N")
    print("I3 strip", round(tau_5052 * A_strip), "N")
    for k, v in rock.items():
        print(k, v)
