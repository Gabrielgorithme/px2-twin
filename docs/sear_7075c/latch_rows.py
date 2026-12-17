"""SEAR-7075C: the latch-side rows of a 7075 sear (route independent), from the 2D cheek FE (cheek_fe.json).

1. Static, 600 N mu 0.30 (+3 % TRIG-03 envelope as SEAR-7075 did), against Rp0.2 min 460 (typical 503 beside):
   - S9 (upper cheek, compressive edge between the nose dowel and the pivot): 3D value = 2D value x calibration, the
     calibration being SEAR-7075's 7075 3D fine-mesh peak (472.2 MPa, CAD-D2 sear) over this script's 2D peak on the
     CAD-D2 cheek with the same loads;
   - S12 (pivot bore, cheek interior with the pin in contact): SEAR-7075B's upper bound 473.5 MPa (CAD-D2) scaled by
     the 2D bore peak ratio (the 3D value is driven by the pin's bending, which scales with the cheek's bore load);
   - F3 (nose-dowel hole edge, 25 000 cycles): SEAR-7075B's 311.5 MPa scaled by the 2D hole-edge ratio.
2. Trigger creep and pull floor with the 7075 sear's compliance (assumed linear shift, as SEAR-7075B): SEAR-7075B's
   pivot Monte Carlo moved +0.135 deg (creep, 517 N mu 0.30) and -0.44 N (floor) from 4140 to 7075. That shift is the
   cheeks' extra elastic deflection (the steel dowel's own bending is common to both). SEAR-BUSH's worst build
   (3.795 deg, 15.21 N) holds the 4140 offsets; the 7075 shift is added for today's cheek, and scaled by the cheek's
   relative angular deformation (nose dowel against axle, about the pivot, from the 2D runs) for the deepened head.
   TRIG-HOLD's rest trade: +1.00 deg of creep and +5.8 N of lower pull per degree of rest.
    python docs/sear_7075c/latch_rows.py    -> docs/sear_7075c/latch_rows.json
Labels: FE simulated; calibration, scalings and the linear twin shift assumed; limits assumed.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S9_3D_D2, ENV = 472.2, 1.03
S12_3D_D2 = 473.5
F3_D2 = 311.5
SY_MIN, SY_TYP, FAT25K = 460.0, 503.0, 369.8
CREEP_7075, FLOOR_7075 = 0.135, -0.44
BUSH_CREEP, BUSH_FLOOR = 3.795, 15.21
D_CREEP_PER_REST, D_PULL_PER_REST = 1.00, 5.8
PS = (-195.4327, 9.5901)
NOSE = (-192.1337, 15.1907)
AXLE = (-201.8449, 0.6459)


def rel_rotation_urad(d):
    """Nose dowel minus axle rotation about the pivot (urad), from the 2D displacements (um)."""
    unp = d["nose_minus_pivot"]
    una = d["nose_minus_axle_or_lock"]
    uap = [unp[0] - una[0], unp[1] - una[1]]
    rn = (NOSE[0] - PS[0], NOSE[1] - PS[1])
    ra = (AXLE[0] - PS[0], AXLE[1] - PS[1])
    tn = (rn[0] * unp[1] - rn[1] * unp[0]) / (rn[0] ** 2 + rn[1] ** 2)
    ta = (ra[0] * uap[1] - ra[1] * uap[0]) / (ra[0] ** 2 + ra[1] ** 2)
    return 1000.0 * (tn - ta)


def main():
    F = json.loads((HERE / "cheek_fe.json").read_text())
    runs = F["runs"]

    def sp(v, k, h="h050"):
        return runs[f"s7075c_cheek_{v}_{h}"]["spots"][k]["vm_MPa"]

    c9 = S9_3D_D2 / sp("d2", "S9_upper_cheek")
    # the S9 spot sits on a faceted R1.05 fillet (9 deg per facet): the 2D peak creeps up ~5 % per halving there, in
    # every geometry alike, so the route rows use the 2D ratio to CAD-D2 at equal density; both densities are listed
    ratios = {h: {v: {k: round(sp(v, k, h) / sp("d2", k, h), 4) for k in ("S9_upper_cheek", "S12_pivot_bore", "F3_nose_hole")}
                  for v in ("bush", "bush_m", "deep")} for h in ("h100", "h050")}
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "calibration_S9_3D_over_2D": round(c9, 4),
           "ratios_to_CAD_D2_by_density": ratios, "rows": {}}
    for v in ("bush", "bush_m", "deep"):
        s9 = S9_3D_D2 * ratios["h050"][v]["S9_upper_cheek"] * ENV
        s12 = S12_3D_D2 * sp(v, "S12_pivot_bore") / sp("d2", "S12_pivot_bore")
        f3 = F3_D2 * sp(v, "F3_nose_hole") / sp("d2", "F3_nose_hole")
        rot = rel_rotation_urad(runs[f"s7075c_cheek_{v}_h050"]["spots"]["disp_um"])
        rot_today = rel_rotation_urad(runs["s7075c_cheek_bush_m_h050"]["spots"]["disp_um"])
        rho = rot / rot_today
        creep = BUSH_CREEP + CREEP_7075 * rho
        floor = BUSH_FLOOR + FLOOR_7075 * rho
        # rest that puts the floor back at 15.0 N (if needed), and the creep it then gives
        d_rest = max(0.0, (15.0 - floor) / D_PULL_PER_REST)
        out["rows"][v] = {
            "S9_600N_MPa": round(s9, 1), "S9_u_min": round(s9 / SY_MIN, 3), "S9_u_typ": round(s9 / SY_TYP, 3),
            "S12_600N_MPa": round(s12, 1), "S12_u_min": round(s12 / SY_MIN, 3),
            "F3_25k_MPa": round(f3, 1), "F3_u": round(f3 / FAT25K, 3),
            "rel_rotation_nose_vs_axle_urad": round(rot, 2), "compliance_vs_today_minus_y_cheek": round(rho, 3),
            "creep_deg": round(creep, 3), "floor_N": round(floor, 2),
            "rest_shift_for_floor_deg": round(d_rest, 3), "creep_after_shift_deg": round(creep + D_CREEP_PER_REST * d_rest, 3),
            "floor_after_shift_N": round(max(floor, 15.0), 2),
            "window": "pass" if creep + D_CREEP_PER_REST * d_rest <= 4.0 else "fail",
            "creep_margin_deg": round(4.0 - (creep + D_CREEP_PER_REST * d_rest), 3)}
        cv = F.get("convergence_pct_h100_to_h050", {}).get(v, {}).get("S9_upper_cheek", 0.0)
        if cv > 10.0:
            # the head-growth outline leaves a sharp re-entrant corner where the grown band meets the old fillet: the
            # 2D peak sits on it and grows without bound with refinement, so S9 is not judged for this outline
            out["rows"][v]["S9_note"] = (f"not judged: S9 peak on a sharp re-entrant corner of the grown outline "
                                         f"(+{cv:.1f} % per mesh halving, singular); needs a blended outline")
    out["convergence_pct"] = F.get("convergence_pct_h100_to_h050")
    (HERE / "latch_rows.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
