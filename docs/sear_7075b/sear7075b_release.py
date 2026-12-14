"""SEAR-7075B: TRIG-STOPS design S release (docs/trig_stops/sear_session4.py release()) with the sear's inertia in
7075-T6 instead of 4140: same outline, same stops (design F nut sleeve, design S Ø3 + TPU OD 6.5 sear sleeve), same
spring curve, same 18 cases per modulus (331 / 408 / 600 N x bolts 0 / 154 / 400 gr x zeta 0 / 0.05) and the same
design-energy rule. Only RMOD.INPUTS I_sear changes, by the density ratio 2.81 / 7.85 (the stepped lobe's 28 mm3 cut is
under 4 % of the 708 mm3 sear and is left in both, as TRIG-STOPS did).

    python docs/sear_7075b/sear7075b_release.py   -> docs/sear_7075b/sear7075b_release.json
Dynamics simulated; TPU law, restitution, spring data assumed (TRIG-STOPS); nothing measured.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trig_stops"))
import sear_session4 as S4  # noqa: E402

RHO = {"4140": 7.85, "7075": 2.81}


def main():
    _, u = S4.coil()
    springs, curve, sig = S4.springs(u)
    fin = springs["final"]
    reach = fin["reach_shortest_leg_deg"]
    st = json.loads((S4.HERE / "stops_recommended.json").read_text(encoding="utf-8"))["statics"]["nut"]
    ns = (st["angle_sleeve"], st["contact_arm_mm"])
    cn, _, _ = S4.SR.sleeve_law(S4.SR.REC["nut"])
    lead = json.loads((S4.HERE / "sear_stepped_lobe.json").read_text(encoding="utf-8"))["variants"]["OD6.5_w7.7_wire7.0_d1.3"]
    a_open, arm = lead["a_open_deg"], lead["contact_arm_mm"]
    S4.SSL.patch_release_spring(curve, fin["reach_deg"])
    I0 = S4.RMOD.INPUTS["I_sear_kg_m2"]["value"]
    out = {"_labels": "simulated release (TRIG-STOPS design S machinery); I_sear scaled by density (assumed uniform); "
                      "TPU law, restitution, spring data assumed", "I_sear_4140_kg_m2": I0, "runs": {}}
    for mat in ("4140", "7075"):
        S4.RMOD.INPUTS["I_sear_kg_m2"]["value"] = I0 * RHO[mat] / RHO["4140"]
        for tag in ("TPU95A_assumed", "measured_146.2"):
            E_c, band = S4.MODULI[tag]
            r = S4.release(f"{mat}_{tag}", E_c, band, reach, cn, ns, a_open, arm, curve, sig)
            out["runs"][f"{mat}_{tag}"] = {"I_sear_kg_m2": S4.RMOD.INPUTS["I_sear_kg_m2"]["value"],
                                           "design": r["design"]}
            print(mat, tag, json.dumps({k: {q: v[q] for q in ("E_design_J", "F_N", "strain_soft_end", "pin_MPa_stiff_end",
                                                              "deepest_deg_soft_end", "nut_E_max_J")}
                                        for k, v in r["design"].items()}), flush=True)
    S4.RMOD.INPUTS["I_sear_kg_m2"]["value"] = I0
    (HERE / "sear7075b_release.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
