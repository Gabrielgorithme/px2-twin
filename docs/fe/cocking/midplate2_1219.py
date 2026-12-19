"""FE-TEST-1219 (coordinator 12-19 19:37, option (a)): MidPlate2 latched_517_mu030 re-solved with a fine zone at the
new rear bush hole and its two-density check at that spot.

Why: the 12-17 re-solve (39e2c89bbf349c6f, docs/fe/cocking/plates1217.py) reused fe_handle.midplate2_case unchanged.
Its refinement balls (nut, sear, trigger, lever, bolts) do not reach the rear bush hole the 12-17 plate added
(centre x -226.837, z 16.502, r 3.5 mm), so the governing peak outside the masked nut-pin bore (102.15 MPa) sat in
1.6 mm elements and the twin's peak check missed it by -6.44 % (check 5 %).

Case: plates1217.midplate2_case_1217 (same loads, supports, material, allowable, h 2.0, h_peak 0.08) plus
- a refine ball r 5 mm, h 0.4 mm on the rear bush hole (coordinator's numbers);
- the registered nut-pin bore ball (manifest FE-HANDLE not_converged, centre (-185.988, 9.0, 16.0), r 2.3 mm: the
  faceted bore that does not converge) passed as not_converged, so tools/fe's peak search and its two-density passes
  (h 0.16 -> 0.08 mm) land on the next peak, the bush hole, as LIMB-TWIN's outplate _masked case did.

    python docs/fe/cocking/midplate2_1219.py [winder [h_peak]]   -> docs/fe/cocking/midplate2_1219.json (one slot per h_peak)
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import plates1217  # noqa: E402
from tools import fe  # noqa: E402

CKPT = HERE / "midplate2_1219_ckpt.json"
OUT = HERE / "midplate2_1219.json"
BUSH_C = (-226.837, 16.502)  # rear bush hole centre (x, z), frame B, r 3.5 mm (12-17 plate)
NUT_BALL = {"where": "MidPlate2 nut-pin bore wall, the twin's 13-gon facets (manifest FE-HANDLE not_converged)",
            "at_B": [-185.988, 9.0, 16.0], "radius_mm": 2.3}
OLD = {"key_1217": "39e2c89bbf349c6f", "peak_outside_nut_ball_1217_MPa": 102.15,
       "key_1207": "73f635ec9622edba", "peak_corner_1207_MPa": 112.75}


def midplate2_case_1219(h_peak: float = 0.08) -> dict:
    c = plates1217.midplate2_case_1217()
    c["name"] = "midplate2_latched_517_mu030_1219_bush"
    if h_peak != 0.08:  # second density step at the same spot (0.08 -> 0.04 mm): the 0.08 run gave +8.8 %
        c["name"] += f"_hp{h_peak:g}".replace(".", "")
        c["h_peak"] = h_peak
    c["refine"] = list(c["refine"]) + [dict(at=[BUSH_C[0], 9.0, BUSH_C[1]], r=5.0, h=0.4)]
    c["not_converged"] = [dict(NUT_BALL)]
    return c


def main(where: str = "winder", h_peak: float = 0.08) -> dict:
    case = midplate2_case_1219(h_peak)
    slot = "midplate2_1219_bush" + ("" if h_peak == 0.08 else f"_hp{h_peak:g}")
    r = fe.checkpoint_solve(CKPT, slot, case, where=where, quiet=False, timeout_s=7000.0)
    pk = np.asarray(r["peak_at"], float)
    out = dict(key=r["key"], n_nodes=r.get("n_nodes"), peak_vm_MPa=round(float(r["peak_vm"]), 2),
               peak_at_B=[round(float(v), 3) for v in pk], h_at_peak=round(float(r["h_at_peak"]), 4),
               peak_to_bush_axis_mm=round(float(np.hypot(pk[0] - BUSH_C[0], pk[2] - BUSH_C[1])), 3),
               u=round(float(r["u"]), 4), allowable_MPa=float(r["allowable"]),
               converged=r.get("converged"), change_pct=r.get("change_pct"), convergence=r.get("convergence"),
               refinement_verified=r.get("refinement_verified"), peaks_by_pass=r.get("peaks_by_pass"),
               nut_ball_values_MPa=(r.get("not_converged") or [{}])[0].get("values_MPa"),
               warnings=r.get("warnings"), old=OLD)
    print(json.dumps(out, indent=1, default=str), flush=True)
    allr = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if "key" in allr:  # first layout: one run
        allr = {"midplate2_1219_bush": allr}
    allr[slot] = out
    OUT.write_text(json.dumps(allr, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    del r
    gc.collect()
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "winder", float(sys.argv[2]) if len(sys.argv) > 2 else 0.08)
