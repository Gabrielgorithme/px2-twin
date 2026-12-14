"""FE-1212 session 17: the cam's three twin fields (FE-CAM's registered cases) on Gabriel's edited LeftCam (= trial 13).

Gabriel's STEP (docs/fe/inputs/LeftCam_2026-12-13_gabriel.step) is the same solid as trial 13's STEP (session 16:
OCC volume 6240.4324 mm3, 268 faces, same box), so every case runs on trial 13's STEP and meshes: the shot case is
trial 13's cached pass 1 (7d722f28235479d0), rebuilt here and checked by its key before anything is solved.

  shot_154gr_E35_p2_sized : pass 1 of trial 13, today's 154 gr shot row (E35: Tp 652.0 / Ts 1404.0 N), cached
  latched_E35_p2_sized    : the same pass-1 mesh (h 0.06 balls at the pass-0 spots), FE-CAM's live latched E35 loads
  dry_fire_EA300_b_plastic: the pass-0 mesh, FE-CAM's DRY-PAST b EA 300 loads, 7075-T6 plastic, one mesh (as FE-CAM)

  run under the lock: PX2_LOCK_COMMIT_GB=6 python docs/fe/fe1212/fine_lock_run.py docs/fe/fe1212/cam_twin_fields.py
  dry fire on Winder: PX2_DRY_WHERE=winder python docs/fe/fe1212/cam_twin_fields.py
  key check only:     python docs/fe/fe1212/cam_twin_fields.py --keys
"""

from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

STEP13 = "docs/fe/inputs/LeftCam_2026-12-12_trial13.step"
os.environ["PX2_CAM_STEP"] = STEP13
os.environ["PX2_CAM_TRIAL"] = "3.214034,15.996704,4.5,0.6,0.5"
os.environ.setdefault("PX2_FE_WHERE", "local")

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from tools.fe.case import case_key  # noqa: E402
from docs.fe.cam import cam_loads  # noqa: E402
from docs.fe.cam import run_fe_cam as C  # noqa: E402
from docs.fe.fe1212 import run_cam1212 as R  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "cam_twin_fields.json"
P1_JSON = HERE / "cam1212_trial13_p1.json"
SHOT_KEY = "7d722f28235479d0"
P0_KEY = "e867cb1085692d2e"


def cases() -> dict[str, tuple[dict, np.ndarray, dict]]:
    p1 = json.loads(P1_JSON.read_text(encoding="utf-8"))["E35"]
    b1 = [dict(at=v["at_B"], r=R.R_BALL, h=2 * R.HP) for v in p1["spots_pass0"].values()]
    lcs = cam_loads.get_load_cases()
    shot = R.load_case("E35")
    c_shot, tf_shot = R.make("fe1212_cam1212_154gr_E35_p1", shot, b1)
    c_p0, _ = R.make("fe1212_cam1212_154gr_E35_p0", shot, [])
    lat = copy.deepcopy(lcs["latched_E35_p2_sized"])
    c_lat, tf_lat = R.make("fe1212_cam13_latched_E35_p1", lat, b1)
    dry = copy.deepcopy(lcs["dry_fire_EA300_b"])
    c_dry, tf_dry = R.make("fe1212_cam13_dry_EA300_b_plastic_p0", dry, [])
    c_dry["material"] = C.PLASTIC_7075
    return {"pass0_check": (c_p0, None, shot), "shot_154gr_E35_p2_sized": (c_shot, tf_shot, shot),
            "latched_E35_p2_sized": (c_lat, tf_lat, lat), "dry_fire_EA300_b_plastic": (c_dry, tf_dry, dry)}


def main() -> None:
    cs = cases()
    where = R.WHERE
    keys = {k: case_key(c, where=where) for k, (c, _, _) in cs.items()}
    print(json.dumps(keys), flush=True)
    assert keys["pass0_check"] == P0_KEY, ("pass-0 case does not rebuild trial 13's", keys["pass0_check"])
    assert keys["shot_154gr_E35_p2_sized"] == SHOT_KEY, ("shot case does not rebuild trial 13's pass 1", keys)
    if "--keys" in sys.argv:
        return
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res.update(task="FE-1212", label="simulated", step=STEP13,
               note="Gabriel's LeftCam_2026-12-13_gabriel.step = trial 13 STEP (same solid); shot = trial 13 pass 1")
    for name in ("shot_154gr_E35_p2_sized", "latched_E35_p2_sized", "dry_fire_EA300_b_plastic"):
        c, tf, lc = cs[name]
        w = os.environ.get("PX2_DRY_WHERE", where) if name.startswith("dry") else where  # coordinator 17:28: Winder back
        if name in res.get("cases", {}) and res["cases"][name]["fe_key"] == case_key(c, where=w):
            continue
        r = fe.solve(c, where=w, timeout_s=7200 if w == "winder" else R.TIMEOUT)
        eq = C.check_equilibrium(r, tf, lc, c["loads"], fix_mode="frictionless_pin")
        sp = R.spots(r)
        rec = dict(fe_key=r["key"], name=c["name"], where=r.get("where"), n_nodes=r["n_nodes"], mem_GB=round(float(r["mem_GB"]), 2),
                   linear=r["linear"], peak_in_peak_MPa=round(float(r["peak_vm"]), 2),
                   unmasked_peak=r.get("unmasked_peak"), max_disp_mm=round(float(r["max_disp"]), 4),
                   loads={k: lc[k] for k in ("Tp_N", "Ts_N", "axle_sim_N") if k in lc}, load_label=lc.get("label"),
                   spots=sp, equilibrium=eq, label="simulated")
        if not r["linear"]:
            fld = r.fields()
            pq = C._get_peeq(r, fld)
            if pq is not None:
                rec["max_peeq"] = round(float(np.nanmax(pq)), 6)
                rec["n_yielded_nodes"] = int((pq > 1e-5).sum())
            del fld
        res.setdefault("cases", {})[name] = rec
        print(f"{name} {r['key']} peak {rec['peak_in_peak_MPa']} spots "
              + ", ".join(f"{k} {v['vm_MPa']}" for k, v in sp.items()), flush=True)
        OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
