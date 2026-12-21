"""CAD-RESYNC-1220: SliderBody_MidPlateV2 (+ mirror) re-solved on the T-bone slot as saved (SLOT-TBONE, plates b04fe3b2 /
6011308b = this task's read 2026-12-21_resync1220), batched on Winder, one solve at a time, checkpointed.

  midplateV2_station  FE-PLATES-1219's MidPlateV2 case (MID-BR pick, move2.station_case via plates1219._patch: MidPlateV2
                      tied to OutPlateV2, rear pin holes held, same loads / supports / material / allowable / mesh rule /
                      tools/fe two-density check), only the mesh set moved px2_2026-12-20 -> px2_2026-12-21
  tb408_h160          HSS-FATIGUE's slot-edge model (docs/hss_fatigue/slot_fe.py, nothing edited) for the HSS flat
                      bearing in the T-bone slot at the 408 N shot, at h_edge 0.16: the second density beside SLOT-TBONE's
                      tb408_h080 (key ccb57ab8263f3536) on the same saved slot

    python docs/fe/resync1220/solve.py [slot ...]   -> docs/fe/resync1220/solve.json
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in (REPO, REPO / "docs" / "fe" / "plates1219", REPO / "docs" / "fe" / "fe_move", REPO / "docs" / "fe" / "cocking",
          REPO / "docs" / "fe" / "crosscheck", REPO / "docs" / "hss_fatigue"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import plates1219 as P  # noqa: E402
from tools import fe  # noqa: E402

MESH_SET = "px2_2026-12-21"
CKPT = HERE / "solve_ckpt.json"
OUT = HERE / "solve.json"
OLD = {"midplateV2_station": {"registered_fe_key": "37470a4bc8f237a4", "peak_MPa": 135.78, "plate": "12-17",
                              "resolved_12_20_fe_key": "f6565c5271d598c8", "peak_12_20_MPa": 122.51},
       "tb408_h160": {"pair": "tb408_h080 ccb57ab8263f3536 (SLOT-TBONE)"}}


def cases() -> dict:
    P.MESH_SET = MESH_SET
    P._patch()
    s = P.move2.station_case()
    s["name"] = s["name"].replace("_1217_", "_1221_")
    import slot_fe
    t = slot_fe.case("408", 0.16, "tb")
    return {"midplateV2_station": s, "tb408_h160": t}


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
