"""HANDLE-WORRIES: the few numbers behind README.md, read from HANDLE-DESIGN-5's own shapes -> numbers.json

Needs docs/handles/fold (option5, option2, interface.py) of branch run2/HANDLE-DESIGN-5 and data/meshes. Until it is merged, unpack that branch and give its folder:
C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/worries/numbers.py [folder of option5]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else str(HERE.parent / "option5"))
import band as BB  # noqa: E402
import links as L  # noqa: E402
import loads  # noqa: E402
from links import A0, B0, A, B, D, I, O2, R, Point, unit  # noqa: E402

o = {}

# 1. least closing torque of the springs over the last stretch, N m, friction 0.08 / 0.15 / 0.3 (bow's weight against it: 0.31 worst position, 0.11 held level; catalogue)
run0 = BB.E.run
for name, f0, f1 in (("both springs 17/25 N", 17.0, 25.0), ("one spring gone", 8.5, 12.5), ("springs half as strong again", 25.0, 37.0)):
    keep = {}
    BB.F0, BB.F1 = f0, f1
    BB.E.run = lambda n, e, xs, keep=keep: keep.update(run0(n, e, xs=xs)) or keep
    BB.band()
    o[name] = {e: {"closing_Nm": [round(float(q["sum"][f"close{m}"]), 2) for m in (0.08, 0.15, 0.3)], "band_mm": q["sum"]["C"]} for e, q in keep.items()}
BB.E.run = run0

# 2. how much of the short link's two pins the long links cover, down .. folded
cover = lambda c, s: Point(*c).buffer(4, 64)
o["pin_covered_by_long_links"] = {"way": [round(float(s), 2) for s in L.STEPS[::16]]}
for n, f in (("A0", lambda s: A0), ("A", lambda s: L.pt_on_bow(A, s))):
    o["pin_covered_by_long_links"][n] = [round(cover(f(s), s).intersection(L.long_at(L.long_link(), s)).area / cover(f(s), s).area, 2) for s in L.STEPS[::16]]

# 3. folded: movement of the key's flank (mm) for 0.03 mm of error in each size; the key's wedge can take up its spare travel only
kr = loads.key_r()
Af, th = L.pose(1)[0], L.pose(1)[1]
size = {"A0-A": np.linalg.norm(A - A0), "B0-B": np.linalg.norm(B - B0), "A-B": np.linalg.norm(B - A)}


def rel(la, lb, ab, da, db, seat):
    A1 = A0 + da + R(seat / np.mean(D["seat"])) @ unit(Af - A0) * la
    b = lambda t: A1 + R(t) @ unit(B - A) * ab
    lo, hi = th - 0.12, th + 0.12
    g = lambda t: np.linalg.norm(b(t) - B0 - db) - lb
    assert g(lo) * g(hi) < 0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if g(lo) * g(m) > 0 else (lo, m)
    return math.atan2(*(b(lo) - B0 - db)[::-1]) - lo


z, e = np.zeros(2), 0.03
n0 = [size["A0-A"], size["B0-B"], size["A-B"], z, z, 0.0]
steps = {"A0-A": (0, e), "B0-B": (1, e), "A-B": (2, e), "A0 x": (3, np.array([e, 0])), "A0 z": (3, np.array([0, e])), "B0 x": (4, np.array([e, 0])), "B0 z": (4, np.array([0, e])), "seat": (5, e)}
fl = {}
for k, (i, d) in steps.items():
    q = list(n0)
    q[i] = q[i] + d
    fl[k] = round(((rel(*q) - rel(*n0) + math.pi) % (2 * math.pi) - math.pi) * kr, 3)
o["folded_flank_mm_per_0.03_mm"] = {**fl, "root_of_squares": round(math.sqrt(sum(v * v for v in fl.values())), 3)}

# how far the key can sink further, and the error of its face that takes up (the lowered notch; the folded one is its mirror image)
for t in np.arange(0.0, 1.0, 0.1):
    cam, sink = L.affinity.rotate(L.long_link(), -t, origin=tuple(B)), 0.0
    for m in np.arange(0.05, 3.2, 0.05):
        if L.affinity.translate(L.key_end(), *(-L.U * m)).intersection(cam).area > 4e-3:
            break
        sink = m
    o.setdefault("flank_error_mm_to_key_sink_mm", {})[round(math.radians(t) * kr, 3)] = round(float(sink), 2)

# 4. thumb pad: how far from home it stands when the lock is in its bad band; how far it stands out
pad = lambda v: round(math.radians(abs(L.lever_turn(v))) * D["lever_arm"], 1)
o["pad"] = {"mm_from_home_at_key_mm_out": {v: pad(v) for v in (4.68, 5.03, 5.52, 5.77, 7.0)}, "proud_of_the_grip_mm": round(D["pad_y"] - float(O2.grip_at(60)[2]), 1), "proud_of_the_long_link_mm": round(D["pad_y"] - D["long_out"], 1)}

# 5. room round the clamp screws in the core for a 10 mm spacer
way = L.unary_union([L.affinity.translate(L.unary_union([L.rod(), L.key_mid()]), *(L.U * d)) for d in np.linspace(0, D["travel"], 15)] + [L.crank_window()])
o["clamp_screw_centre_to_moving_parts_mm"] = [round(Point(*c).distance(way), 1) for c in L.screw_at()]
o["gap_between_bones_mm"], o["core_mm"] = 2 * D["plate_in"], 2 * D["core_half"]

# 6. cam in the zone of a large hand
hz = I.hand_zone()
q = hz.intersection(L.long_link())
o["cam_in_large_hand"] = {"area_mm2": round(q.area, 1), "deepest_mm": round(max(hz.exterior.distance(Point(*p)) for p in q.exterior.coords), 1)}

# 7. hand calculations, inputs assumed unless named
mc = 0.06                                                         # change of the wood's moisture over the year, 6 points (assumed)
o["core_swelling_mm"] = {k: round(100 * mc * c * o["core_mm"], 2) for k, c in (("across the rings", 0.048 / 28), ("along the rings", 0.099 / 28))}      # sugar maple shrinks 4.8 / 9.9 % green to dry
slide = 2 * 5000 * math.radians(L.REL) * (D["cam_out"] + D["horn_back"])
o["key_wear"] = {"slides_m": round(slide / 1e3), "mm_off_the_tip": {n: round(k * 25.0 * slide / 1750 / 20, 3) for n, k in (("greased, k 1e-5", 1e-5), ("dry, k 1e-3", 1e-3))}}      # Archard, 25 N, hardness 1750 MPa, 20 mm2 worn
o["drop_1_m_kN"] = [round(math.sqrt(2 * 400 / give * 19.5e3) / 1e3, 1) for give in (3.0, 0.8)]      # 19.5 N of bow; the handle gives 3 .. 0.8 mm at 400 N
o["shot_on_key_N"] = round((8.2 + 4.3 + 1.6) * 1e-3 * 3 * 204, 1)      # key, lever and its pin, as if all pulled the same way; 3 x 204 m/s2 from the card

o["kick_on_handle_N"] = round(0.406 * 3 * 204)
o["pin_hole_pressure_cocking_MPa"] = round(1202 / 2 / (8 * 5), 1)

(HERE / "numbers.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=1))
