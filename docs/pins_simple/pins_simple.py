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
arm_t = 3.0                    # cad: BoltHoldArm plate
d_major = (1.886, 1.981)       # assumed: M2 6g major diameter range
hole_arm = (2.10, 2.13)        # assumed: Ø2.1 drill in 7075, as drilled
c_dia = (hole_arm[0] - d_major[1], hole_arm[1] - d_major[0])
tilt = [c / arm_t for c in c_dia]          # rad, the arm rocking on the thread crests across its 3 mm bore
foot_r = 44.1                  # cad: pivot B(-206.0, 35.5) to foot pad centre B(-162.64, 30.71)
F_pivot = 4.0                  # assumed upper bound (HW-BUY S5: pivot load < 4 N)
tau_5052 = 0.6 * 228           # assumed: 5052-H32 ultimate shear about 0.6 Rm
A_strip = 0.5 * math.pi * 2.0 * ear_t      # assumed: half the cylinder at the major diameter over the engagement
r["I3"] = {
    "verdict": "applied",
    "ear_hole": {"value": "Ø2.0 -> Ø1.6 tap drill, tapped M2 (BoltHoldBracket Sketch_EarHoles D3)", "label": "cad"},
    "arm_hole": {"value": "Ø2.0 H7 -> Ø2.1 drilled (BoltHoldArm Sketch_Profile D3)", "label": "cad"},
    "thread_engagement_mm": {"value": ear_t, "ratio_to_d": round(ear_t / 2.0, 2), "label": "cad"},
    "tip_past_ear_face_mm": {"value": 0.8, "label": "cad (screw B y -8.35..+3.65, ear outer face -7.55)"},
    "head_gap_to_arm_mm": {"value": 0.2, "label": "cad (mate Distance_M2Head_Arm, as the e-clip was)"},
    "thread_strip_capacity_N": {"value": round(tau_5052 * A_strip), "vs_load_N": F_pivot,
                                "margin": round(tau_5052 * A_strip / F_pivot), "label": "assumed (hand)"},
    "bearing_on_ear_MPa": {"value": round(F_pivot / (2.0 * ear_t), 2), "label": "assumed (hand)"},
    "arm_ligament_to_set_screw_hole_mm": {"value": round(3.0 - 0.8 - 1.05, 2), "was": 1.2, "label": "cad"},
    "arm_boss_wall_mm": {"value": round(2.2 - 1.05, 2), "was": 1.2, "label": "cad"},
    "ear_ligament_to_stop_hole_mm": {"value": round(math.hypot(3.0, 2.5) - 0.8 - 1.0, 3), "was": 1.905, "label": "cad"},
    "spring_bore_radial_clearance_mm": {"value": round((3.5 - d_major[1]) / 2, 3), "was": 0.75, "label": "cad + assumed"},
    "diametral_play_on_crests_mm": {"value": [round(c, 3) for c in c_dia], "label": "assumed"},
    "arm_rock_rad": {"value": [round(t, 3) for t in tilt], "label": "assumed"},
    "foot_side_shift_mm": {"value": round(foot_r * tilt[1] / 2, 2), "label": "assumed (each way, worst)"},
    "rock_check_cad": {"value": "arm turned +-0.045 rad about z and about x at the pivot: foot B y -2.00 / +1.90; "
                                "nearest parts BoltGuide 4.33, MidPlateV2 4.71, bracket 3.28, stop pin 2x10 0.63, "
                                "string 6.49 mm; touching only the screw (the bearing) and the spring leg / bolt "
                                "(designed contacts, also at 0 rad)", "label": "cad"},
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
    print("I3 strip", round(tau_5052 * A_strip), "N; foot shift", round(foot_r * tilt[1] / 2, 2))
