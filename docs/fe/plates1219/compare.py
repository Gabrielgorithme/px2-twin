"""FE-PLATES-1219: old (12-17 plates) -> new (12-20 plates) for each re-solved plate study, read from the fe_cache:
  - the solver's own peak (inside each case's peak_in, not_converged balls masked), old and new
  - the highest von Mises within 1.0 mm of the registered field's governing spot (fe_at_B), old and new
  - round pin D: the highest von Mises within 4 mm of the old and of the new hole axis (x, z), body 0
    python docs/fe/plates1219/compare.py   -> docs/fe/plates1219/compare.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools import fe  # noqa: E402

FIELDS = REPO / "data" / "fe_fields"
ROWS = {  # slot -> (old key, field json, allowable)
    "outplate_glb": ("aa3c84f446506585", "SliderBody_OutPlateV2/latched_rear_stop_E40_cock.json"),
    "midplate2": ("c9d8dfe195bfe6b2", "SliderBody_MidPlate2/latched_517_mu030.json"),
    "midplateV2_station": ("37470a4bc8f237a4", "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.json"),
    "outplate_station": ("384dd522e1cb3536", "SliderBody_OutPlateV2/moving_cocking_outplate_E40.json"),
}
PIN_D = {"old": (-208.0, 12.0), "new": (-210.50, 12.25)}


def _body0(f):
    tets, tb = np.asarray(f["tets"]), np.asarray(f["body"])
    nb = np.full(len(f["nodes"]), -1)
    nb[tets.ravel()] = np.repeat(tb, tets.shape[1])
    return nb == 0


def near(f, at, r, b0):
    X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    m = b0 & (np.linalg.norm(X - np.asarray(at), axis=1) <= r)
    if not m.any():
        return None
    i = np.nonzero(m)[0][int(np.argmax(vm[m]))]
    return dict(vm_MPa=round(float(vm[i]), 2), at_B=np.round(X[i], 3).tolist())


def near_axis(f, xz, r, b0):
    X, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    m = b0 & (np.hypot(X[:, 0] - xz[0], X[:, 2] - xz[1]) <= r)
    i = np.nonzero(m)[0][int(np.argmax(vm[m]))]
    return dict(vm_MPa=round(float(vm[i]), 2), at_B=np.round(X[i], 3).tolist())


def main() -> dict:
    res = json.loads((HERE / "plates1219.json").read_text(encoding="utf-8"))["cases"]
    out = {}
    for slot, (old_key, fj) in ROWS.items():
        if slot not in res:
            continue
        meta = json.loads((FIELDS / fj).read_text(encoding="utf-8"))
        gp = meta["governing_peak"]
        ro, rn = fe.load(old_key), fe.load(res[slot]["key"])
        fo, fn = ro.fields(), rn.fields()
        bo, bn = _body0(fo), _body0(fn)
        row = dict(old_key=old_key, new_key=res[slot]["key"], allowable_MPa=meta["allowable_MPa"],
                   field_governing_old=dict(fe_vm_MPa=gp["fe_vm_MPa"], at_B=gp["fe_at_B"], u=gp["twin_u"]),
                   solver_peak_old=dict(vm_MPa=round(float(ro["peak_vm"]), 2), at_B=np.round(ro["peak_at"], 3).tolist()),
                   solver_peak_new=dict(vm_MPa=res[slot]["peak_vm_MPa"], at_B=res[slot]["peak_at_B"],
                                        convergence=res[slot]["convergence"]),
                   at_governing_spot_old=near(fo, gp["fe_at_B"], 1.0, bo),
                   at_governing_spot_new=near(fn, gp["fe_at_B"], 1.0, bn))
        for k, xz in PIN_D.items():
            row[f"pinD_{k}_hole_4mm_old_solve"] = near_axis(fo, xz, 4.0, bo)
            row[f"pinD_{k}_hole_4mm_new_solve"] = near_axis(fn, xz, 4.0, bn)
        a, b = row["at_governing_spot_old"]["vm_MPa"], row["at_governing_spot_new"]["vm_MPa"]
        row["governing_spot_change_pct"] = round((b - a) / a * 100.0, 2)
        row["u_new_at_spot"] = round(b / meta["allowable_MPa"], 4)
        out[slot] = row
        print(slot, json.dumps({k: v for k, v in row.items() if k not in ("old_key", "new_key")}), flush=True)
        del fo, fn
    (HERE / "compare.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
