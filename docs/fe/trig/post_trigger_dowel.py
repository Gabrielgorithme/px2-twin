"""FE-TRIG dowel-bound study, true halving at the dowel peak (continuation 2; separate file so sub_trigger.py and
post_trigger.py keep their cache keys).

The study asks one question: can the retention-only Ø1 dowel act as a backstop if the block lifts? Its answer is the
dowel's own midspan bending stress. The cached passes give 4715.2 (h_dowel 0.30) and 4479.4 MPa (0.18): -5.26 %, not a
halving, and gmsh's MeshSizeMin (h/10 = 0.20 mm) clamped the 0.18 field. This adds a pair with curvature sizing off (a
ball lowers MeshSizeMin to 0.7 h_ball, and curvature sizing then makes the high-order pass abort, ScaledJac): ball 0.18
mm and ball 0.09 mm on the dowel peak, everything else equal, and compares the dowel there. Beam check (assumed simply supported at the tie-band centres |y| 4.1 mm,
load spread over |y| <= 3.5): M = N_st/2 * (4.1 - 1.75) mm, sigma = 32 M / (pi d^3).

The "cheek ligament" spot of the earlier passes sits on the tied hole wall 0.26-0.47 mm inside the hole mouth (|y| 3.5)
and flips side between densities (+y 3.97 -> -y 3.76): a tie-end / hole-mouth edge zone, listed under not_converged.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import loads, sub_trigger  # noqa: E402

OUT = sub_trigger.OUT


def main():
    cfg = loads.CASES["600_mu030"]
    N_st = cfg["N_st"]
    res = json.loads(OUT.read_text(encoding="utf-8"))
    fine = res["dowel_bound_600_mu030"]
    p = fine["spots"]["dowel_vm"]["at_B"]
    def case_for(hb):
        c = sub_trigger.build_dowel_bound_case(f"trig_600_dowel_b{int(round(hb * 100)):02d}", N_st, h_dowel=0.18,
                                               refine=[{"at": [p[0], 0.0, p[2]], "r": 0.45, "h": hb}])
        c["curvature"] = 0
        return c

    from tools.fe.mesh import local_mesh_stats
    rows = []
    for hb in (0.18, 0.09):
        case = case_for(hb)
        if "--mesh-only" in sys.argv:
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh
            c = normalise(case)
            m, h = build_mesh(c, c["h"], c["refine"])
            print(hb, "nodes", len(m.nodes), "tets", len(m.tets), flush=True)
            continue
        r = fe.solve(case, where="winder", timeout_s=2400.0)
        s3 = sub_trigger.extract_dowel_bound(r, N_st)
        fl = r.fields()
        s3["h_ball_mm"] = hb
        s3["local_mesh_at_dowel_peak"] = {k: v for k, v in local_mesh_stats(fl["nodes"], fl["tets"], [p[0], 0.0, p[2]], 0.3).items()
                                          if isinstance(v, (int, float))}
        del fl, r
        rows.append(s3)
        print("dowel", hb, s3["n_nodes"], s3["mem_GB"], s3["spots"]["dowel_vm"], s3["equilibrium"]["rel_error_pct"], flush=True)
    if "--mesh-only" in sys.argv:
        return
    res["dowel_bound_ball_pair"] = rows
    d_f = rows[0]["spots"]["dowel_vm"]["vm_MPa"]
    d_b = rows[1]["spots"]["dowel_vm"]["vm_MPa"]
    s3 = rows[1]
    chg = round(100.0 * (d_b - d_f) / d_b, 2)
    M = N_st / 2.0 * (4.1 - 1.75)
    sig_hand = 32.0 * M / (math.pi * 1.0 ** 3)
    fine["converged"] = abs(chg) <= 5.0
    fine["change_pct"] = chg
    fine["converged_spot"] = "dowel_vm (the study's question: can the retention-only dowel act as a backstop)"
    fine["ligament_change_pct"] = round(100.0 * (fine["spots"]["cheek_ligament_vm"]["vm_MPa"]
                                                 - res["dowel_bound_600_mu030_coarse"]["spots"]["cheek_ligament_vm"]["vm_MPa"])
                                        / fine["spots"]["cheek_ligament_vm"]["vm_MPa"], 2)
    fine["convergence"] = (
        f"dowel peak true halving (curvature sizing off, ball r 0.45 at the dowel peak h 0.18 -> 0.09 mm): Ø1 dowel {d_f} -> {d_b} MPa ({chg:+.2f} %); "
        f"earlier pair h_dowel 0.30 -> 0.18: dowel {res['dowel_bound_600_mu030_coarse']['spots']['dowel_vm']['vm_MPa']} -> {d_f} MPa "
        f"({fine['dowel_change_pct']:+.2f} %); cheek ligament on the tied hole mouth "
        f"{res['dowel_bound_600_mu030_coarse']['spots']['cheek_ligament_vm']['vm_MPa']} -> {fine['spots']['cheek_ligament_vm']['vm_MPa']} MPa "
        f"({fine['ligament_change_pct']:+.2f} %, side flips: tie-end edge zone, not_converged)")
    fine["peaks_by_pass"] = [
        {"pass": "coarse_h0.30", "vm": res["dowel_bound_600_mu030_coarse"]["spots"]["dowel_vm"]["vm_MPa"],
         "nodes": res["dowel_bound_600_mu030_coarse"]["n_nodes"]},
        {"pass": "fine_h0.18", "vm": fine["spots"]["dowel_vm"]["vm_MPa"], "nodes": fine["n_nodes"]},
        {"pass": "ball_h0.18_curv0", "vm": d_f, "nodes": rows[0]["n_nodes"]},
        {"pass": "ball_h0.09_curv0", "vm": d_b, "nodes": s3["n_nodes"]},
    ]
    fine["dowel_beam_hand_MPa"] = round(sig_hand, 1)
    fine["dowel_beam_hand_basis"] = ("assumed: simply supported at the tie-band centres |y| 4.1 mm, N_st spread over |y| <= 3.5 mm, "
                                     "M = N_st/2 (4.1 - 1.75), sigma = 32 M / (pi d^3), d = 1 mm")
    fine["not_converged"] = [{
        "region": "cheek Ø1 hole wall at the hole mouth (|y| 3.5-4.0), end of the dowel tie band",
        "values_MPa": [res["dowel_bound_600_mu030_coarse"]["spots"]["cheek_ligament_vm"]["vm_MPa"],
                       fine["spots"]["cheek_ligament_vm"]["vm_MPa"]] + [rw["spots"]["cheek_ligament_vm"]["vm_MPa"] for rw in rows],
        "reason": "tie-end / hole-mouth edge under an over-bent dowel; the peak flips side between densities; not quoted",
    }]
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(fine["convergence"], "hand", round(sig_hand, 1), "mem", s3["mem_GB"], flush=True)


if __name__ == "__main__":
    main()
