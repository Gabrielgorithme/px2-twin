"""BODY-PINS hand calculations: rear pin on the nitrided stock pin, clips against the sideways push, slot in the safety bolt's sleeve, a staked edge.
    python docs/cad/BODY-PINS/hand.py -> hand.json"""
import math
from geo import dump

out = {"label": "hand calculation; strengths assumed unless a source is named"}
SIDE = 0.3 * 644.2                                                    # N: friction of the mid arm's eye on the rear pin at the rear stop, all of it sideways (upper bound)
CORE = 0.85 * 1300                                                    # MPa: yield taken as 0.85 of the core strength the shop promises at least (Scholz SM 1010)
out["rear pin"] = {"yield_assumed_MPa": round(CORE), "600 N string, worst (TRIG-22)": round(397 / CORE, 2), "rear stop 120 N at the grip, drawn lever / frozen lever": [round(428 / CORE, 2), round(603 / CORE, 2)]}
for n, d, g, t, od in (("front clip", 3.0, 2.3, .6, 6.3), ("rear clip", 5.0, 4.0, .7, 9.3)):
    grip = .6 * math.pi * (d + g) / 2                                 # three prongs, about 60 % of the way round
    arm = (d / 2 + od / 2) / 2 - (g / 2 + d / 2) / 2                  # pad pushes at the clip's mid width, groove shoulder holds
    s = SIDE / grip * arm / (t * t / 6)
    sh = SIDE / (.6 * math.pi * (d * d - g * g) / 4)
    out[n] = {"sideways_N": round(SIDE), "bending_MPa": round(s), "u against 1100 (spring steel, assumed)": round(s / 1100, 2), "groove shoulder pressure MPa": round(sh),
              "u of the shoulder": round(sh / CORE, 2), "at 50 N (GUIDE-PAD's assumed side force)": round(s / 1100 * 50 / SIDE, 2)}
# safety bolt sleeve: tube 4 x 1 tapped M2.5, slot 0.8 x 0.8; turned by hand with a blade
T = 100.0                                                             # N mm, a firm twist on a small driver; M2.5 into threadlocker breaks away at about this
face = T / 3.25 / (0.75 * 0.8)                                        # two flanks at r 1.625 mean, each 0.75 wide (wall outside the M2.5 thread) and 0.8 deep
out["safety slot"] = {"torque_Nmm": T, "flank_pressure_MPa": round(face), "u against 384 (E235+C yield)": round(face / 384, 2), "left of S0 between slot and chamfer mm": round(2.40 - .8 - .5, 2)}
# staked edge: three small lips, 0.8 wide, 0.15 thick (a rough guess: the scrap test decides)
lip = 3 * .8 * .15 * 460 / math.sqrt(3)
out["staked end"] = {"push_out_N_per_side": round(lip), "asked on a scrap piece N": 50, "u at 50 N": round(50 / lip, 2)}
dump("hand.json", out)
print(out)
