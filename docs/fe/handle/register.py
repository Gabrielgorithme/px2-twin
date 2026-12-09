"""FE-HANDLE step 3: write data/fe_fields/manifest.d/FE-HANDLE.json from fe_handle_results.json, then export-all.

    python -m docs.fe.handle.register
No solving: export-all maps the cached Winder results onto the twin (idempotent).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools.fe import twin  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = json.loads((HERE / "fe_handle_results.json").read_text(encoding="utf-8"))
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-HANDLE.json"
ALLOW = 276.0
ALLOW_NAME = "6061-T6 Sy 276 MPa (BOM data/cad_exports/2026-12-07_p2, CAD assignment)"


def entries() -> list[dict]:
    S = RES["solves"]
    L = RES["loads"]
    arm = S["armspacer_hand_peak_e40_mid"]
    lat = S["midplate2_latched_517_mu030"]
    cok = S["midplate2_rear_stop_e40"]
    lp = L["latch_517_mu030"]
    hp = L["cocking"]["hand_peak_E40"]
    rs = L["cocking"]["rear_stop_E40"]
    nc = RES.get("not_converged", {})
    return [
        dict(part="ArmSpacer#1", fe_key=arm["key"], body=0, load_case="hand_peak_E40_cock", case_group="latched",
             load=(f"hand force {hp['hand_N']:.1f} N on the top face (fingers pulling the lever), both end faces "
                   "clamped to the lever plates; carriage_statics p2_pick hand peak, E35 x 40/35"),
             allowable_MPa=ALLOW, allowable_name=ALLOW_NAME,
             source="FE-HANDLE (docs/fe/handle/fe_handle.py), armspacer_hand_peak_e40_mid",
             scaling=dict(mode="linear", channel="hand_N", ref_load_N=hp["hand_N"],
                          ref_source="carriage_statics p2_pick hand peak, E35 x 40/35 (FE-COCK loads)",
                          ratio_check=None, valid_u_max=1.0,
                          note="the hand force is the only load on the spacer"),
             not_converged=nc.get("armspacer_hand_peak_e40_mid", [])),
        dict(part="SliderBody_MidPlate2#1", mirror_parts=["SliderBody_MidPlate2#2"], fe_key=lat["key"], body=0,
             load_case="latched_517_mu030", case_group="latched",
             load=(f"latched at the nut, 517 N mu 0.30 (TRIG-FIX): nut pin {lp['nut_pin_N']:.0f} N, sear pin "
                   f"{lp['sear_pin_N']:.0f} N, trigger pivot {lp['trig_pin_N']:.0f} N, x 0.5 per side (bound: "
                   "MidPlate2 alone takes its side; thickness share 1/3 = 0.667 x these values); held at the four "
                   "M4 handle-stack bolts"),
             allowable_MPa=ALLOW, allowable_name=ALLOW_NAME,
             source="FE-HANDLE (docs/fe/handle/fe_handle.py), midplate2_latched_517_mu030",
             scaling=dict(mode="linear", channel="nut_string_N", ref_load_N=lp["F_N"],
                          ref_source="TRIG-FIX latch 517 N mu 0.30 (docs/fe/trig/loads.py CASES)",
                          ratio_check=dict(other_channel="N_ns_N", ref_ratio=lp["N_ns_N"] / lp["F_N"], tol=0.15),
                          valid_u_max=1.0,
                          note="pin forces scale with the string force while N_ns/F stays at the mu 0.30 latch"),
             not_converged=nc.get("midplate2_latched_517_mu030", [])),
        dict(part="SliderBody_MidPlate2#1", mirror_parts=["SliderBody_MidPlate2#2"], fe_key=cok["key"], body=0,
             load_case="rear_stop_E40_cock", case_group="latched",
             load=(f"cocking, E40 rear stop: lever pivot reaction {rs['R_piv_N']:.1f} N x 0.5 per side (bound, as "
                   "FE-COCK put it on OutPlateV2) on the 3x33 lever pivot bore; held at the four M4 handle-stack bolts"),
             allowable_MPa=ALLOW, allowable_name=ALLOW_NAME,
             source="FE-HANDLE (docs/fe/handle/fe_handle.py), midplate2_rear_stop_e40",
             scaling=dict(mode="linear", channel="midarm_N", ref_load_N=644.2070953841372,
                          ref_source="carriage_statics p2_pick rear stop, E35 x 40/35 (FE-COCK loads)",
                          ratio_check=None, valid_u_max=1.0,
                          note=("lever pivot reaction |R|/C is 0.97 at the rear stop and 0.86 at the hand peak: "
                                "scaling on C over-states earlier in the stroke (conservative)")),
             not_converged=nc.get("midplate2_rear_stop_e40", [])),
    ]


def main() -> dict:
    MAN.write_text(json.dumps({"entries": entries()}, indent=1) + "\n", encoding="utf-8", newline="\n")
    r = twin.export_all(quiet=False)
    print("exported", len(r["exported"]), "skipped", len(r.get("skipped", [])))
    return r


if __name__ == "__main__":
    main()
