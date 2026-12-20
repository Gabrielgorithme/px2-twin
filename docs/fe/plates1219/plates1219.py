"""FE-PLATES-1219 (coordinator 12-19, after SEAR-CAD session 21 and CAD-RESYNC-1219): the four registered slider-plate
studies re-solved on the 12-20 plates (pin D hole moved 2.5 mm, B(-208.0, 12.0) -> (-210.50, 12.25), in all six slider
plates; in the two MidPlateV2 the stop-dowel hole B(-202.5, 14.18) became the backer-bar slot), each with its own loads,
supports, material, allowable, mesh rule and two-density check, only the shape (and a support that sits on pin D) moved:

  outplate_glb          FE-COCK rear stop E40 on SliderBody_OutPlateV2#1 (plates1217.outplate_case_1217), twin part of
                        mesh set px2_2026-12-20; held at its rear body holes (move3.BODY_HOLES) with pin D at its new place
  outplate_glb_masked   the same with the 12-09 flank ball masked (LIMB-TWIN session 7's governing-corner check)
  midplate2             FE-HANDLE latched 517 N mu 0.30 on SliderBody_MidPlate2#1 (midplate2_1219 at h_peak 0.04, the
                        registered c9d8dfe195bfe6b2 case), held at the four M4 bolts (pin D not loaded, not a support)
  midplateV2_station    MID-BR's pick case (move2.station_case: MidPlateV2 tied to OutPlateV2, rear pin holes held),
                        both plates from px2_2026-12-20 (the registered moving field's 37470a4bc8f237a4 study)
  outplate_station      FE-MOVE3's OutPlateV2 station model (move3.station_case) on the 12-20 shape cut from
                        PX2_2026-12-20.STEP (geom1220.py), held at the body holes with pin D moved

Winder, one solve at a time, checkpointed (never relaunched once cached).

    python docs/fe/plates1219/plates1219.py [slot ...]   -> docs/fe/plates1219/plates1219.json
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in (REPO, REPO / "docs" / "fe" / "fe_move", REPO / "docs" / "fe" / "cocking", REPO / "docs" / "fe" / "crosscheck"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import midplate2_1219  # noqa: E402
import move2  # noqa: E402
import move3  # noqa: E402
import plates1217  # noqa: E402
from tools import fe  # noqa: E402

MESH_SET = "px2_2026-12-20"
CKPT = HERE / "plates1219_ckpt.json"
OUT = HERE / "plates1219.json"
PIN_D_OLD, PIN_D_NEW = (-208.0, 12.0), (-210.50, 12.25)
STEP_1220 = "docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1220.step"

# OutPlateV2 rear body holes on the 12-20 plate: pin D moved, the stop-dowel hole (-202.5, 14.18) kept (SEAR-CAD: held in
# place in the four outer plates), the rest unchanged. Checked on the cut STEP (cylinders R1.5 at (-210.5, 12.25)).
BODY_HOLES_1220 = [((PIN_D_NEW if (cx, cz) == PIN_D_OLD else (cx, cz)), r, t) for (cx, cz), r, t in move3.BODY_HOLES]

OLD = {"outplate_glb": {"fe_key": "aa3c84f446506585", "field": "SliderBody_OutPlateV2/latched_rear_stop_E40_cock"},
       "outplate_glb_masked": {"fe_key": "8.8 % pass of aa3c84f4 masked (LIMB-TWIN s7)"},
       "midplate2": {"fe_key": "c9d8dfe195bfe6b2", "field": "SliderBody_MidPlate2/latched_517_mu030"},
       "midplateV2_station": {"fe_key": "37470a4bc8f237a4", "field": "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075"},
       "outplate_station": {"fe_key": "384dd522e1cb3536", "field": "SliderBody_OutPlateV2/moving_cocking_outplate_E40"}}


def _patch():
    plates1217.MESH_SET = MESH_SET
    move2.MESH_SET = MESH_SET
    move3.BODY_HOLES = BODY_HOLES_1220
    move3.STEP = STEP_1220


def cases() -> dict:
    _patch()
    c = {}
    a = plates1217.outplate_case_1217()
    a["name"] = "outplate_v2_glb_rear_stop_e40_1220"
    c["outplate_glb"] = a
    b = plates1217.outplate_case_1217_masked()
    b["name"] = "outplate_v2_glb_rear_stop_e40_1220_masked"
    c["outplate_glb_masked"] = b
    m = midplate2_1219.midplate2_case_1219(0.04)
    m["name"] = m["name"].replace("_1219_", "_1220_")
    c["midplate2"] = m
    s = move2.station_case()
    s["name"] = s["name"].replace("_1217_", "_1220_")
    c["midplateV2_station"] = s
    o = move3.station_case()
    o["name"] = o["name"] + "_1220"
    c["outplate_station"] = o
    return c


def main(slots=None, where: str = "winder") -> dict:
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"mesh_set": MESH_SET, "cases": {}}
    allc = cases()
    for slot in (slots or list(allc)):
        case = allc[slot]
        print(f"{slot}: {case['name']} key {fe.case_key(case)} cached {fe.is_cached(case)}", flush=True)
        r = fe.checkpoint_solve(CKPT, slot, case, where=where, quiet=True, timeout_s=7000.0)
        out["cases"][slot] = dict(
            name=case["name"], key=r["key"], n_nodes=r.get("n_nodes"), peak_vm_MPa=round(float(r["peak_vm"]), 2),
            peak_at_B=[round(float(v), 3) for v in r["peak_at"]], u=round(float(r["u"]), 4),
            allowable_MPa=r.get("allowable"), converged=r.get("converged"), change_pct=r.get("change_pct"),
            convergence=r.get("convergence"), peaks_by_pass=r.get("peaks_by_pass"),
            not_converged=r.get("not_converged"), unmasked_peak=r.get("unmasked_peak"),
            equilibrium_ok=r.get("equilibrium_ok"), warnings=r.get("warnings"), old=OLD[slot])
        print(f"  -> {r['key']} peak {r['peak_vm']:.2f} MPa at {np.round(r['peak_at'], 3).tolist()} u {r['u']:.4f} "
              f"{r.get('convergence')}", flush=True)
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
