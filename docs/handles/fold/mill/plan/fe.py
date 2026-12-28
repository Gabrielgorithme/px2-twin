"""HANDLE-MILL-PLAN: the handle's solves with ALL final parts together -> fe.json (CalculiX, Winder).
HANDLE-EASY-MILL's solve.py (final key, final bow piece, tongue corner R2.1; loads, contacts, holds of grip_a/fe.py), and in it the final grip halves (bones.py) and the tongue's neck and key slots that give the key 1 mm in reserve (reserve.py).
grip_right_stop, grip_left_stop: the same 200 N with the down stop as it is, the half pressed on a block of the bow body's underside (one-way contact, no friction) instead of a face held in z both ways.
Not in them: the links' set-screw holes (links.py), the walnut, the screws' own threads.
Run: python fe.py [case ...] [--fine] [--mesh]; grip_<side>_stop also takes --third (a third mesh)"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "easy_mill")]
import solve as E  # noqa: E402
import reserve as V  # noqa: E402

V.apply()                                                          # longer key slots, the tongue's neck 0.5 farther forward

G, F, fe = E.G, E.F, E.fe
WORK = HERE.parents[4] / "scratch/mill_plan"
G.bone_file = lambda: WORK / f"up_bone_{G.SIDE['left']}.brep"
G.W = F.W = WORK / "fe"
G.W.mkdir(parents=True, exist_ok=True)
POCKET = [{"at": [-291.3 + 8 * k * 0.993, 6.0, -28.1 + 8 * k * 0.118], "r": 2.5, "h": 0.5} for k in (0.5, 1, 1.5)]      # along the side plates' pocket's round, over the opening's rear end (bones_2)
ALL = ("tongue_down", "grip_right", "grip_left", "side_down", "side_down_right", "side_folded", "arm_folded", "lock_folded")


def stop_case(side, z):
    """grip_case with the bow body's middle as a real block: its flat underside at the stop runs from x -315.76 forward and out to |y| 7.4 (up_middle.brep). The half's face ends in a round there, x -292.89 to -291.27"""
    def make():
        c = G.grip_case(side, 1.0)
        top = G.L.TOP_Z
        c["geometry"] = G.step(f"stop_{side}", lambda: G.bone_part() + [(3, G.S.occ.addBox(-315.76, 0.0, top, 35.76, 7.4, 10.0))], 2)
        c["material"] = ["7075-T6"] * 2
        for q in c["fix"][:2]:
            q["on"]["body"] = 0
        c["fix"][2] = fe.fix({**fe.plane("z", top + 10.0), "body": 1}, "xyz")
        c["contacts"] = [fe.contact({**fe.box([-316.5, 4.0, top - 0.27], [-291.3, 7.8, top + 0.02], centroid=True), "body": 0}, {**fe.plane("z", top), "body": 1}, mu=0.0, k=F.KC)]
        c["refine"] = c["refine"] + [{"at": [-292.6, y, top - 0.1], "r": 1.6, "h": 0.35 * max(z, 0.6)} for y in (4.6, 5.8, 7.0)] + [{"at": [-292.9, 6.9, top], "r": 0.8, "h": 0.35 * z}] * (z < 0.6) + [{"at": [x, 5.8, top], "r": 2.5, "h": 0.9} for x in (-296.0, -300.0, -305.0, -310.0, -315.0)]
        return c
    return G.on(side, make)


CASES = {n: E.CASES[n] if n in ("tongue_down", "lock_folded") else G.CASES[n] for n in ALL}
CASES |= {f"grip_{q}_stop": lambda z, q=q: stop_case(q, z) for q in ("right", "left")}


def main():
    f, third = HERE / "fe.json", "--third" in sys.argv
    fine = third or "--fine" in sys.argv
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or ALL:
        heavy = n.startswith(("lock", "arm", "tongue"))
        F.declare(*(((3300.0, 9.0) if fine else (1500.0, 6.5)) if heavy else (280.0, 5.0)))
        try:
            c = CASES[n](0.36 if third else 0.6 if fine and n.endswith("_stop") else G.FINE if fine and not n.startswith("grip") else 1.0) | {"high_order_optimize": 0, "straighten_bad": True}
            c["name"] = "plan_" + n
            if n != "lock_folded":
                c["refine"] = c.get("refine", []) + POCKET
            if n == "tongue_down":                                 # over Winder's cap: the grip far below the lock coarser, the judged spots as they were
                c["refine"] = [q | {"h": 1.6 * q["h"]} if q["at"][2] < -60 else q for q in c["refine"]]
            if n == "tongue_down" and fine:                        # the same for the second mesh
                c["h"] *= 1.1
            if n in ("grip_right", "grip_left") and fine:                      # the first mesh's peak, on the R1.0 round of the pocket's floor beside the first key slot, had 1.1 mm elements
                c["refine"] = c["refine"] + [{"at": [x, 6.9, z], "r": 2.0, "h": 0.35} for x, z in ((-292.6, -21.3), (-292.0, -24.0))]
            if n == "arm_folded":                                  # as grip_a's lock_case: the link's three small flats held sideways need whole faces
                c["refine"] = c["refine"] + [{"at": np.mean(q["box"], 0).tolist(), "r": 2.5, "h": 1.5} for q in c["fix"][1]["on"]]
            if "--mesh" in sys.argv:
                from tools.fe import mesh
                from tools.fe.case import normalise
                q = normalise(c)
                print(n, "nodes", len(mesh.build_mesh(q, q["h"], q["refine"])[0].nodes), flush=True)
                continue
            r = fe.solve(c, timeout_s=7200.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = n + ("_third" if third else "_fine" * fine)
        out[k] = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()},
                  "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": F.peaks(r, G.PART[n.split("_")[0]])}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(out[k]), flush=True)


if __name__ == "__main__":
    main()
