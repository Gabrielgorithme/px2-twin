"""KNOB-B-CHECK: stack-up of the M6 x 10 screw against the knob's blind thread, at both ends of the screw, and the thread's strength, by hand
(computed; screw sizes from ISO 10642 table 1 with its note 8, read 2026-12-31).

Every height is from the face that locates it, with the tolerances of the README's table: the knob's foot sits on the arm's top (z 19), the arm's thickness puts
the seat below it, and the knob's bore, thread and hole floor are measured from the spigot's end.

    python -m docs.dryfire.knob_b.thread      -> thread.json"""
import json
import math
from pathlib import Path

P, D, D2 = 1.0, 6.0, 5.350
HEAD_D, FLUSH, LEN_TOL = 13.44, 0.35, 0.29      # gauge diameter of the head, how far the head may sit under the gauge, length 10 (js15)
RUNOUT = 3 * P                                  # short screws are "threaded to the head within 3P": full thread is only sure this far above the cone's D6
END = 2 * P                                     # and up to 2 pitches at the point may be incomplete
FOOT, TAU_7075, TAU_SCREW = 19.0, 331.0, 0.6 * 1040.0      # shear strengths: 7075-T6 handbook, 10.9 steel 0.6 Rm; both assumed
LEAD, OFF = 2.0, 0.2                            # bottoming tap's lead, and how far off the floor it stops
PULL = {"4 N·m, highest clamp with the dry fire": 4300.0, "5 N·m, highest clamp": 5200.0}      # 4.2 kN of clamp; the dry fire adds 0.1 at most (results.json, P_clamp and P_fit03)
# (nominal, below, above)
DIM = dict(arm=(10.0, 0.05, 0.05), seat_D=(13.6, 0.1, 0.1), top=(4.5, 0.1, 0.1), spigot=(5.4, 0.05, 0.0), bore=(1.4, 0.1, 0.1), hole=(8.6, 0.05, 0.05))


def span(name, dims):
    n, a, b = dims[name]
    return n - a, n, n + b


def stack(dims, long):
    arm, seat, top, spig, bore, hole = (span(k, dims) for k in ("arm", "seat_D", "top", "spigot", "bore", "hole"))
    gauge = [FOOT - arm[2] + (seat[0] - HEAD_D) / 2, FOOT - arm[0] + (seat[2] - HEAD_D) / 2]      # plane where the seat has the gauge's diameter
    face = gauge[0], gauge[1] + FLUSH
    tip = face[0] + long - LEN_TOL, face[1] + long + LEN_TOL
    inside = (seat[0] - HEAD_D) / 2, (seat[2] - HEAD_D) / 2 + FLUSH                              # head's face above the arm's underside
    d6 = FOOT - arm[0] + (seat[2] - D) / 2                                                       # the head's cone is down to D6 here, at the highest
    start = FOOT - spig[2] + bore[0], FOOT - spig[0] + bore[2]                                   # knob's thread starts
    full = FOOT - spig[2] + hole[0] - OFF - LEAD                                                 # and is full up to here, at the lowest
    metal = FOOT + top[0] - (FOOT - spig[0] + hole[2]), top[1] - (hole[1] - spig[1])
    hold = dict(least=tip[0] - END - start[1], usual=(tip[0] + tip[1]) / 2 - P - (FOOT - spig[1] + bore[1]))
    asn = math.pi * D * (0.5 + 0.57735 * (D - D2))                                               # shear area per mm: nut thread, basic profile
    asb = math.pi * (D - 1.0825 * P) * (0.5 + 0.57735 * (D2 - (D - 1.0825 * P)))                 # screw thread
    return dict(screw=f"M6 x {long:g} ISO 10642", dims={k: list(v) for k, v in dims.items()},
                head_inside_the_arm_mm=[round(v, 2) for v in inside], screw_end_z=[round(v, 2) for v in tip],
                point_end=dict(full_thread_to_z=round(full, 2), spare_mm=round(full - tip[1], 2)),
                head_end=dict(knob_thread_starts_z=[round(v, 2) for v in start], head_cone_ends_z=round(d6, 2), unthreaded_under_the_head_allowed_mm=round(start[0] - d6, 2),
                              the_standard_allows_mm=RUNOUT, spare_mm=round(start[0] - d6 - RUNOUT, 2)),
                metal_under_the_top_mm=[round(v, 2) for v in metal],
                engaged_full_thread_mm={k: round(v, 2) for k, v in hold.items()},
                strips_at_N={k: dict(knob=round(TAU_7075 * asn * h), screw=round(TAU_SCREW * asb * h)) for k, h in hold.items()},
                u_strip_knob={k: {q: round(f / (TAU_7075 * asn * h), 2) for q, f in PULL.items()} for k, h in hold.items()})


def hand_check(dims, long):
    """The bought screw turned into the knob alone until it stops: from the spigot's end to the head's flat face, `gap`. Mounted, that distance is arm - spigot - r, with r the head's depth
    in the seat as measured on the bar. The screw clamps if gap is smaller. `limit` + r is the README's number."""
    arm, spig, hole, seat = (span(k, dims) for k in ("arm", "spigot", "hole", "seat_D"))
    mounted_least = arm[0] - spig[2]
    r = (seat[2] - HEAD_D) / 2 + FLUSH                                                           # deepest head
    return dict(mounted_distance_plus_r_at_least_mm=round(mounted_least, 2), limit_mm=4.5, spare_mm=round(mounted_least - 4.5, 2),
                longest_screw_deepest_head=dict(gap_at_the_blind_end=round(long + LEN_TOL - (hole[0] - OFF - LEAD), 2), allowed=round(4.5 - r, 2)))


if __name__ == "__main__":
    deep = dict(DIM, bore=(1.9, 0.1, 0.0))
    std = dict(DIM, bore=(2.4, 0.1, 0.1))
    look = dict(DIM, seat_D=(12.8, 0.1, 0.1), spigot=(5.8, 0.05, 0.0), bore=(2.3, 0.1, 0.1), hole=(9.0, 0.05, 0.05))
    out = dict(label="computed by hand; strengths assumed", chosen=stack(DIM, 10.0), bore_at_its_maximum_1_9=stack(deep, 10.0),
               bore_2_4_clears_any_standard_screw_not_chosen=stack(std, 10.0), KNOB_LOOK_M6x12=stack(look, 12.0), hand_check=hand_check(DIM, 10.0),
               same_with_118_deg_drill_point=dict(floor_of_full_diameter_z=round(23.5 - 1.0 - 2.5 / math.tan(math.radians(59)), 2), note="tip 1.0 under the top; the full thread then ends 2.2 lower, at z 18.8: short of the longest screw's end"))
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=0, ensure_ascii=False))
