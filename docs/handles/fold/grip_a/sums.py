"""HANDLE-GRIP: the small sums (hand calc.) from the solves -> sums.json: pin forces with the longer grip, cocking 25 000 times scaled from the knock, how far
the grip end moves. Run after fe.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/grip_a/sums.py"""
import json
from pathlib import Path

import numpy as np

import fe as G                                                      # sets the new outline and the toe as the grip's end
import loads as Q
from tools import fe

HERE = Path(__file__).resolve().parent
FAT = 338.0
nn = lambda v: float(np.linalg.norm(v))


def main():
    r, r6 = (json.loads(p.read_text(encoding="utf-8")) for p in (HERE / "fe.json", HERE.parent / "option6" / "fe.json"))
    T, o = Q.table(), {}
    f = {"tongue": lambda q: q["tongue"], "stop_or_seat": lambda q: q["stop"], "key": lambda q: abs(q["key"]), "A": lambda q: nn(q["A"]), "A0": lambda q: nn(q["A0"]), "B0": lambda q: nn(q["B0"]), "foot_moment_Nm": lambda q: abs(Q.foot(q))}
    top = lambda g, k: max(((round(f[k](q), 1), c) for c, q in T.items() if c.startswith(g)), key=lambda t: t[0])
    o["largest_forces_N"] = {g: {k: top(g, k) for k in f} for g in ("knock down", "knock folded", "cocking", "jammed")}
    peak = lambda d, c, p: d[c]["parts"][p]["MPa_at_x_y_z"][0][0]
    c = {}                                                          # each part's worst knock, by the ratio of the force that loads it
    for p, case, k in (("bone", "arm_folded", "A"), ("long link", "arm_folded", "B0"), ("bow piece", "bow_folded_turn", "foot_moment_Nm")):
        s = peak(r, case, p) * top("cocking", k)[0] / top("knock folded", k)[0]
        c[p + ", hinge"] = {"MPa": round(s), "u": round(s / FAT, 2)}
    s = peak(r, "grip_left", "bone") * 60.0 / 200.0                 # 120 N of hand force, all of it at the toe (it is spread over the grip: careful side), half a bone each
    c["bone, bent as a grip"] = {"MPa": round(s), "u": round(s / FAT, 2)}
    o["cocking_25000"] = c
    d = lambda n: fe.load(r[n]["key"]).fields()
    o["grip_end_moves_mm_at_400_N"] = {"new left": r["grip_left"]["max_disp_mm"], "new right": r["grip_right"]["max_disp_mm"], "today (option 6) left": r["grip_today"]["max_disp_mm"]}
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
