"""HANDLE-GRIP: the small sums (hand calc.) from the solves -> sums.json: pin forces with the longer grip, cocking 25 000 times scaled from the knock, how far
the grip end moves, the thumb lever that must be lifted, what the three M6 and the two cross M4 carry. Run after fe.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/grip_a/sums.py"""
import json
from pathlib import Path

import numpy as np

import fe as G                                                      # sets the new outline and the toe as the grip's end
import loads as Q
from tools import fe

HERE = Path(__file__).resolve().parent
FAT = 338.0
L, D = G.L, G.D
SPRING = 17.0                                                       # N, both springs together with the key home (assumed, option6/hand.py)
MU_SKIN = 0.6                                                       # thumb on bare aluminium (assumed, high side)


def lever():
    """Can the thumb lever open by itself? Opening = the pad turned up (counter-clockwise in the side view) about its pin, against the springs on the crank."""
    need = SPRING * D["crank"]                                      # N mm; the lever's own friction left out: careful side
    pad = L.pad()
    p = np.array(pad.exterior.coords)[:-1]
    c = np.array(pad.centroid.coords[0])
    ang = lambda v: float(np.degrees(np.arctan2(v[1], v[0])))
    rows = {}
    for q, a, b in zip(p, np.roll(p, 1, 0), np.roll(p, -1, 0)):
        t = L.unit(b - a)
        n = np.array([-t[1], t[0]])
        n = n if n @ (c - q) > 0 else -n                            # a push goes into the metal
        r = q - L.PV
        m0, m1 = L.cr(r, n), max(L.cr(r, n + k * MU_SKIN * t) for k in (1, -1))
        rows[round(ang(n))] = (round(need / m0) if m0 > 0.1 else None, round(need / m1) if m1 > 0.1 else None)
    pick = lambda d: rows[min(rows, key=lambda k: abs((k - d + 180) % 360 - 180))]
    names = {"down on the pad's top": -90, "backwards on its front end": 180, "forwards on its rear end": 0, "up from below (the way to open)": 90}
    o = {"N_that_starts_to_open_without_friction_with_friction_0.6": {k: pick(v) for k, v in names.items()}}
    arm = nn(np.array(L.TAB) - L.PV)
    o["squeeze_sideways_N_whose_friction_could_lift_it"] = round(need / arm / MU_SKIN)
    o["pad_must_then_travel_mm"] = round(float(arm * np.radians(abs(L.lever_turn(D["travel"])))), 1)
    # the 400 N knock shakes the handle: key and lever by their own mass, worst direction for each
    m_key, m_lever, m_all = 8.5e-3, 3.1e-3, json.loads((HERE / "check.json").read_text(encoding="utf-8"))["mass_sum_g"]["new, bow body left out"] / 1e3
    a = Q.KNOCK / m_all                                             # m/s2, as if the bow did not hold the handle: far on the careful side
    cg = nn(np.array(L.lever().centroid.coords[0]) - L.PV)
    o["knock_400_N"] = {"handle_alone_m_s2": round(a), "key_and_lever_push_on_the_springs_N": round(m_key * a + m_lever * a * cg / D["crank"], 1), "springs_N": SPRING,
                        "with_the_whole_bow_of_2_kg_N": round((m_key + m_lever * cg / D["crank"]) * Q.KNOCK / 2.0, 1)}
    o["wedge_holds_itself_above_friction"] = round(float(L.TW), 3)
    return o


def screws(r):
    """the three M6 of the bow piece, from the solves (two outer, the middle one is modelled by half); the two cross M4 are hinge_up/1's sums, checked here by the plain pair"""
    o = {}
    for b in G.BOWS:
        R = r[b]["reactions_N"]
        n = -np.array(L.M.N)
        f = [abs(np.array(R[k])[[0, 2]] @ n) * w for k, w in (("FIX1", 2), ("FIX2", 1))]
        o[b] = {"middle_M6_N": round(f[0]), "each_outer_M6_N": round(f[1]), "u_of_8.8_proof_11600_N": round(max(f) / 11600, 2)}
    return o
nn = lambda v: float(np.linalg.norm(v))


def main():
    r, r6 = (json.loads(p.read_text(encoding="utf-8")) for p in (HERE / "fe.json", HERE.parent / "option6" / "fe.json"))
    T, o = Q.table(), {}
    f = {"tongue": lambda q: q["tongue"], "stop_or_seat": lambda q: q["stop"], "key": lambda q: abs(q["key"]), "A": lambda q: nn(q["A"]), "A0": lambda q: nn(q["A0"]), "B0": lambda q: nn(q["B0"]), "foot_moment_Nm": lambda q: abs(Q.foot(q))}
    top = lambda g, k: max(((round(f[k](q), 1), c) for c, q in T.items() if c.startswith(g)), key=lambda t: t[0])
    o["largest_forces_N"] = {g: {k: top(g, k) for k in f} for g in ("knock down", "knock folded", "cocking", "jammed")}
    peak = lambda d, c, p: d[c]["parts"][p]["MPa_at_x_y_z"][0][0]
    c = {}                                                          # each part's worst knock, by the ratio of the force that loads it
    for p, case, k in (("bone", "arm_folded", "A"), ("long link", "arm_folded", "B0"), ("bow piece", "bow_folded_back", "foot_moment_Nm")):
        s = peak(r, case, p) * top("cocking", k)[0] / top("knock folded", k)[0]
        c[p + ", hinge"] = {"MPa": round(s), "u": round(s / FAT, 2)}
    s = max(peak(r, g, "bone") for g in ("grip_left", "grip_right")) * 60.0 / 200.0                 # 120 N of hand force, all of it at the toe (it is spread over the grip: careful side), half a bone each
    c["bone, bent as a grip"] = {"MPa": round(s), "u": round(s / FAT, 2)}
    o["cocking_25000"] = c
    o["lever"], o["M6_pull_knock"] = lever(), screws(r)
    d = lambda n: fe.load(r[n]["key"]).fields()
    o["grip_end_moves_mm_at_400_N"] = {"new left": r["grip_left"]["max_disp_mm"], "grip A before it was raised, left": json.loads((HERE / "fe_first_height.json").read_text(encoding="utf-8"))["grip_left"]["max_disp_mm"], "new right": r["grip_right"]["max_disp_mm"], "today (option 6) left": json.loads((HERE / "fe_first_height.json").read_text(encoding="utf-8"))["grip_today"]["max_disp_mm"]}
    c2 = np.array(G.L.screw_at()[1])
    for n in ("side_down", "side_folded", "side_down_right"):
        for tag, q in ((n, d(n) if n in r else None), (n + ", option 6", fe.load(r6[n]["key"]).fields() if n in r6 else None)):
            if q is not None:
                X = q["nodes"]
                near = (np.hypot(X[:, 0] - c2[0], X[:, 2] - c2[1]) < 5.0) & (X[:, 1] > 4.0) & (X[:, 1] < 9.3)
                o.setdefault("sideways_150_N_moves_at_screw_2_mm", {})[tag] = round(float(q["disp"][near][:, 1].mean()), 2)
    (HERE / "sums.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))


if __name__ == "__main__":
    main()
