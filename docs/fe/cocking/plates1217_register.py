"""LIMB-TWIN session 7: register the two 12-17 plate re-solves of docs/fe/cocking/plates1217.json.

- FE-COCK SliderBody_OutPlateV2#1 latched_rear_stop_E40_cock: e6f80d901bc044cb -> the 12-17 key.
- FE-HANDLE SliderBody_MidPlate2#1 latched_517_mu030: 73f635ec9622edba -> the 12-17 key.

Each entry keeps its not_converged ball (same centre and radius: the masked spot is the same CAD feature, the rear
slot flank's load-patch edge on OutPlateV2 and the faceted nut-pin bore on MidPlate2, both unchanged by the 12-17
edits); the ball's values_MPa are re-derived from the new solve's passes (the peak of each pass inside the ball),
as decision 32 did for the bush. The script asserts that each new peak lies inside its ball, so a new hot spot
elsewhere stops the registration instead of being masked.

    python docs/fe/cocking/plates1217_register.py      (prints the old -> new numbers; writes the two manifests)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402

RES = json.loads((HERE / "plates1217.json").read_text(encoding="utf-8"))["cases"]
MAN = REPO / "data" / "fe_fields" / "manifest.d"
JOBS = [("FE-COCK", "SliderBody_OutPlateV2#1", "outplate_v2_glb_rear_stop_e40_1217", "e6f80d901bc044cb"),
        ("FE-HANDLE", "SliderBody_MidPlate2#1", "midplate2_latched_517_mu030_1217", "73f635ec9622edba")]


def main(write: bool = True) -> dict:
    report = {}
    for task, part, slot, old_key in JOBS:
        if slot not in RES:
            print(part, "not solved yet: skipped", flush=True)
            continue
        path = MAN / f"{task}.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        es = [e for e in d["entries"] if e["part"] == part and e["fe_key"] in (old_key, RES[slot]["key"])]
        assert len(es) == 1, (part, len(es))
        e = es[0]
        r = fe.load(RES[slot]["key"])
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        assert len(e["not_converged"]) == 1, e["not_converged"]
        ball = e["not_converged"][0]
        c, rad = np.asarray(ball["at_B"], float), float(ball["radius_mm"])
        pk = np.asarray(r["peak_at"], float)
        dist = float(np.linalg.norm(pk - c))
        assert dist <= rad, f"{part}: new peak {pk} lies {dist:.2f} mm from the ball centre (R {rad}): not the masked spot"
        out = np.linalg.norm(X - c, axis=1) > rad
        i = int(np.argmax(np.where(out, vm, -1.0)))
        rec = dict(old_key=e["fe_key"] if e["fe_key"] == old_key else old_key, new_key=r["key"],
                   old_ball_values=[round(float(v["vm"]), 2) for v in ball["values_MPa"]],
                   new_ball_values=[round(float(p["vm"]), 2) for p in r["peaks_by_pass"]],
                   change_pct=round(float(r["change_pct"]), 2), peak_to_ball_centre_mm=round(dist, 3),
                   peak_outside_ball_MPa=round(float(vm[i]), 2), peak_outside_at=[round(float(v), 3) for v in X[i]],
                   n_nodes=int(r["n_nodes"]), u=round(float(r["u"]), 4))
        report[part] = rec
        print(part, json.dumps(rec), flush=True)
        if write and e["fe_key"] == old_key:
            e["fe_key"] = r["key"]
            e["source"] = (e["source"].split(" [LIMB-TWIN")[0] +
                           f" [LIMB-TWIN 12-18: re-solved on the px2_2026-12-17 plate, docs/fe/cocking/plates1217.py "
                           f"slot {slot}; was {old_key}]")
            ball["values_MPa"] = [dict(vm=float(p["vm"]), at=[float(v) for v in p["at"]], nodes=int(p["nodes"]))
                                  for p in r["peaks_by_pass"]]
            ball["note"] = (ball["note"].split(" [12-17")[0] +
                            f" [12-17 re-solve {r['key']}: {r['change_pct']:+.1f} % on the last pass, peak "
                            f"{dist:.2f} mm from this ball's centre; highest value outside the ball "
                            f"{float(vm[i]):.1f} MPa]")
            path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return report


if __name__ == "__main__":
    main(write="--dry" not in sys.argv)
