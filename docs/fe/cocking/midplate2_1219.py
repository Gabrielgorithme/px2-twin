"""FE-TEST-1219 (coordinator 12-19 19:37, option (a)): MidPlate2 latched_517_mu030 re-solved with a fine zone at the
new rear bush hole and its two-density check at that spot.

RESULT (12-19): on the twin's faceted plate the fillet peak does not converge (h_peak 0.08: 117.9 -> 129.3 MPa, +8.8 %;
h_peak 0.04: 130.4 -> 139.4 MPa, +6.4 %): its 33-gon arc has 11 deg kinks, a weak singularity. The round-edged
reference (slot midplate2_1219_fillet_step, docs/fe/cocking/midplate2_1217_step.py) converges: 108.99 MPa, -0.1 %.

Why: the 12-17 re-solve (39e2c89bbf349c6f, docs/fe/cocking/plates1217.py) reused fe_handle.midplate2_case unchanged.
Its refinement balls (nut, sear, trigger, lever, bolts) do not reach the R3.5 window-corner fillet (centre x -226.837,
z 16.502; first taken for a new rear bush hole, see BUSH_C), so the governing peak outside the masked nut-pin bore (102.15 MPa) sat in
1.6 mm elements and the twin's peak check missed it by -6.44 % (check 5 %).

Case: plates1217.midplate2_case_1217 (same loads, supports, material, allowable, h 2.0, h_peak 0.08) plus
- a refine ball r 5 mm, h 0.4 mm on that fillet (coordinator's numbers);
- the registered nut-pin bore ball (manifest FE-HANDLE not_converged, centre (-185.988, 9.0, 16.0), r 2.3 mm: the
  faceted bore that does not converge) passed as not_converged, so tools/fe's peak search and its two-density passes
  (h 0.16 -> 0.08 mm) land on the next peak, the fillet, as LIMB-TWIN's outplate _masked case did.

    python docs/fe/cocking/midplate2_1219.py [winder [h_peak | step]]   -> docs/fe/cocking/midplate2_1219.json (one slot per run)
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
BUSH_C = (-226.837, 16.502)  # centre (x, z) of the R3.5 window-corner fillet where the peak sits (named "bush" in the
# first slots after a mislabel: the 12-17 rear bush hole is at (-222.897, 6.5), r 3.25 -> 3.0, 10 mm away; the fillet is
# unchanged since 12-07). The case names keep "bush": they are part of the fe_cache keys.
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


STEP_1217 = "docs/fe/inputs/SliderBody_MidPlate2_1217hole_frameB.step"  # docs/fe/cocking/midplate2_1217_step.py
FILLET_BOX = {"box": [[-230.5, 7.0, 12.5], [-222.5, 11.0, 16.0]]}  # the R3.5 window-fillet arc and its tangent runs


def midplate2_case_1219_step() -> dict:
    """The round-edged reference: FE-HANDLE's STEP case (midplate2_case step=True: round bores, h 3.0, h_peak 0.1,
    tight bore tolerances) on the 12-17 plate STEP, + the fine zone on the fillet, peak read in FILLET_BOX."""
    from docs.fe.handle import fe_handle as H
    c = H.midplate2_case("latched", H.latch_pin_forces("517_mu030"), H.hand_force(), step=True)
    c["name"] = "midplate2_latched_517_mu030_1219_fillet_step"
    c["geometry"] = {"step": STEP_1217}
    c["refine"] = list(c["refine"]) + [dict(at=[BUSH_C[0], 9.0, BUSH_C[1]], r=5.0, h=0.4)]
    c["peak_in"] = FILLET_BOX
    return c


def main(where: str = "winder", h_peak: float = 0.08) -> dict:
    if h_peak < 0:  # "step": the round-edged reference
        case, slot = midplate2_case_1219_step(), "midplate2_1219_fillet_step"
    else:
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
               unmasked_peak=r.get("unmasked_peak"), eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"),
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
    main(sys.argv[1] if len(sys.argv) > 1 else "winder", (-1.0 if sys.argv[2] == "step" else float(sys.argv[2])) if len(sys.argv) > 2 else 0.08)
