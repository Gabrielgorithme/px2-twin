"""HANDLE-DESIGN-4: hand sums for the parts not solved in fe_check.py -> sums.json. Stress factor 2.5 at notches and roots.
Knock 400 N at the grip end (assumed, no yield); cocking 23.6 N m (120 N on the lever plus the bow's weight, 25 000 times); lever stuck 33.1."""
import json
import math

import numpy as np

import shapes as S
from shapes import I, M, P

ARM = float(np.linalg.norm(np.array(I.g(S.U_END, 20)) - P)) / 1000
KNOCK, COCK, STUCK = 400 * ARM, 23.6, 33.1
SY, FAT, BEAR = 460.0, 338.0, 250.0
rn = (S.TIP + 1.4 + S.R_HUB) / 2
rows = []


def row(part, load, mpa_per_Nm, a=SY, f=FAT, T=KNOCK):
    k, c = mpa_per_Nm * T, mpa_per_Nm * COCK
    rows.append({"part": part, "load": load, "knock_MPa": round(k), "cocking_MPa": round(c), "stuck_MPa": round(mpa_per_Nm * STUCK),
                 "u": round(max(k / a, c / f), 2), "label": "hand calc."})


F = 1000 / rn                                               # N at the nose per N m
h = 2 * (S.HALF_TIP + S.K * (S.ROOT - S.TIP))
rear = S.TIGHT - 5
R1 = F * (rear - rn) / (rear - 24.0)
row("bolt where it enters the grooves", f"{F * KNOCK:.0f} N on the nose", 2.5 * F * (S.ROOT - rn) / (2 * S.HUB_Y * h * h / 6))
row("groove walls, bearing", f"{R1 * KNOCK:.0f} N on both plates, front 9 mm", R1 / (2 * 9 * (S.RIB_Y - 1.1 - S.PLATE_IN)), BEAR, BEAR)
row("slope of the notch, bearing", f"{F * KNOCK:.0f} N", F / (2 * S.HUB_Y * 3.8), BEAR, BEAR)
row("pivot screw 8 mm (12.9), bending", f"{F * KNOCK + 400:.0f} N", F / 2 * (S.HUB_Y / 4 + .2 + 7 / 4) / (math.pi * 8 ** 3 / 32), 1000, 400)
c = M.face_pt(3.0, M.BASE_T) - P
arm = abs(c[0] * M.N[1] - c[1] * M.N[0])
row("two M5 stop screws, folded and knocked further", f"{KNOCK * 1000 / arm:.0f} N on both", 1000 / arm / 2 / 14.2, 640, 640)
row("flat stop, grip down and knocked forward", f"{KNOCK * 1000 / 32:.0f} N, 32 mm from the pin", 1000 / 32 / (2 * 7 * 8), BEAR, BEAR)
tip = 24.0                                                  # screws to the lower edge of the base
row("three M6 8.8, folded and knocked further", f"plate tips on its lower edge, {tip:.0f} mm", 1000 / tip / 3 / 20.1, 640, 640)
rows.append({"part": "three M6 8.8, lowered and knocked rearward", "u": round(0.31 * KNOCK / 55.4, 2), "label": "hand calc., HANDLE-CONCEPT sizing.json scaled"})
w = math.radians(S.WEDGE)
out = {"knock_Nm": round(KNOCK, 1), "nose_force_N": {"knock": round(F * KNOCK), "cocking": round(F * COCK), "stuck": round(F * STUCK)}, "rows": rows,
       "wedge": {f"friction {m}": {"cocking pushes the bolt out with N": round(F * COCK * math.tan(w)), "friction holds N": round(2 * m * F * COCK)} for m in (.08, .15)},
       "thumb_N": {f"friction {m}": round(S.SPRING[1] * (1 + m)) for m in (.08, .3)}}
(S.HERE / "sums.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
