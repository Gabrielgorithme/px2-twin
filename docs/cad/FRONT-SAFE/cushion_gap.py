"""FRONT-SAFE: how far the cushion screw's tip is from the bent limb, at rest, full draw, 190 gr shot and dry fire.

Limb root: the project's two-support model (px2_twin/sims/draw_force/root.py, crown of his CAD), limb E 37. Bending, shear and compression at the root:
rest from docs/fe/limb_root/loads.json (brace); shot and dry fire from RETAINER-FLAT's histories of the DRYFIRE-SETTLE bow model (every instant's
load solved as if still). Screw: seat on the holder at n 12.5, so the tip is at 12.5 - length (STR-08; same in the CAD solids).
    python docs/cad/FRONT-SAFE/cushion_gap.py      -> cushion_gap.json
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.sims.draw_force.crown import CrownR300e  # noqa: E402
from px2_twin.sims.draw_force.root import RootModel, RootOption  # noqa: E402

HIST = Path("C:/PX2work/scratch/ahead/RETAINER-FLAT")
SEAT, AXIS, TIP_R, FLAT = 12.5, 11.9345, 1.5, 2.0


def states():
    b = json.loads((REPO / "docs/fe/limb_root/loads.json").read_text(encoding="utf-8"))["states"]["brace"]
    m0, m1, s1 = 2 * b["clamp"]["M_Nmm"], 2 * b["root_cut"]["M_Nmm"], b["root_cut"]["s"]
    F = b["clamp"]["F_root_sn"]
    out = {"rest": [(m0 + (m1 - m0) * 22 / s1, 2 * F[1], -2 * F[0])]}
    for k, n in (("shot 190 gr", "shot"), ("dry fire", "dry"), ("dry fire, stiffer cords", "dry340"), ("dry fire, one-piece clamps", "dry_light"), ("shot, one-piece clamps", "shot_light")):
        z = np.load(HIST / f"root_{n}.npz")
        if k == "shot 190 gr":
            out["full draw"] = [tuple(z["static"][:3])]
        i = set(range(0, len(z["t"]), max(1, len(z["t"]) // 60)))
        for q in "MVP":
            i |= {int(np.argmin(z[q])), int(np.argmax(z[q]))}
        out[k] = [(z["M"][j], z["V"][j], z["P"][j]) for j in sorted(i)]
    return out, float(z["ei"])


def main():
    st, ei = states()
    out = {"label": "simulated, assumed cushion stiffness; each instant solved as still", "limb_face_n_at_screw_mm": {}, "gap_mm": {}}
    for tpu in (26.0, 50.0):
        rm = RootModel(RootOption(geometry=CrownR300e(), tpu_E_MPa=tpu), ei, 5.0)
        for k, rows in st.items():
            n, push, bad, lost = [], [], 0, []
            for m, v, p in rows:
                try:
                    o = rm.solve(float(m), float(v), float(p))
                except Exception:
                    bad += 1
                    lost.append((m, v))
                    continue
                s = np.linspace(AXIS - TIP_R, AXIS + TIP_R, 13)
                n.append(float(np.interp(s, rm.s, o["w"]).max()) + 2.5)
                push.append(o["cushion"]["R"] / 2)
            name = f"{k} | cushion {int(tpu)} MPa"
            out["limb_face_n_at_screw_mm"][name] = dict(highest=round(max(n), 3), lowest=round(min(n), 3), solved=len(n), failed=bad, cushion_push_N=round(max(push)))
            if lost:                                        # limb off its post: moments about the rear holder (s -47) give the cushion's push
                R = max((v * 69 + abs(m)) / 58.9 for m, v in lost)
                k_c = max(push) / (max(n) - FLAT)
                out["limb_face_n_at_screw_mm"][name]["unsolved_instants_bound"] = round(FLAT + max(0.0, R) / 2 / k_c, 3)
                n.append(FLAT + max(0.0, R) / 2 / k_c)
            out["gap_mm"][name] = {f"M3x{L}": round(SEAT - L - max(n), 2) for L in (6, 8, 10, 12)}
            print(name, out["limb_face_n_at_screw_mm"][name], out["gap_mm"][name], flush=True)
    (HERE / "cushion_gap.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


main()
