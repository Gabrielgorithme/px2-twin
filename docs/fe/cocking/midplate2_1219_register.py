"""FE-TEST-1219: register the MidPlate2 latched re-solves of docs/fe/cocking/midplate2_1219.json.

- Twin field: the faceted-plate solve with the fine zone on the R3.5 window fillet, h_peak 0.04 (slot
  midplate2_1219_bush_hp0.04), in place of the 12-17 solve 39e2c89bbf349c6f.
- Its peak, on that fillet, does not converge on the twin's faceted arc (33-gon, 11 deg kinks): 117.9 -> 129.3 MPa
  (h 0.16 -> 0.08 mm), 130.4 -> 139.4 MPa (0.08 -> 0.04 mm). The fillet gets a not_converged ball, exactly as the
  faceted nut-pin bore already has one ("masked on the twin field only: the faceted bore does not converge"), and its
  quoted number comes from the round-edged STEP solve (slot midplate2_1219_fillet_step): 108.99 MPa, converged -0.1 %.
- manifest.d/FE-HANDLE.json, SliderBody_MidPlate2#1: fe_key, source; nut ball values = this solve's in-ball peaks
  per pass; + the fillet ball.
- docs/fe/handle/fe_handle_results.json: solves.midplate2_latched_517_mu030 = the field solve (the 12-17 record kept
  under superseded_12_17); solves.midplate2_latched_517_mu030_fillet_step = the round-edged reference; the
  not_converged list of midplate2_latched_517_mu030 gets the fillet record. "quoted" is unchanged: the STEP nut-bore
  value 130.88 MPa still governs over the fillet's 108.99 MPa.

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
FIELD_SLOT, H08_SLOT, STEP_SLOT = "midplate2_1219_bush_hp0.04", "midplate2_1219_bush", "midplate2_1219_fillet_step"
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-HANDLE.json"
RESF = REPO / "docs" / "fe" / "handle" / "fe_handle_results.json"
# the fillet arc (R3.5 about (-226.837, 16.502), from (-226.837, 13.0) to (-224.42, 13.97)) through the 3 mm plate
FILLET_BALL_AT, FILLET_BALL_R = [-225.6, 9.0, 13.4], 2.3


def _vals(r) -> list[dict]:
    return [dict(vm=round(float(p["vm"]), 2), at=[round(float(v), 3) for v in p["at"]], nodes=int(p["nodes"]))
            for p in r["peaks_by_pass"]]


def main(write: bool = True) -> dict:
    res = json.loads(M.OUT.read_text(encoding="utf-8"))
    r = fe.load(res[FIELD_SLOT]["key"])
    r08 = fe.load(res[H08_SLOT]["key"])
    rs = fe.load(res[STEP_SLOT]["key"])
    assert rs["converged"] and abs(float(rs["change_pct"])) < 5.0, "round-edged reference not converged"
    for q in (r, r08, rs):
        pk = np.asarray(q["peak_at"], float)
        assert np.linalg.norm(pk - np.asarray(FILLET_BALL_AT)) <= FILLET_BALL_R, f"{q['key']} peak {pk} not on the fillet"
    nut = [dict(vm=float(v), nodes=int(p["nodes"])) for v, p in zip(r["not_converged"][0]["values_MPa"], r["peaks_by_pass"])]
    fillet_vals = _vals(r08) + _vals(r)
    fillet_note = (f"masked on the twin field only: the twin's faceted fillet arc (33-gon, 11 deg kinks) does not "
                   f"converge: {r08['peaks_by_pass'][1]['vm']:.1f} -> {r08['peaks_by_pass'][2]['vm']:.1f} MPa (h 0.16 -> "
                   f"0.08 mm, {r08['key']}), {r['peaks_by_pass'][1]['vm']:.1f} -> {r['peaks_by_pass'][2]['vm']:.1f} MPa "
                   f"(0.08 -> 0.04 mm, {r['key']}); the round-edged STEP solve midplate2_latched_517_mu030_fillet_step "
                   f"({rs['key']}, docs/fe/cocking/midplate2_1217_step.py) gives {float(rs['peak_vm']):.2f} MPa "
                   f"({float(rs['change_pct']):+.2f} %, at {[round(float(v), 3) for v in rs['peak_at']]}), u "
                   f"{float(rs['u']):.3f} [FE-TEST-1219 12-19]")
    fillet = dict(where="MidPlate2 R3.5 window-corner fillet (centre x -226.837, z 16.502), the twin's faceted arc "
                        "(midplate2_latched_517_mu030): whole arc masked",
                  source_study="midplate2_latched_517_mu030", at_B=FILLET_BALL_AT, radius_mm=FILLET_BALL_R,
                  values_MPa=fillet_vals, note=fillet_note)
    rep = dict(old_key=OLD_KEY, new_key=r["key"], fillet_faceted_MPa=[round(p["vm"], 2) for p in fillet_vals],
               fillet_step_MPa=round(float(rs["peak_vm"]), 2), fillet_step_u=round(float(rs["u"]), 4),
               fillet_step_change_pct=round(float(rs["change_pct"]), 3), nut_ball_MPa=[round(v["vm"], 2) for v in nut])
    print(json.dumps(rep), flush=True)
    if not write:
        return rep
    tag = (f" [FE-TEST-1219 12-19 re-solve {r['key']} (+ fine zone on the window fillet; this ball masked in the solve so "
           f"its two-density check ran on the fillet; the bore itself only at the base 0.3 mm zone there): in-ball peaks "
           f"{[round(v['vm'], 1) for v in nut]} MPa]")
    d = json.loads(MAN.read_text(encoding="utf-8"))
    es = [e for e in d["entries"] if e["part"] == PART]
    assert len(es) == 1 and es[0]["fe_key"] in (OLD_KEY, r["key"]), es
    e = es[0]
    if e["fe_key"] == OLD_KEY:
        e["fe_key"] = r["key"]
        e["source"] = (e["source"].split(" [FE-TEST-1219")[0] +
                       f" [FE-TEST-1219 12-19: re-solved with a fine zone on the R3.5 window fillet, "
                       f"docs/fe/cocking/midplate2_1219.py slot {FIELD_SLOT}; was {OLD_KEY}]")
        ball = e["not_converged"][0]
        assert ball["at_B"] == M.NUT_BALL["at_B"] and ball["radius_mm"] == M.NUT_BALL["radius_mm"]
        ball["values_MPa"] = nut
        ball["note"] = ball["note"].split(" [FE-TEST-1219")[0] + tag
        e["not_converged"] = [ball, fillet]
        MAN.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    d = json.loads(RESF.read_text(encoding="utf-8"))
    s = d["solves"]["midplate2_latched_517_mu030"]
    if s["key"] != r["key"]:
        new = results_entry(r, s)
        new.pop("superseded_12_09")
        new["source"] = (f"FE-TEST-1219 12-19: docs/fe/cocking/midplate2_1219.py slot {FIELD_SLOT} (plates1217 case + "
                         f"fine zone r 5 h 0.4 on the R3.5 window fillet, nut-bore ball masked, h_peak 0.04)")
        new["superseded_12_17"] = s  # the 12-17 record, its own superseded_12_09 inside
        d["solves"]["midplate2_latched_517_mu030"] = new
        st = results_entry(rs, {})
        st.pop("superseded_12_09")
        st["source"] = ("FE-TEST-1219 12-19: docs/fe/cocking/midplate2_1219.py slot midplate2_1219_fillet_step: "
                        "FE-HANDLE's STEP case (round bores) on docs/fe/inputs/SliderBody_MidPlate2_1217hole_frameB.step "
                        "(12-07 STEP + the 12-17 rear bush hole r 3.0; stop boss left out, 33 mm away), peak read on the "
                        "window fillet (peak_in); the nut bore there is unrefined (quoted from midplate2_latched_517_mu030_step)")
        d["solves"]["midplate2_latched_517_mu030_fillet_step"] = st
        regs = d["not_converged"]["midplate2_latched_517_mu030"]
        for nc in regs:
            if nc.get("source_study") == "midplate2_latched_517_mu030" and nc["at_B"] == M.NUT_BALL["at_B"]:
                nc["values_MPa"] = nut
                nc["note"] = nc.get("note", "").split(" [FE-TEST-1219")[0] + tag
        if not any(nc["at_B"] == FILLET_BALL_AT for nc in regs):
            regs.append(fillet)
        RESF.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return rep


if __name__ == "__main__":
    main(write="--dry" not in sys.argv)
