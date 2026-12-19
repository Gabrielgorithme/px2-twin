"""FE-TEST-1219: register the MidPlate2 latched re-solve of docs/fe/cocking/midplate2_1219.json in place of the 12-17
solve 39e2c89bbf349c6f, then re-export that one field (and its mirror) through tools/fe export_all.

- manifest.d/FE-HANDLE.json, the SliderBody_MidPlate2#1 entry: fe_key, source; its not_converged ball (the nut-pin
  bore, same centre and radius) gets this solve's in-ball values per pass (tools/fe's not_converged values_MPa, the
  peak of each pass inside the ball). Asserts that the new peak lies outside that ball and on the rear bush hole.
- docs/fe/handle/fe_handle_results.json solves.midplate2_latched_517_mu030: the new solve (plates1217_register
  .results_entry), the 12-17 record kept under superseded_12_09; the not_converged record gets the same values.

    python docs/fe/cocking/midplate2_1219_register.py [--dry]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import midplate2_1219 as M  # noqa: E402
from plates1217_register import results_entry  # noqa: E402
from tools import fe  # noqa: E402

PART, OLD_KEY = "SliderBody_MidPlate2#1", "39e2c89bbf349c6f"
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-HANDLE.json"
RESF = REPO / "docs" / "fe" / "handle" / "fe_handle_results.json"


def main(write: bool = True) -> dict:
    res = json.loads(M.OUT.read_text(encoding="utf-8"))
    r = fe.load(res["key"])
    pk = np.asarray(r["peak_at"], float)
    c = np.asarray(M.NUT_BALL["at_B"], float)
    assert np.linalg.norm(pk - c) > M.NUT_BALL["radius_mm"], "new peak inside the masked nut ball"
    assert np.hypot(pk[0] - M.BUSH_C[0], pk[2] - M.BUSH_C[1]) < 5.0, f"new peak {pk} not on the rear bush hole"
    vals = [dict(vm=float(v), nodes=int(p["nodes"]))
            for v, p in zip(r["not_converged"][0]["values_MPa"], r["peaks_by_pass"])]
    tag = (f" [FE-TEST-1219 12-19 re-solve {r['key']} (docs/fe/cocking/midplate2_1219.py: + fine zone r 5 h 0.4 at the "
           f"rear bush hole, this ball masked so the two-density check runs there): values = peak in this ball per pass; "
           f"peak outside it {float(r['peak_vm']):.1f} MPa at the rear bush hole, {float(r['change_pct']):+.1f} % "
           f"between densities]")
    rep = dict(old_key=OLD_KEY, new_key=r["key"], peak_vm_MPa=round(float(r["peak_vm"]), 2),
               peak_at_B=[round(float(v), 3) for v in pk], u=round(float(r["u"]), 4),
               change_pct=round(float(r["change_pct"]), 2), ball_values=[round(v["vm"], 2) for v in vals])
    print(json.dumps(rep), flush=True)
    if not write:
        return rep
    d = json.loads(MAN.read_text(encoding="utf-8"))
    es = [e for e in d["entries"] if e["part"] == PART]
    assert len(es) == 1 and es[0]["fe_key"] in (OLD_KEY, r["key"]), es
    e = es[0]
    if e["fe_key"] == OLD_KEY:
        e["fe_key"] = r["key"]
        e["source"] = (e["source"].split(" [FE-TEST-1219")[0] +
                       f" [FE-TEST-1219 12-19: re-solved with a fine zone at the rear bush hole, "
                       f"docs/fe/cocking/midplate2_1219.py; was {OLD_KEY}]")
        ball = e["not_converged"][0]
        assert ball["at_B"] == M.NUT_BALL["at_B"] and ball["radius_mm"] == M.NUT_BALL["radius_mm"]
        ball["values_MPa"] = vals
        ball["note"] = ball["note"].split(" [FE-TEST-1219")[0] + tag
        MAN.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    d = json.loads(RESF.read_text(encoding="utf-8"))
    s = d["solves"]["midplate2_latched_517_mu030"]
    if s["key"] != r["key"]:
        new = results_entry(r, s)
        new["source"] = "FE-TEST-1219 12-19: docs/fe/cocking/midplate2_1219.py (plates1217 case + rear bush hole zone, nut ball masked)"
        new.pop("superseded_12_09")
        new["superseded_12_17"] = s  # the 12-17 record, its own superseded_12_09 inside
        d["solves"]["midplate2_latched_517_mu030"] = new
        for nc in d["not_converged"]["midplate2_latched_517_mu030"]:
            if nc.get("source_study") == "midplate2_latched_517_mu030":
                nc["values_MPa"] = vals
                nc["note"] = nc.get("note", "").split(" [FE-TEST-1219")[0] + tag
        RESF.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return rep


if __name__ == "__main__":
    main(write="--dry" not in sys.argv)
