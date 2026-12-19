"""SEAR-CAD session 12, spec Coordinator note 4 (Gabriel 12-19): a locating pocket in the mid plate that keys the
eccentric TPU SearStopSleeve (OD 6.5, Ø2.9 bore 0.40 off the OD axis, L 8.35, on StopDowel3x24-1 at B(-202.50, 14.18)).

Read back from Gabriel's CAD 12-19 (A. Slider.SLDASM, opened read-only, not saved; frame A. Slider = B + (-132.44, 0, 0)):
  - the sleeve runs y -5.50 .. +2.85; its -y end sits on MirrorSliderBody_MidPlateV2-2's inner face y -5.50 (the plate
    is 2.0 mm thick there, y -7.50 .. -5.50); its +y end is free (SliderBody_MidPlateV2-1's face is at +5.50; leg S1
    of the sear spring runs at y +3.65 .. +4.85, so the sleeve cannot reach the +y plate: one plate only);
  - radial distance from the sleeve's OD axis to the edge of that plate face (`edge_from_OD_axis_mm`, 15 deg steps,
    0 = +x_B, 90 = +z_B, read by projection on the y -5.50 face at 0.05 mm steps).

Design (the option that changes least): a round pocket Ø6.60 (OD 6.5 + 0.05 radial clearance), 0.50 deep, centred on
the sleeve's OD axis (0.40 off the dowel), in MirrorSliderBody_MidPlateV2-2's y -5.50 face; where it would leave a
wall thinner than 0.8 mm to the plate edge (towards +z) it runs out through the edge, so no sliver is left. The sleeve
grows by the pocket depth (L 8.35 -> 8.85). Rotation is locked by the two non-coaxial cylinders.

Rows (hand, from read-back geometry and the stop forces of open_stop_rb.json / the R2 law):
  - free turn of the keyed sleeve: radial clearance c over the eccentricity e: small angle c / e rad either way, and the change in TPU thickness facing the sear at that turn;
  - dowel bearing in the pocketed plate: the dowel simply supported at the two mid plates' mid-thickness (outer plates
    ignored: conservative), loaded at the sleeve-on-sear contact centroid (y -1.195: 64.68 % of the sleeve load on the
    -y half, open_stop_zero_s10 / tooth3d_rb loads); bearing = R / (3.0 x t); allowable 250 MPa (assumed, SEAR-7075C
    `bearing`);
  - walls from the pocket to the plate edge and to the dowel hole.
    python docs/sear_cad/pocket_s12.py -> docs/sear_cad/pocket_s12.json
Labels: geometry measured (CAD read-back 12-19); forces simulated (R2 ring law); stresses hand; allowable assumed.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOWEL_B = (-202.50, 14.18)
ECC, ECC_DIR = 0.40, (0.78801, -0.61566)          # OD axis = dowel + 0.40 x row 2 of the sleeve's transform
OD_AXIS_B = (DOWEL_B[0] + ECC * ECC_DIR[0], DOWEL_B[1] + ECC * ECC_DIR[1])
# read back 12-19 (sw_run_script, face projection on MirrorSliderBody_MidPlateV2-2 y -5.50; 9.05 = beyond the 9 mm probe)
EDGE = {0: 9.05, 15: 9.05, 30: 9.05, 45: 9.05, 60: 5.75, 75: 3.95, 90: 3.70, 105: 3.80, 120: 4.25, 135: 5.20,
        150: 7.35, 165: 9.05, 180: 9.05, 195: 4.70, 210: 5.20, 225: 9.05, 240: 9.05, 255: 9.05, 270: 9.05, 285: 9.05,
        300: 9.05, 315: 9.05, 330: 6.60, 345: 9.05}
R_OD, C_RAD, DEPTH, T_PLATE = 3.25, 0.05, 0.50, 2.0
R_P = R_OD + C_RAD
WALL_MIN = 0.8
BEAR_ALLOW = 250.0
Y_CENTROID, Y_SUP = -1.195, 6.5          # load centroid; mid-plate mid-thickness (plates |y| 5.5 .. 7.5)
F_ROWS = {"54.3": (685.7, 879.7), "65": (744.5, 978.2), "90.7": (864.3, 1153.1), "143.5": (1053.9, 1411.5)}


def main():
    walls = {a: round(r - R_P, 2) for a, r in EDGE.items()}
    run_out = sorted(a for a, w in walls.items() if w < WALL_MIN)
    theta = C_RAD / ECC                                   # rad, small angle, either way
    d_t = ECC * (1 - math.cos(theta))                     # TPU thickness facing the sear lost at that turn
    sup_after = Y_SUP + DEPTH / 2                         # the -y support moves to the remaining 1.5 mm's middle
    k_before = (Y_SUP - Y_CENTROID) / (2 * Y_SUP)         # share on the -y plate
    k_after = (Y_SUP - Y_CENTROID) / (Y_SUP + sup_after)
    rows = {}
    for E, (f408, f600) in F_ROWS.items():
        rows[E] = {}
        for case, F in (("408", f408), ("600", f600)):
            b0 = k_before * F / (3.0 * T_PLATE)
            b1 = k_after * F / (3.0 * (T_PLATE - DEPTH))
            rows[E][case] = {"F_N": F, "bearing_before_MPa": round(b0, 1), "u_before": round(b0 / BEAR_ALLOW, 3),
                             "bearing_after_MPa": round(b1, 1), "u_after": round(b1 / BEAR_ALLOW, 3)}
    out = {"_labels": "geometry measured (CAD read-back 12-19, A. Slider read-only); forces simulated (R2 law); "
                      "bearing hand; allowable 250 MPa assumed (SEAR-7075C)",
           "plate": "MirrorSliderBody_MidPlateV2-2 (the -y mid plate), face y -5.50, 2.0 mm thick there",
           "od_axis_B": [round(v, 4) for v in OD_AXIS_B], "dowel_B": DOWEL_B,
           "pocket": {"dia_mm": 2 * R_P, "depth_mm": DEPTH, "centre": "sleeve OD axis, 0.40 off the dowel",
                      "runs_out_through_edge_at_deg": run_out, "rule": f"wall < {WALL_MIN} mm to the edge -> opened"},
           "edge_from_OD_axis_mm": EDGE, "wall_pocket_to_edge_mm": walls,
           "wall_pocket_to_edge_min_kept_mm": min(w for w in walls.values() if w >= WALL_MIN),
           "sleeve_length_mm": {"before": 8.35, "after": 8.35 + DEPTH},
           "keyed_free_turn_deg": round(math.degrees(theta), 1), "tpu_facing_sear_lost_at_free_turn_mm": round(d_t, 4),
           "dowel_share_on_pocketed_plate": {"before": round(k_before, 3), "after": round(k_after, 3)},
           "bearing_rows": rows,
           "stop_rows": "unchanged: the sleeve's contact with the sear (y -5.25 .. +2.85) and its wall facing the sear "
                        "(2.15 mm) do not change; only the free end grows 0.5 mm into the plate"}
    (HERE / "pocket_s12.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("pocket", "wall_pocket_to_edge_min_kept_mm", "keyed_free_turn_deg",
                                          "tpu_facing_sear_lost_at_free_turn_mm", "dowel_share_on_pocketed_plate")}))
    print(json.dumps(rows))


if __name__ == "__main__":
    main()
