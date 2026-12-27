"""HANDLE-EASY-MILL: the small sums behind the shapes that were not picked (hand calc.; forces from option6/loads.py on the raised handle) -> options.json
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/options.py"""
import json
import math
from pathlib import Path

import numpy as np

import solve as W                                                  # paths, the longer grip's toe
from grip_a import L

Q, E = W.G.Q, W.E
SY, E_AL, E_ST = 460.0, 71700.0, 210000.0
nn = lambda v: float(np.linalg.norm(v))
T = Q.table()
knock = {k: r for k, r in T.items() if k.startswith("knock")}
most = lambda f: max(f(r) for r in knock.values())


def line_contact(q, R, steel):
    """cylinder R on a flat of 7075: (peak pressure MPa, u of the metal under the skin: 0.56 of it as von Mises)"""
    Es = 1 / ((1 - 0.33 ** 2) / E_AL + ((1 - 0.3 ** 2) / E_ST if steel else (1 - 0.33 ** 2) / E_AL))
    p = math.sqrt(q * Es / (math.pi * R))
    return round(p), round(0.56 * p / SY, 2)


def grip_end_per_mm():
    """mm at the grip's end for 1 mm that pin A0 slips against pin B0, folded: handle and long links are one body turning about B0, held by the short link"""
    a, end = L.pt_on_bow(L.A, 1), L.pt_on_bow(Q.END, 1)
    ua = L.unit(L.A0 - a)
    return nn(end - L.B0) / abs(L.cr(a - L.B0, ua))


def main():
    hook, lock = most(lambda r: r["tongue"]) / 2, most(lambda r: abs(r["key"])) / 2
    foot = max(abs(Q.foot(r)) for r in knock.values()) * 1e3
    ear = max(max(nn(r["A0"]), nn(r["B0"])) for r in knock.values()) / 2
    k = grip_end_per_mm()
    o = {"forces_N_per_side": {"second bar on the tongue": round(hook), "first bar in the folded lock": round(lock), "one ear at a pin": round(ear)}, "foot_moment_Nm": round(foot / 1e3, 1), "grip_end_mm_per_mm_of_slip_between_the_pins": round(k, 1)}
    # key, bars as dowels through a flat rod: round bars press on a line of the bones' slots (5 thick, less the R1 edge round)
    o["key_dowels"] = {"second bar 5 mm dowel on the slot's flat, p MPa and u": line_contact(hook / 4.0, 2.5, True), "first bar 6 mm dowel": line_contact(lock / 4.0, 3.0, True)}
    # key as two halves joined in the middle plane: the second bar bends most exactly there
    m = hook * (5.9 - 2.0)
    o["key_two_halves"] = {"bending_at_the_joint_Nmm": round(m), "pull_in_a_screw_over_the_bar's_height_N": round(m / 2.8), "note": "bar 5.6 high; a screw in its middle has 2.8 to the edge", "M3_8.8_proof_N": 2920}
    # bow piece, ears as 5 mm plates, two screws each from the front through the plate into the ear's edge, 17 apart
    pull = foot / 2 / 17.0 + ear / 2
    o["ears_as_plates"] = {"pull_per_screw_N": round(pull), "M4_8.8_preload_about_N": 4000, "wall_beside_an_M4_thread_mm": 0.5, "M3_proof_N": 2920,
                           "grip_end_moves_for_0.02_fit_mm": round(0.02 * k, 2), "grip_end_moves_if_it_slips_0.1_mm": round(0.1 * k, 1)}
    o["seat_as_a_round_nose_R8 (slot square to the bow)"] = line_contact(most(lambda r: r["stop"] if r["mode"] == "seat" else 0) / 7.0, 8.0, False)
    (Path(__file__).resolve().parent / "options.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
