"""SMALL-PARTS, the hand calculations.   python docs/cad/SMALL-PARTS/hand_calcs.py  -> hand_calcs.json   (all: hand calculation)"""
import json
import math
from pathlib import Path

R = {}
# stop screw and tongue. 66 N mm: the arm's spring at rest. 833 N mm: 185 MPa in the arm at a dry-fire string hit on it (DRYFIRE-HITS), W = 3 x 3^2 / 6
A, A_OLD, FOOT = 6.5, 3.0, 43.365                      # pivot to new screw, to today's screw, to the foot
ROOT, W = 3.5, 6.0 * 2.5 ** 2 / 6                      # hole to the tongue's root; its section modulus
SY_5052, M3_CORE = 193.0, 5.03                         # MPa (5052-H32), mm2
R["spring_on_stop_N"] = {"today": 66 / A_OLD, "new": 66 / A}
R["tongue_spring_MPa"] = 66 / A * ROOT / W
f = 185 * 4.5 / A
R["dry_fire_on_arm"] = {"screw_N": f, "tongue_MPa": f * ROOT / W, "u_tongue": f * ROOT / W / SY_5052, "screw_MPa": f / M3_CORE}
R["foot_push_that_bends_the_tongue_N"] = SY_5052 * W / ROOT * A / FOOT
z3 = math.pi * 2.387 ** 3 / 32
Z_STRING, F_STRING = 28.9, 188.0                       # B z just under the head's side, and a sideways push: both assumed
m_root, m_mid = F_STRING * (Z_STRING - 25.5), F_STRING * (Z_STRING - 24.25)      # at the tongue's face, at its mid-thickness
R["string_under_the_arm_188N_assumed"] = {"M3x8_core_MPa": m_root / z3, "u_M3_of_640": m_root / z3 / 640, "tongue_MPa": m_mid / W, "u_tongue": m_mid / W / SY_5052,
                                          "an_M2x10_there_MPa": m_root / (math.pi * 1.509 ** 3 / 32), "note": "cantilever; in the 60 simulated dry fires the string stops about 8 mm ahead of the screw"}
R["foot_per_turn_mm"] = {"today_M2": 0.4 * FOOT / A_OLD, "new_M3": 0.5 * FOOT / A, "deg_for_0.1mm": 360 * 0.1 / (0.5 * FOOT / A)}
# rear countersunk screws of the bracket, M3 x 6: 2.5 in the bracket, the rest in the Tensioner (7075)
R["M3x6_thread_mm"] = 6 - 2.5
R["M3x6_thread_strips_at_N"] = math.pi * 2.5 * 3.5 * 0.5 * 0.577 * 460
# bush: 217 N mm = the most torque friction asks for, on two ends of a flat blade 0.5 deep
for b in (5.0, 6.0):
    w = b / 2 - 2.0
    R[f"bush_slot_blade_{b:.0f}_MPa"] = 217 / (2 * (2 + w / 2)) / (w * 0.5)
# release block's pin holes: wall to the trigger's edge
R["pin_hole_wall_mm"] = {"today": 0.40, "new": 0.35, "u_scaled": [0.41, 0.41 * 0.40 / 0.35]}
# sear at the 600 N case, scaled from today's solve by the new/old ratio at 408 N
R["sear_600N_scaled"] = {"axle_bore_MPa": 350.8 * 226.3 / 264.6, "u": 350.8 * 226.3 / 264.6 / 460, "layer_step_MPa": 241.7 * 184.6 / 183.6, "latched_axle_bore_u": 275.1 * 226.3 / 264.6 / 460}


def r3(o):
    if isinstance(o, dict):
        return {k: r3(v) for k, v in o.items()}
    if isinstance(o, list):
        return [r3(v) for v in o]
    return float(f"{o:.3g}") if isinstance(o, float) else o


R = r3(R)
Path(__file__).with_name("hand_calcs.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(R, indent=1))
