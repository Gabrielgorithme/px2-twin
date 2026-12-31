"""KNOB-B-CHECK: stack-up of the M6 x 10 screw against the knob's blind thread, and the thread's strength, by hand (computed; dimensions of the screw from ISO 10642, sizes read 2026-12-31).

    python -m docs.dryfire.knob_b.thread      -> thread.json"""
import json
import math
from pathlib import Path

P, D, D2 = 1.0, 6.0, 5.350
HEAD_D, FLUSH, LEN_TOL = 13.44, 0.35, 0.29      # gauge diameter of the head, how far the head may sit under the gauge, length 10 (js15): ISO 10642 table 1
ARM, TOP, TAU_7075, TAU_SCREW = (9.0, 19.0), 23.5, 331.0, 0.6 * 1040.0      # shear strengths: 7075-T6 handbook (MIL-HDBK order of size), 10.9 steel 0.6 Rm; both assumed
TOL = dict(seat_D=0.1, blind=0.1, neck=0.1, spigot_hole=0.05, foot=0.05)
F = {"clamp, highest of the 4 N·m band": 4200.0, "clamp, highest of the 5 N·m band": 5200.0}


def stack(seat, neck, blind, lead, long):
    lo, hi = [], []
    for s in (-1, 1):
        gauge = ARM[0] + (seat + s * TOL["seat_D"] - HEAD_D) / 2      # plane where the seat has the gauge's diameter
        lo.append(gauge)
        hi.append(gauge + FLUSH)
    face = min(lo), max(hi)                                       # height of the head's face
    tip = face[0] + long - LEN_TOL, face[1] + long + LEN_TOL
    full = blind - TOL["blind"] - 0.2 - lead                      # tap stopped 0.2 off the floor
    hold = [tip[0] - (neck + TOL["neck"]) - 2 * P, (tip[0] + tip[1]) / 2 - neck - P]      # worst: 2 pitches of the screw's end incomplete, as the standard allows
    asn = math.pi * D * (1 / (2 * P) * P + 0.57735 * (D - D2)) / P * 1.0      # nut thread's shear area per mm, basic profile
    asb = math.pi * (D - 1.0825 * P) * (0.5 + 0.57735 * (D2 - (D - 1.0825 * P)))      # screw thread's
    return dict(seat_D=seat, screw=f"M6 x {long:g} ISO 10642", head_inside_the_arm_mm=[round(v - ARM[0], 2) for v in face], screw_end_z=[round(v, 2) for v in tip], full_thread_to_z=round(full, 2), spare_thread_past_the_screw_mm=round(full - tip[1], 2),
                metal_under_the_top_mm=[round(TOP - blind - TOL["blind"], 2), round(TOP - blind, 2)], engaged_full_thread_mm=dict(least=round(hold[0], 2), usual=round(hold[1], 2)),
                strips_at_N={k: dict(knob=round(TAU_7075 * asn * h), screw=round(TAU_SCREW * asb * h)) for k, h in (("least", hold[0]), ("usual", hold[1]))},
                u_strip_knob={k: {q: round(f / (TAU_7075 * asn * h), 2) for q, f in F.items()} for k, h in (("least", hold[0]), ("usual", hold[1]))}, shear_area_mm2_per_mm=dict(knob=round(asn, 1), screw=round(asb, 1)))


if __name__ == "__main__":
    out = dict(label="computed by hand; strengths assumed", tolerances=TOL,
               chosen=stack(13.6, 15.0, 22.2, 2.0, 10.0), KNOB_LOOK_M6x12=stack(12.8, 15.5, 22.2, 2.0, 12.0), same_with_118_deg_drill_point=dict(floor_of_full_diameter_z=round(TOP - 1.0 - 2.5 / math.tan(math.radians(59)), 2), note="tip 1.0 under the top; the full thread then ends 2.2 lower, at z 18.8: short of the longest screw's end"))
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=0, ensure_ascii=False))
