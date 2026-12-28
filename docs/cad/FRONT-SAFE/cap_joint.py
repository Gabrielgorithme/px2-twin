"""FRONT-SAFE: the axle cap's screws against their limits, today (M3 x 8) and new (M4 x 10): pull, bending and twist from ONE joint, the solved one.

Screw stresses: docs/dryfire/cap_screws/joint.json (cap, clamp, axle and screws in contact, tightened first, then loaded; simulated). Here only the clamp from a torque,
the thread in the clamp and the swing for fatigue are worked out by hand. It replaces _archive/cap_joint_stiff_cap.py, which took the highest pull from one
face stiffness and the bending from another and so read too low (12.9 at u 0.78; with bending 1.00).
    python docs/cad/FRONT-SAFE/cap_joint.py      -> cap_joint.json
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FE = HERE.parents[1] / "dryfire/cap_screws/joint.json"
# d, pitch, stress area, pitch diameter, tapped hole, clearance hole, torque N m, thread in the clamp mm (head seated: M3 head 0.05 under the face, 8 long, cap 6.0; M4 10 long, cap 6.5)
M = {"M3": dict(d=3.0, p=0.5, As=5.03, d2=2.675, drill=2.5, torque=1.2, Le=2.05), "M4": dict(d=4.0, p=0.7, As=8.78, d2=3.545, drill=3.3, torque=2.8, Le=3.5)}
CLASS = {"8.8": 640, "10.9": 940, "12.9": 1100}                                     # ISO 898-1 yield, MPa


def clamp_of(s, mu):
    """countersunk M3: 90 degree seat 5.5 on 3.1; M4: flat seat 7.0 on 4.3"""
    seat = (5.5 + 3.1) / 4 * math.sqrt(2) if s["d"] == 3 else (7.0 + 4.3) / 4
    return 1000 * s["torque"] / (0.16 * s["p"] + 0.58 * s["d2"] * mu + seat * mu)


def thread(s, Le=None):
    """inner thread in 7075 (460 MPa, shear 0.577), ISO/VDI 2230 shear area at the screw's outer edge, one pitch lost: N at which it yields"""
    Le = Le or s["Le"]
    return 0.577 * 460 * math.pi * s["d"] * (Le - s["p"]) / s["p"] * (s["p"] / 2 + (s["d"] - s["d2"]) * math.tan(math.radians(30)))


def main():
    R = json.loads(FE.read_text(encoding="utf-8"))
    out = {"label": "screw stresses simulated, bending counted in full at the screw's skin; torque to clamp and thread by hand; friction assumed 0.10 to 0.20",
           "sizes": {k: {"torque_Nm": s["torque"], "clamp_N": {str(m): round(clamp_of(s, m)) for m in (0.10, 0.20)}, "thread_mm": s["Le"], "thread_yields_at_N": round(thread(s))} for k, s in M.items()}, "rows": []}
    for name, r in R.items():
        s = M["M4" if r["shape"]["rs"] > 1.5 else "M3"]
        k = max(("inner", "outer"), key=lambda i: r["load"][i]["vm_MPa"])
        q, t = r["load"][k], r["tightened"][k]
        Le = r["shape"]["seat"] + r["shape"]["L"] - r["shape"].get("thick", 6.0)
        pull = max(r["load"][i]["pull_N"] for i in ("inner", "outer"))
        row = dict(case=name, shape=name.split(":")[0], clamp=r["clamp"], axle_N=r["axle_N"], friction=r["friction"], nodes=r["nodes"], tightened_N=t["pull_N"], pull_N=pull, bend_MPa=q["bend_MPa"],
                   without_bending_MPa=q["vm_pull_MPa"], with_bending_MPa=q["vm_MPa"], u={c: round(q["vm_MPa"] / v, 2) for c, v in CLASS.items()}, thread_mm=round(Le, 2), u_thread=round(pull / thread(s, Le), 2))
        if r["axle_N"] < 3000:                                                      # shot: half the change of the skin stress, VDI 2230, rolled thread, 25 000 swings
            lim = 0.85 * (150 / s["d"] + 45) * (2e6 / 25000) ** (1 / 3)
            row["u_fatigue_25000"] = round(((q["pull_MPa"] + q["bend_MPa"]) - (t["pull_MPa"] - t["bend_MPa"])) / 2 / lim, 2)
        out["rows"].append(row)
        print(row)
    (HERE / "cap_joint.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out["sizes"])


if __name__ == "__main__":
    main()
