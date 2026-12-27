"""HANDLE-MILL-BONES-1: hours at the machine, today's plan (grip_a/DESIGN.md part 5) against this one -> hours.json
Volumes and areas: from the height maps of reach.py (simulated). Removal rates: his own cuts (0.2 wide at 2000 mm/min; slots 0.7 deep at 1000), at the depths MILL-REACH calls comfortable (REACH.md, provisional 12-27 16:56), times EFF for lead-ins and corners (assumed).
Minutes for clamping, zeroing, gluing, cutter changes: assumed, the same values in both plans. CAM work is left out in both."""
import json

import numpy as np

import geo as K
from geo import G, HERE, IN, RAW
from reach import CH_GRIP, CH_NECK, SKIM_FEED, THROUGH, TOP

EFF = 0.6
SIDE, DEEP, SLOT = 0.2 * 10 * 2.0, 0.2 * 5 * 2.0, 0.7 * 4 * 1.0    # cm3/min: open areas up to 10 deep; 10 to 15 deep; the channel round the parts, full width
WOOD = 12.0                                                        # cm3/min in walnut: 3000 mm/min, 4 deep, 1.0 wide (assumed)
FINISH, PASS = 2000.0, 0.25                                        # ball 4 finishing: mm/min (his), spacing: 0.004 mm high ridges
MIN = {"clamp and zero, first side (tape, glue, probe)": 25, "turn over on two pins, probe": 25, "probe the opened pin holes, correct": 10, "wood boards beside the plate: tape, glue, second zero": 12, "a set-up on a fixture plate or in the vice, probe": 20,
       "a wood board: tape, glue, zero": 15, "cutter change": 3, "glue walnut in, clamp, mask": 20, "come back after the glue, take the weights off": 5, "take off, clean": 10, "try pins and key, measure, before taking off": 8, "tap three M5 by hand": 10,
       "fixture plate: saw, face, drill, tap, dowels": 60, "test cut on tape": 15, "bone on edge for the slot under the lip, zero, T-cutter": 25}
# cutter loads, probe left out where a set-up's minutes hold it
LOADS = {"new": {"insides up: flat, corner 0.5, flat, 3 mm, ball 2": 5, "outsides: flat, probe, corner 0.5, 3 mm, ball 4": 5, "after the glue: flat, ball 4, flat, ball 2, flat": 5},
         "old, each half": {"inside: flat, corner 0.5, 3 mm, ball 2": 4, "outside: flat, corner 0.5, 3 mm, ball 4": 4, "after the glue: flat, ball 4, ball 2, flat": 4}, "old, once": {"fixture plate: flat, drill, tap drill": 3, "wood boards": 2}}


def main():
    m = np.load(K.WORK / "maps_new.npz")
    H1, H2, H3, part, both, fill, chan, neck = (m[k] for k in ("H1", "H2", "H3", "part", "both", "fill", "chan", "neck"))
    a = G * G / 1e3
    v = {"skim": K.SKIM * part.size * a}
    bottom = np.where(part, H2, np.where(chan, np.where(neck, CH_NECK - IN, CH_GRIP - IN), THROUGH - IN))      # what is left to cut from above ends here
    todo = (TOP - bottom).clip(0) * (fill | chan)
    inn = {"in": (TOP - H1) * (fill | chan), "out": todo}
    v["inside: channel"], v["inside: pockets"] = (float((inn["in"] * w).sum() * a) for w in (chan, fill))
    hi = np.minimum(todo, 10.0)
    v["outside: channel"], v["outside: over the parts, upper 10 mm"], v["outside: over the parts, deeper"] = float((todo * chan).sum() * a), float((hi * fill).sum() * a), float(((todo - hi) * fill).sum() * a)
    gy, gx = np.gradient(H3, G)
    s = np.sqrt(1 + gx ** 2 + gy ** 2)
    loft = both & (H3 > 5.3) & (s < 4)
    area = float((s[loft]).sum() * G * G)
    edge = float(np.sum(fill ^ np.roll(fill, 1, 0)) + np.sum(fill ^ np.roll(fill, 1, 1))) * G * 0.79      # length of the outlines (grid length x pi/4)
    wood = both & (H3 > H2 + 0.3)
    v["walnut over the finished shape"] = float((18.0 - H3[wood]).clip(0).sum() * a)
    chn, opn = (v["inside: channel"] + v["outside: channel"]) / SLOT, (v["inside: pockets"] + v["outside: over the parts, upper 10 mm"]) / SIDE + v["outside: over the parts, deeper"] / DEEP
    t = {"skim of the inside, two passes": 2 * part.size * G * G / 3.0 / SKIM_FEED / EFF, "channel round the parts": chn / EFF, "roughing": opn / EFF, "walls and floors, inside": edge * 3 / 1000 / EFF + 6, "walls, floors, pockets, outside": edge * 5 / 1000 / EFF + 14,
         "walnut roughing": v["walnut over the finished shape"] / WOOD / EFF, "ball 4 over metal and walnut": area / PASS / FINISH / EFF, "edges down to the bed, 0.2 steps": edge * 23 / 1500 / EFF, "border line and knurl, ball 2": 2 * float(wood.sum() * G * G) / 4.4 / 1000 / EFF + 4}
    blanks = 14.0                                                  # four blanks and the middle wood, two boards
    cutting = sum(t.values()) + blanks
    c = MIN
    n = {k: sum(q.values()) for k, q in LOADS.items()}
    f, off, glue = c["a set-up on a fixture plate or in the vice, probe"], c["take off, clean"] + c["try pins and key, measure, before taking off"], c["glue walnut in, clamp, mask"] + c["come back after the glue, take the weights off"]
    new = {"clamping and handwork": c["test cut on tape"] + c["clamp and zero, first side (tape, glue, probe)"] + c["wood boards beside the plate: tape, glue, second zero"] + c["turn over on two pins, probe"] + c["probe the opened pin holes, correct"] + glue + 2 * off + c["tap three M5 by hand"], "cutter changes": n["new"] * c["cutter change"]}
    boards = 2 * (c["a wood board: tape, glue, zero"] + c["take off, clean"])
    once = c["fixture plate: saw, face, drill, tap, dowels"] + c["take off, clean"] + boards + c["tap three M5 by hand"]
    old = {"clamping and handwork": 6 * (f + off) + once + 2 * glue, "cutter changes": (2 * n["old, each half"] + n["old, once"]) * c["cutter change"]}
    pair = {"clamping and handwork": 3 * (f + 5 + off) + once + glue, "cutter changes": (n["old, each half"] + n["old, once"]) * c["cutter change"]}
    edgew = {"slot under the lip, not in that plan": 2 * (c["bone on edge for the slot under the lip, zero, T-cutter"] + c["take off, clean"] + 5)}
    o = {"volumes_cm3": {k: round(q, 1) for k, q in v.items()}, "outside_to_finish_cm2": round(area / 100, 1), "outline_length_mm": round(edge), "cutting_min": {k: round(q, 1) for k, q in t.items()} | {"wood blanks": blanks},
         "assumed_min": MIN, "cutter_loads": LOADS, "cut_min_both_plans": round(cutting),
         "new": new | {"set-ups": 2, "hours at the machine": round((cutting + sum(new.values())) / 60, 1), "hours of hands": round(sum(new.values()) / 60, 1)},
         "old": old | {"set-ups": 9, "hours at the machine": round((cutting + sum(old.values())) / 60, 1), "hours of hands": round(sum(old.values()) / 60, 1)},
         "old, both halves side by side in every set-up": pair | {"set-ups": 6, "hours at the machine": round((cutting + sum(pair.values())) / 60, 1), "hours of hands": round(sum(pair.values()) / 60, 1)},
         "old with the slot it can't reach": edgew | {"set-ups": 11, "hours at the machine": round((cutting + sum(old.values()) + sum(edgew.values())) / 60, 1), "hours of hands": round((sum(old.values()) + sum(edgew.values())) / 60, 1)}}
    (HERE / "hours.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
