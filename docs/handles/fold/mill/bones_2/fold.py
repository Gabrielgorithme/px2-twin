"""The whole fold again with the two changed bones (grip_a/swing.py's own test: 47 positions, exact meshes, his bow's parts) -> fold.json, old beside new.
The change is cut into grip_a's final meshes with the same outlines as the solver's solids (solids.py)."""
import json
from pathlib import Path

import numpy as np

import newshape as Q
import swing as W
from grip_a import D, L

HERE = Path(__file__).resolve().parent


if __name__ == "__main__":
    N = W.load()
    was = {n: N[n].volume() for n in ("bone left", "bone right")}
    for n, s in (("bone left", 1), ("bone right", -1)):
        N[n] = Q.pocket(N[n], s)
        print(n, "mm3", round(was[n]), "->", round(N[n].volume()), "genus", N[n].genus(), "parts", len(N[n].decompose()), flush=True)
    T, worst = D["travel"], {}
    poses = [(0, 0), (1, 0), (0, 0.6), (1, T / 2), (0, T), (1, T)] + [(float(s), min(T, max(L.lift(float(s)), T if s < 0.13 else 0) + 0.05)) for s in np.r_[0.004, np.linspace(0, 1, 41)[1:-1], 0.996]]
    for s, d in poses:
        for k, v in W.clashes(N, s, d).items():
            if v > worst.get(k, [0])[0]:
                worst[k] = [v, round(s, 3), round(d, 2)]
    E, hulls = W.his_bow()
    bones = {n: N[n] for n in was}
    bad, gap = W.against_bow(bones, E, [(0, 0.0), (0.0025, T), *poses])
    old = json.loads((HERE.parents[1] / "grip_a/check.json").read_text(encoding="utf-8"))
    o = {"label": "simulated, exact meshes", "positions": len(poses), "moving_overlaps_worst_mm3_at_way_at_pull": worst, "same_test_as_drawn": old["overlaps_moving_worst_mm3_at_way_at_pull"],
         "bones_against_his_bow_overlaps_mm3": bad, "bones_least_gaps_mm_at_way": gap, "as_drawn": {k: v for k, v in old["his_bow_least_gaps_mm_at_way"].items() if k.startswith("bone")},
         "overlaps_when_the_handle_sits_off_mm": {str(q): W.touches_when_off(bones, E, q) for q in (0.25, 0.45)}, "bone_mm3": {n: [round(was[n]), round(N[n].volume())] for n in was}}
    (HERE / "fold.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1))
