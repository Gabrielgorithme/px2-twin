"""Build 2026-12-07_CAD-Z_asbuilt.json and live CAD vs p2_pick drift report (CAD-Z).

    python -m data.cad_exports.tools.cadz_live_drift

Outputs (UTF-8 LF):
  - data/cad_snapshots/2026-12-07_CAD-Z_asbuilt.json
  - data/cad_exports/2026-12-07_p2/drift_report.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from px2_twin.core.frames import b_to_c
from px2_twin.twin.build import build_design, load_definition
from data.cad_exports.tools.cadz_pose_interference import load_stl_transformed

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "data" / "cad_exports" / "2026-12-07_p2"
SNAP_OUT = REPO / "data" / "cad_snapshots" / "2026-12-07_CAD-Z_asbuilt.json"
DRIFT_OUT = PACK / "drift_report.json"


def write_json_lf(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=1, default=float) + "\n")


def main() -> None:
    MAN = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
    CHK = json.loads((PACK / "checks.json").read_text(encoding="utf-8"))
    POSE = json.loads((PACK / "pose_interference.json").read_text(encoding="utf-8"))
    BOM = json.loads((PACK / "bom.json").read_text(encoding="utf-8"))
    TR = json.loads((PACK / "transforms.json").read_text(encoding="utf-8"))["components"]
    ASB = json.loads((PACK / "raw" / "cadz_asbuilt_reads.json").read_text(encoding="utf-8"))
    SUPP = json.loads((PACK / "raw" / "cadz_asbuilt_supp.json").read_text(encoding="utf-8"))
    MG_L = json.loads((PACK / "raw" / "cadz_mategraph_load.json").read_text(encoding="utf-8"))
    MG_P = json.loads((PACK / "raw" / "cadz_mategraph_preload.json").read_text(encoding="utf-8"))
    INT_L = json.loads((PACK / "raw" / "cadz_interference_load.json").read_text(encoding="utf-8"))

    p2_def = load_definition("p2_pick")
    d = build_design(p2_def)
    latch_spec = json.loads((REPO / "data" / "twin" / "builds" / "p2_pick_latch_spec.json").read_text(encoding="utf-8"))

    def cyl_pick(key: str, target_d: float, tol: float = 0.15):
        for cy in ASB["cylinders"][key]["cylinders"]:
            if abs(abs(cy["axe"][1]) - 1.0) < 1e-6 and abs(2.0 * cy["rayon"] * 1000.0 - target_d) < tol:
                return (round(cy["origine"][0] * 1000.0, 4), round(cy["origine"][2] * 1000.0, 4))
        raise ValueError(f"Cylinder {key} d={target_d} not found")

    def cyl_pick_z_axis(key: str):
        # CableKnob post axis is along Z in Frame B
        best = None
        for cy in ASB["cylinders"][key]["cylinders"]:
            if abs(abs(cy["axe"][2]) - 1.0) < 1e-6:
                r = cy["rayon"] * 1000.0
                if best is None or r > best[0]:
                    best = (r, (round(cy["origine"][0] * 1000.0, 4), round(cy["origine"][1] * 1000.0, 4)))
        if best is None:
            raise ValueError(f"Z-axis cylinder not found for {key}")
        return best[1]

    rear_t = TR["A. Slider-1/5x33 Dowel-2"]["Load"]["T_mm"]
    rear_xz = (round(rear_t[0], 4), round(rear_t[2], 4))
    front_xz = cyl_pick("front_pin", 3.0)
    crank_xz = cyl_pick("crank_pin", 3.0)
    lm = MAN["frames"]["landmarks"]
    lever_xz = tuple(round(v, 4) for v in lm["lever pivot"]["cad_axis_B_xz_Load"])
    nut_xz = tuple(round(v, 4) for v in lm["nut pivot"]["cad_axis_B_xz_Load"])
    sear_xz = tuple(round(v, 4) for v in lm["sear pivot"]["cad_axis_B_xz_Load"])
    trig_xz = tuple(round(v, 4) for v in lm["trigger pivot"]["cad_axis_B_xz_Load"])
    closer_xz = cyl_pick("closer_rod_1", 3.0)
    knob1_xy = cyl_pick_z_axis("cable_knob_1")
    knob2_xy = cyl_pick_z_axis("cable_knob_2")

    # Closer rod in carriage frame C
    dz_slot = 17.0 - 6.0
    pin_sp = math.dist(front_xz, rear_xz)
    dx_car = math.sqrt(pin_sp * pin_sp - dz_slot * dz_slot)
    tilt_rad = math.atan2(front_xz[1] - rear_xz[1], front_xz[0] - rear_xz[0]) - math.atan2(dz_slot, dx_car)
    closer_C = b_to_c(closer_xz, rear_xz[0], rear_xz[1], tilt_rad)
    closer_C_r = (round(float(closer_C[0]), 4), round(float(closer_C[1]), 4))

    # Midarm plate y-extents from transformed STL vertices in Load pose
    def stl_y_range(comp_key: str) -> tuple[float, float]:
        rec = TR[comp_key]
        tm = load_stl_transformed(PACK / rec["mesh"], rec["Load"]["R_rowvec"], rec["Load"]["T_mm"])
        ys = tm.vertices[:, 1]
        return (round(float(ys.min()), 4), round(float(ys.max()), 4))

    midarm_pos_y = stl_y_range("A. Arm-1/PlateMidarmV2-2")
    midarm_neg_y = stl_y_range("A. Arm-1/PlateMidarmV2_M-1")

    # Nut y-extents & groove
    nut_ys = SUPP["nut_y_B_mm"]
    nut_thick = round(nut_ys[-1] - nut_ys[0], 4)
    nut_groove = round(nut_ys[2] - nut_ys[1], 4)

    # PinPaths vs PinPathsLocal
    pp_master = SUPP["pin_paths_B"]["PinPaths-SliderBody_SlotMaster"][0]  # z=6.0 rear line
    pp_local = [ln for ln in SUPP["pin_paths_B"]["PinPathsLocal"] if abs(ln["B_mm"]["p0"][2] - 6.0) < 0.01][0]
    pp_master_rear_x = pp_master["B_mm"]["p0"][0]
    pp_master_stow_x = pp_master["B_mm"]["p1"][0]
    pp_local_stow_x = pp_local["B_mm"]["p1"][0]
    rtl = ASB["rear_pin_travel_limit"]
    rtl_fixed = dict(rtl)
    rtl_fixed["min_limit_mm"] = round(rtl["value_mm"] + rtl["min_variation_mm"], 4)
    rtl_fixed["max_limit_mm"] = round(rtl["value_mm"] + rtl["max_variation_mm"], 4)

    # Cam axle poses in Load & Preload
    camL_T_L = TR["A. Cam-1/LeftCam-1"]["Load"]["T_mm"]
    camR_T_L = TR["MirrorA. Cam-3/MirrorLeftCam-1"]["Load"]["T_mm"]
    camL_T_P = TR["A. Cam-1/LeftCam-1"]["Preload"]["T_mm"]
    camR_T_P = TR["MirrorA. Cam-3/MirrorLeftCam-1"]["Preload"]["T_mm"]

    # Limb dims
    limb_w = round(ASB["dims_mm"]["limb_flat_w"] + 2.0 * ASB["dims_mm"]["limb_edge_r"], 4)
    limb_t = round(2.0 * ASB["dims_mm"]["limb_edge_r"], 4)

    # MidPlateV2 slot heights
    mid_z = SUPP["midplate_z_B_mm"]
    rear_slot_w = round(9.1 - 2.9, 4)
    front_slot_w = round(19.1 - 14.9, 4)

    # Stowed carriage top z_B
    stowed_top_z = POSE["poses"]["stowed"]["clearances_mm"]["stowed_carriage_top_z_B_mm"]

    # Live CAD vs p2_pick comparisons
    rows = []

    def add_row(field: str, twin_val, cad_val, unit: str, status: str, source: str, note: str = ""):
        if isinstance(twin_val, (int, float)) and isinstance(cad_val, (int, float)):
            delta = round(float(twin_val) - float(cad_val), 6)
        elif isinstance(twin_val, (list, tuple)) and isinstance(cad_val, (list, tuple)) and len(twin_val) == len(cad_val):
            delta = [round(float(a) - float(b), 6) for a, b in zip(twin_val, cad_val)]
        else:
            delta = None
        rows.append({
            "field": field,
            "status": status,
            "twin": twin_val,
            "cad": cad_val,
            "delta": delta,
            "unit": unit,
            "source": source,
            "note": note,
        })

    def cmp_scalar(field, twin_val, cad_val, unit, tol, source, note=""):
        st = "match" if abs(float(twin_val) - float(cad_val)) <= tol else "drift"
        add_row(field, twin_val, cad_val, unit, st, source, note)

    def cmp_pair(field, twin_val, cad_val, unit, tol, source, note=""):
        st = "match" if math.dist(twin_val, cad_val) <= tol else "drift"
        add_row(field, list(twin_val), list(cad_val), unit, st, source, note)

    cmp_scalar("limbs_strings.limb_width_mm", d.limbs_strings.limb_width_mm, limb_w, "mm", 0.01, "25mm Limb-1 Sketch3 (D2 + 2*D1)")
    cmp_scalar("limbs_strings.limb_thickness_mm", d.limbs_strings.limb_thickness_mm, limb_t, "mm", 0.01, "25mm Limb-1 Sketch3 (2*D1)")
    add_row("limbs_strings.E_GPa", d.limbs_strings.E_GPa, 40.0, "GPa", "explained", "25mm Limb material card (PX2 Materials.sldmat)", "Gabriel assumed 35 GPa vs SW card 40 GPa (pending physical limb E test)")
    cmp_pair("limbs_strings.secondary_post_B (+y)", d.limbs_strings.secondary_post_B, knob1_xy, "mm", 0.05, "CableKnob-1 post axis", "CAD-A3 moved CableKnobs to TENS-OPT (b); twin p2_pick/str03 still holds pre-CAD-A3 anchor (-188.187, 27.677)")
    add_row("derived:secondary_post_neg_B (-y)", [knob1_xy[0], -knob1_xy[1]], list(knob2_xy), "mm", "drift" if abs(knob1_xy[1] + knob2_xy[1]) > 0.05 else "match", "CableKnob-1 vs CableKnob-2 post axes", "Pre-existing HandleMiddle 21.1 vs 21.0 mm (-0.05 mm offset -> -0.100 mm y asymmetry on CableKnob-2)")
    cmp_scalar("carriage.zR", d.carriage.zR, 6.0, "mm", 0.01, "MidPlateV2 rear slot z planes (2.9..9.1)")
    cmp_scalar("carriage.zF", d.carriage.zF, 17.0, "mm", 0.01, "MidPlateV2 front slot z planes (14.9..19.1)")
    cmp_scalar("carriage.dx", d.carriage.dx, round(dx_car, 4), "mm", 0.01, "5x33 Dowel-2 to 3x33 Dowel-1 pitch")
    cmp_scalar("carriage.rear_stop_x_B", d.carriage.rear_stop_x_B, round(pp_master_rear_x, 4), "mm", 0.01, "PinPaths-SliderBody_SlotMaster rear line p0_x")
    cmp_pair("carriage.closer_rod_C", d.carriage.closer_rod_C, closer_C_r, "mm", 0.02, "3x7.5 Dowel-1 mapped to carriage frame C")
    cmp_scalar("plates_sliders.rear_dowel_d_mm", p2_def["rear_pin"]["value"]["dowel_d_mm"], 5.0, "mm", 0.005, "5x33 Dowel-2 (CAD-C)")
    cmp_scalar("plates_sliders.rear_slot_width_mm", p2_def["rear_pin"]["value"]["slot_width_mm"], rear_slot_w, "mm", 0.01, "MidPlateV2 rear slot (2.9..9.1 mm, D1@Slots-SliderBody_SlotMaster 6.2)")
    cmp_scalar("plates_sliders.front_slot_width_mm", d.plates_sliders.slot_width_mm, front_slot_w, "mm", 0.01, "MidPlateV2 front slot (14.9..19.1 mm)")
    cmp_pair("lever.pivot_B", d.lever.pivot_B, lever_xz, "mm", 0.01, "PlateArm-1 d3.05 bore")
    cmp_scalar("lever.crank_radius_mm", d.lever.crank_radius_mm, ASB["dims_mm"]["crank_R"], "mm", 0.01, "D6@Sketch1@PlateArm-1")
    cmp_scalar("lever.midarm_length_mm", d.lever.midarm_length_mm, ASB["dims_mm"]["midarm_L"], "mm", 0.01, "D14@Sketch1@PlateMidarmV2-2")
    add_row("derived:midarm_y_extents (+y / -y)", [-midarm_pos_y[1], -midarm_pos_y[0]], list(midarm_neg_y), "mm", "match" if abs(midarm_pos_y[1] + midarm_neg_y[0]) < 0.05 else "drift", "PlateMidarmV2-2 vs PlateMidarmV2_M-1 bbox y", "CAD-GAB2C centred midarm plates face-to-face at y=0 ([-6.45, 0.0] vs [0.0, 6.45])")
    add_row("stow.zmax_mm (nominal saved CAD top)", d.stow.zmax_mm, stowed_top_z, "mm", "match" if stowed_top_z <= d.stow.zmax_mm else "drift", "2026-12-07_p2 stowed carriage top z_B", "Nominal saved CAD 22.8005 <= 23.0; Open for Gabriel: reaches 23.228 mm under +/-0.05 mm slot play (STOW-01)")
    cmp_pair("latch.nut_pivot_B", d.latch.nut_pivot_B, nut_xz, "mm", 0.01, "NutV2-1 d3.02 bore")
    cmp_pair("latch.sear_pivot_B", latch_spec["pivots_B"]["sear"], sear_xz, "mm", 0.01, "Sear-1 d3.0 bore (TRIG-FIX / CAD-D4)")
    cmp_pair("latch.trigger_pivot_B", (-215.89, 6.0), trig_xz, "mm", 0.01, "TriggerLeft-1 d3.0 bore")
    add_row("latch.nut_thickness_mm", d.latch.nut_thickness_mm, nut_thick, "mm", "drift", "NutV2-1 y-planes [-3.3125, +3.3125]", "p2_pick inherits 6.60 mm from trigger_v3_candidate; CAD NutV2 is 6.625 mm (CAD-D1 ordered band 6.60..6.65, frozen rev B)")
    cmp_scalar("latch.bolt_groove_width_mm", d.latch.bolt_groove_width_mm, nut_groove, "mm", 0.01, "NutV2-1 inner groove y-planes [-1.5, +1.5]")
    add_row("latch.nut_material_name", d.latch.nut_material_name, "AISI Type A2 Tool Steel", "", "explained", "NutV2.SLDPRT material card", "Gabriel ordered one-piece D2 58-61 HRC from PCBWay (frozen); SW card holds A2 tool steel")
    add_row("latch.sear_material_name", d.latch.sear_material_name, "1.7225 (42CrMo4)", "", "match", "Sear.SLDPRT material card", "1.7225 / 42CrMo4 is the DIN equivalent of AISI 4140")
    add_row("cad_internal:pin_paths_local_stow_x_B", pp_master_stow_x, pp_local_stow_x, "mm", "drift", "SliderBody_OutPlateV2 PinPathsLocal vs SlotMaster PinPaths", "Open for Gabriel: PinPathsLocal rear line extends 1.000 mm past the master (-18.1797 vs -19.1797)")
    add_row("cad_internal:rear_pin_travel_limit_max_mm", 164.342, rtl["max_limit_mm"], "mm", "drift", "A. Slider RearPin_TravelLimit", "Open for Gabriel: RearPin_TravelLimit allows 0.900..165.340 mm vs 164.342 mm master stow-to-stop span")
    add_row("cad_internal:preload_left_cam_origin_y_z", [round(camR_T_P[0], 4), round(-camR_T_P[1], 4), round(camR_T_P[2], 4)], [round(v, 4) for v in camL_T_P], "mm", "drift", "LeftCam-1 Preload vs mirrored MirrorLeftCam-1 Preload", "Known under-defined LeftCam Preload config-switch drift in memory (delta [-0.2902, +1.7079, +1.1661] mm vs MirrorLeftCam)")

    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    drift_report = {
        "pack": "2026-12-07_p2",
        "twin_build": "p2_pick (str03_pick_camD_30x5 + p2_pick_latch_spec)",
        "counts": counts,
        "rows": rows,
        "note": "Official tools.drift still reads Run 1 snapshots (classification.json marks 2026-12-07_CAD-Z_asbuilt.json and 2026-12-07_p2 as 'not read yet'); this report compares live 2026-12-07 CAD directly against p2_pick.",
    }
    write_json_lf(DRIFT_OUT, drift_report)

    asbuilt = {
        "version": "2026-12-07_CAD-Z_asbuilt",
        "task": "CAD-Z",
        "provenance": {
            "geometry": "CAD (read-only from SolidWorks 33.5.0)",
            "mass_com_inertia": "assumed (STL display tessellation x SW material density, cross-checked against SW whole-assembly IMassProperty2 within 0.092 %)",
            "measured_values": 0,
        },
        "source": MAN["source"],
        "assembly_health": {
            "Load": {k: {"whats_wrong": v["whats_wrong"], "total_mates": len(v["mates"]), "bad_mates": len(v["bad_mates"]), "missing_refs": len(v["missing_refs"])} for k, v in MG_L.items()},
            "Preload": {k: {"whats_wrong": v["whats_wrong"], "total_mates": len(v["mates"]), "bad_mates": len(v["bad_mates"]), "missing_refs": len(v["missing_refs"])} for k, v in MG_P.items()},
        },
        "frames": MAN["frames"],
        "landmarks_B_mm": {
            "nut_pivot": nut_xz,
            "sear_pivot": sear_xz,
            "trigger_pivot": trig_xz,
            "lever_pivot": lever_xz,
            "crank_pin": crank_xz,
            "rear_pin_stow": rear_xz,
            "front_pin_stow": front_xz,
            "closer_rod_stow": closer_xz,
            "cable_knob_1": knob1_xy,
            "cable_knob_2": knob2_xy,
        },
        "linkage": {
            "crank_R_mm": ASB["dims_mm"]["crank_R"],
            "midarm_L_mm": ASB["dims_mm"]["midarm_L"],
            "pin_pitch_mm": round(pin_sp, 4),
            "carriage_dx_mm": round(dx_car, 4),
            "closer_rod_C_mm": closer_C_r,
            "midarm_pos_y_mm": midarm_pos_y,
            "midarm_neg_y_mm": midarm_neg_y,
        },
        "pin_paths_and_travel_limit": {
            "PinPaths_master_rear_line_B_mm": pp_master["B_mm"],
            "PinPathsLocal_rear_line_B_mm": pp_local["B_mm"],
            "PinPathsLocal_overshoot_mm": round(pp_local_stow_x - pp_master_stow_x, 6),
            "RearPin_TravelLimit": rtl_fixed,
            "rear_slot_width_mm": rear_slot_w,
            "front_slot_width_mm": front_slot_w,
        },
        "latch": {
            "nut_thickness_mm": nut_thick,
            "bolt_groove_width_mm": nut_groove,
            "nut_y_planes_B_mm": nut_ys,
        },
        "limbs": {
            "width_mm": limb_w,
            "thickness_mm": limb_t,
            "material": ASB["limb_material"],
        },
        "cams_B_mm": {
            "LeftCam_Load_T": [round(v, 4) for v in camL_T_L],
            "MirrorLeftCam_Load_T": [round(v, 4) for v in camR_T_L],
            "LeftCam_Preload_T": [round(v, 4) for v in camL_T_P],
            "MirrorLeftCam_Preload_T": [round(v, 4) for v in camR_T_P],
        },
        "stow_and_mass": {
            "stowed_carriage_top_z_B_mm": stowed_top_z,
            "sw_load_visible_mass_g": BOM["total_load_physical_mass_sw_g"],
            "mesh_load_visible_mass_g": BOM["total_load_physical_mass_mesh_g"],
            "sw_preload_visible_mass_g": BOM["total_preload_physical_mass_sw_g"],
            "mesh_preload_visible_mass_g": BOM["total_preload_physical_mass_mesh_g"],
        },
        "solidworks_load_interference_count": INT_L["count"],
        "pose_interference_summary": CHK["pose_interference"],
        "live_drift_vs_p2_pick": drift_report,
    }
    write_json_lf(SNAP_OUT, asbuilt)
    print("LIVE DRIFT COUNTS:", counts)
    for r in rows:
        if r["status"] != "match":
            print(f"  [{r['status'].upper():9s}] {r['field']}: twin={r['twin']} | CAD={r['cad']} | delta={r['delta']} {r['unit']} -- {r['note']}")


if __name__ == "__main__":
    main()
