"""SEAR-BUSH: the sear close stop moved with the latched pose (layout L2, the Ø7 bush in the cheek fork).

The Ø7 bush, with its axle moved along the force line toward the release block from B2 (bush_twin designs
l2_v-0.37_c2.0, candidate 1, and l2_v-0.52_c2.8_s-14.0, chosen: the axle at today's hole), latches the sear about 2.0 /
2.8 deg further closed (bush_twin rows: th at the latch). The close stop (design S: the trimmed lobe meeting the Ø3 +
TPU OD 6.5 sleeve at +1.9 deg, TRIG-STOPS session 4) must stay as far past the latch as it is today, so its trim is
swept that much further: TRIG-STOPS' own `trim` (sear_session4.trim) with the sweep end moved from 0.0 to +2.0 / +2.8
deg. In the rib's plane (the spring leg's seat, uncut) only the bare Ø3 dowel is there: its sweep in the sear frame
from the head contact to the new close stop, and to the top of the band (shift + 3.2), must clear the uncut sear.
The sear spring: same stock spring, same scale acceptance (0.71-0.80 kg at 7.0 mm on the 198.6 deg jig, which is the
sear at 0 deg: the jig and the cocking curve are absolute geometry, unchanged); at a latch 2.8 deg further closed the
leg sits 2.8 x 0.785 deg less wound, so the closing torque at the latch is about 14 N mm lower (TRIG-STOPS: 6.35 N mm
of closing per degree of leg).
    python docs/sear_bush/stop_trim.py   -> docs/sear_bush/stop_trim.json      (geometry simulated, 2D)
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trig_stops"))
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import sear_session4 as S4  # noqa: E402
import sear_lobe_scan as SL  # noqa: E402
import sear_seat_scan as Q  # noqa: E402
from shapely.geometry import Point  # noqa: E402

A_HEAD = -33.983                      # head contact (sear_session4.json trim.head_contact_deg)
C_SHIFTS = (2.0, 2.8)                 # close-stop shift = latch-pose shift (bush_twin design c): candidates 1, 2
RATIO, CLOSING_PER_DEG = 0.785, 6.35  # TRIG-STOPS: closing / spring torque at the latch; N mm closing per leg degree


def main():
    out = {"_labels": "geometry simulated (2D, TRIG-STOPS session 4 functions); spring numbers from TRIG-STOPS (assumed data)",
           "close_stop_shifts_deg": list(C_SHIFTS)}
    S4.TRIM_END = 0.0
    out["trim_design_S"] = S4.trim(A_HEAD)
    c = S4.LEAD["c_B"]
    bare = {"design_S_to_+2.0": round(SL.sweep_in_sear_frame(Point(c).buffer(1.5, 64), A_HEAD, 2.0).distance(Q.SV), 3)}
    spring = {}
    for sh in C_SHIFTS:
        S4.TRIM_END = sh
        out[f"trim_shift_{sh:.1f}"] = S4.trim(A_HEAD)
        for tag, a_end in ((f"shift_{sh:.1f}_to_nominal_{2.0 + sh:+.1f}", 2.0 + sh),
                           (f"shift_{sh:.1f}_to_band_top_{3.2 + sh:+.1f}", 3.2 + sh)):
            bare[tag] = round(SL.sweep_in_sear_frame(Point(c).buffer(1.5, 64), A_HEAD, a_end).distance(Q.SV), 3)
        d_leg = sh * RATIO
        spring[f"shift_{sh:.1f}"] = {"leg_less_wound_deg": round(d_leg, 2), "closing_drop_Nmm": round(d_leg * CLOSING_PER_DEG, 1),
                                     "closing_at_latch_Nmm_0.71_0.80kg": [round(38.2 - d_leg * CLOSING_PER_DEG, 1),
                                                                          round(43.1 - d_leg * CLOSING_PER_DEG, 1)]}
    out["bare_dowel_to_uncut_sear_mm"] = bare
    out["spring_at_latch"] = {"design_S_closing_Nmm_0.71_0.80kg": [38.2, 43.1], "by_shift": spring,
                              "trig_hw_design_value_Nmm": 28.1, "trig_hw_at_its_close_stop_Nmm": 18.8,
                              "note": "no rule sets the latch closing torque (TRIG-HW 4.2's rule is the cocking balance "
                                      ">= 1.5 at sear -31..-19 deg, absolute geometry, unchanged with the same spring "
                                      "and scale acceptance)"}
    (HERE / "stop_trim.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
