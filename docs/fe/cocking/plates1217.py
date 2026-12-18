"""LIMB-TWIN (12-18, coordinator: fields on parts other tasks reshaped are re-solved): the two registered plate fields
that still sit on the 12-14 plates, re-solved on the px2_2026-12-17 twin parts with each study's own loads, supports,
material, allowable and mesh rule (decision 23 of docs/handoffs/LIMB-TWIN.md):

- FE-COCK ``outplate_v2_glb_rear_stop_e40`` (SliderBody_OutPlateV2#1, latched_rear_stop_E40_cock): fe_cock.solve_outplate's
  glb case; only the rear body holes follow the 12-17 plate (STOPS-CAD: three holes R1.5, two moved), as FE-MOVE3's
  12-17 re-solve (docs/fe/fe_move/move3.py BODY_HOLES), with the twin-part tolerance 0.12 of the glb case.
- FE-HANDLE ``midplate2_latched_517_mu030`` (SliderBody_MidPlate2#1): fe_handle.midplate2_case unchanged (its M4
  bolts, x -305 .. -272, and the nut / sear / trigger bores lie away from the two 12-17 changes: the rear bush hole
  x -226 .. -220 and the stop boss x -195 .. -189 at z 22 .. 25.4).

    python docs/fe/cocking/plates1217.py [winder]   -> docs/fe/cocking/plates1217.json
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "fe_move"))

import numpy as np  # noqa: E402

import move3  # noqa: E402
from docs.fe.handle import fe_handle as H  # noqa: E402
from tools import fe  # noqa: E402

MESH_SET = "px2_2026-12-17"
CKPT = HERE / "plates1217_ckpt.json"
OUT = HERE / "plates1217.json"
OLD = {"outplate_v2_glb_rear_stop_e40_1217": {"fe_key": "e6f80d901bc044cb", "peak_vm_MPa": 146.67,
                                              "peak_at_B": [-185.054, 11.534, 8.994]},
       "midplate2_latched_517_mu030_1217": {"fe_key": "73f635ec9622edba", "peak_vm_MPa": 152.62,
                                            "peak_at_B": [-186.34, 8.84, 14.543], "converged": False,
                                            "change_pct": 10.92},
       "outplate_v2_glb_rear_stop_e40_1217_masked": {"fe_key": "e6f80d901bc044cb", "peak_vm_MPa": 119.1,
                                                     "note": "12-09 field's highest value outside the flank ball"}}


def outplate_case_1217() -> dict:
    rs = move3.fe_cock_loads()
    rp = -np.array(rs["R_piv_vec_N"]) * 0.5  # force ON the body plate (fe_cock.solve_outplate)
    f_front = [-0.2 * 0.5 * rs["N1_N"], 0.0, -0.5 * rs["N1_N"]]
    f_rear = [-0.2 * 0.5 * abs(rs["N2_N"]), 0.0, 0.5 * abs(rs["N2_N"])]
    holes = [fe.cyl([cx, 0, cz], [0, 1, 0], r, tol=0.12) for (cx, cz), r, _ in move3.BODY_HOLES]
    lever_bore = fe.cyl([-229.887, 0, 6.0], [0, 1, 0], 1.5, tol=0.06)
    front_flank = {"box": [[-165.02, 10.0, 14.5], [-162.02, 13.0, 15.3]], "normal": [0, 0, 1], "tol": 0.05, "centroid": True}
    rear_flank = {"box": [[-185.02, 10.0, 8.7], [-182.02, 13.0, 9.5]], "normal": [0, 0, -1], "tol": 0.05, "centroid": True}
    return dict(
        name="outplate_v2_glb_rear_stop_e40_1217",
        geometry={"part": "SliderBody_OutPlateV2#1", "mesh_set": MESH_SET},
        material="6061-T6",
        allowable=276.0,
        h=2.5,
        h_peak=0.25,
        refine=[dict(at=[-229.887, 11.5, 6.0], r=5.0, h=0.45), dict(at=[-163.52, 11.5, 14.9], r=4.0, h=0.6),
                dict(at=[-183.52, 11.5, 9.1], r=4.0, h=0.6)],
        fix=[fe.fix(holes)],
        loads=[fe.bearing(lever_bore, [float(rp[0]), 0.0, float(rp[1])]), fe.force(front_flank, f_front),
               fe.force(rear_flank, f_rear)],
    )


# LIMB-TWIN session 7: on the 12-17 plate the rear slot flank (the 12-09 entry's not_converged ball, the load-patch
# edge) is no longer the only hot spot: the boss STOPS-CAD added round the moved hole (-192.0, 22.4) meets the top edge
# z 23.0 in a re-entrant corner at about (-188.7, 10.6, 23.1), 143.7 MPa on aa3c84f446506585 where no refinement or
# two-density check reached. Same case with the flank ball masked, so the peak search and its two-density check
# land on the next peak (the corner).
FLANK_BALL = {"where": "rear slot flank load-patch edge (12-09 FE-COCK entry's ball)", "at_B": [-185.054, 11.534, 8.994],
              "radius_mm": 1.47}


def outplate_case_1217_masked() -> dict:
    c = outplate_case_1217()
    c["name"] = "outplate_v2_glb_rear_stop_e40_1217_masked"
    c["not_converged"] = [dict(FLANK_BALL)]
    return c


def midplate2_case_1217() -> dict:
    c = H.midplate2_case("latched", H.latch_pin_forces("517_mu030"), H.hand_force())
    c["name"] = "midplate2_latched_517_mu030_1217"
    c["geometry"] = {"part": "SliderBody_MidPlate2#1", "mesh_set": MESH_SET}
    return c


def main(where: str = "winder") -> dict:
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"mesh_set": MESH_SET, "cases": {}}
    for slot, case in (("outplate_v2_glb_rear_stop_e40_1217", outplate_case_1217()),
                       ("midplate2_latched_517_mu030_1217", midplate2_case_1217()),
                       ("outplate_v2_glb_rear_stop_e40_1217_masked", outplate_case_1217_masked())):
        r = fe.checkpoint_solve(CKPT, slot, case, where=where, quiet=True, timeout_s=7000.0)
        out["cases"][slot] = dict(
            key=r["key"], n_nodes=r.get("n_nodes"), peak_vm_MPa=round(float(r["peak_vm"]), 2),
            peak_at_B=[round(float(v), 3) for v in r["peak_at"]], u=round(float(r["u"]), 4),
            converged=r.get("converged"), change_pct=r.get("change_pct"), convergence=r.get("convergence"),
            equilibrium_ok=r.get("equilibrium_ok"), warnings=r.get("warnings"), old=OLD[slot])
        print(f"{slot}: {r['key']} peak {r['peak_vm']:.2f} MPa at {np.round(r['peak_at'], 3).tolist()} "
              f"(old {OLD[slot]['peak_vm_MPa']}), {r.get('convergence')}", flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "winder")
