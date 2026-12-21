"""FE-COCK post-processing, no solving: spot table against the effort rows, manifest.d/FE-COCK.json, export-all.

Reads docs/fe/cocking/fe_cock_results.json (written by fe_cock.py from the checkpointed Winder solves) and
docs/fe/cocking/ckpt.json. Registers only studies that are finished.

Usage:
    python docs/fe/cocking/export_cock.py [--no-export]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.core.allowables import SY_7075_MPA  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE / "fe_cock_results.json"
MANIFEST_D = REPO / "data" / "fe_fields" / "manifest.d" / "FE-COCK.json"
SRC = "FE-COCK (docs/fe/cocking/fe_cock.py)"
GAP_TOL_PCT = 15.0
SPACER_FIELD_OK = False  # see manifest_entries: the CAR-W SliderSpacer field fails the twin peak check on 12-07_final
MESH_SET_HAS_CARW_SPACER = True  # FE-EXPORT flipped it with p2_pick (px2_2026-12-07_final). CAR-W carriage (spacer + PlateSliderV3 L/R): flip to True once p2_pick maps onto px2_2026-12-07_final
DMESH_BUDGET_NOTE = (
    "twin-vertex field: its display mesh passes the self-checks on px2_2026-12-07_final, but with the 13 "
    "display meshes FE-EXPORT first turned on the FE-TEX self-test FE-on/off sample-step ratio read 1.51 (limit 1.15), so it stays on the twin vertices as on main (FE-COCK decision 12, FE-EXPORT Decision 12)"
)


def _rows() -> dict:
    out = {}
    for f in ("rows.json", "rows_hand.json"):
        d = json.loads((REPO / "px2_twin" / "effort" / f).read_text(encoding="utf-8"))
        for r in d["rows"] if isinstance(d, dict) else d:
            out[r["id"]] = dict(r, file=f)
    return out


# (study, spot, row id, channel at that study, how the spot is read, note on what differs)
COMPARE = [
    ("outplate_v2_rear_stop_e40", "lever_pivot_bore", "body_plate_pivot_bore_bearing", "midarm_N",
     "row: cos-peak bearing pressure; FE: von Mises max in a 2.3 mm ring round the bore"),
    ("outplate_v2_rear_stop_e40", "slot_flank_front", "slot_flank_front", "slot_front_N",
     "row: even split on four plates; FE: share 0.5 per OutPlateV2 (bound), patch load on the flank"),
    ("outplate_v2_rear_stop_e40", "slot_flank_rear", "slot_flank_rear", "slot_rear_N",
     "row: even split on four plates; FE: share 0.5 per OutPlateV2 (bound), patch load on the flank"),
    ("plateslider_carw_L_rear_stop_e40", "notch_r15_seat", "slider_notch_r15", "hook_N",
     "row: STR-16 notch of the pre-CAR-W plate; FE: CAR-W tooth seat round R1.5"),
    ("plateslider_carw_R_rear_stop_e40", "notch_r15_seat", "slider_notch_r15", "hook_N",
     "row: STR-16 notch of the pre-CAR-W plate; FE: CAR-W tooth seat round R1.5"),
    ("sliderspacer_carw_preload_e40", "contact_faces", "slider_spacer_bearing", "hook_N",
     "row: edge bearing of the pre-CAR-W spacer under the plate pivot; FE: CAR-W clamped block, max preload + joint moment"),
    ("platearm_hand_peak_e40", "arm_outboard_bending", "lever_arm_bending", "hand_N", "hand-force bending, worst section"),
    ("platearm_rear_stop_e40", "arm_inboard_axial", "lever_inboard_axial", "midarm_N", "row: C/(2 A_min) mean"),
    ("platearm_rear_stop_e40", "crank_bore", "lever_crank_bore_bearing", "midarm_N", "row: cos-peak bearing"),
    ("platearm_rear_stop_e40", "pivot_bore", "lever_pivot_bore_bearing", "midarm_N", "row: cos-peak bearing"),
    ("midarm_v2_rear_stop_e40", "midarm_shank", "midarm_shank", "midarm_N", "row: straight-beam, worst station"),
    ("midarm_v2_rear_stop_e40", "rear_eye", "midarm_rear_eye_bearing", "midarm_N", "row: cos-peak bearing"),
    ("midarm_v2_rear_stop_e40", "crank_eye", "midarm_crank_eye_bearing", "midarm_N", "row: cos-peak bearing"),
]


def channel_value(loads: dict, study: str, channel: str) -> float:
    lc = loads["hand_peak_E40"] if "hand_peak" in study else loads["rear_stop_E40"]
    return {"midarm_N": lc["C_N"], "hand_N": lc["hand_N"], "hook_N": lc["F_N"],
            "slot_front_N": abs(lc["N1_N"]), "slot_rear_N": abs(lc["N2_N"])}[channel]


def spot_table(res: dict) -> list[dict]:
    rows = _rows()
    out = []
    for study, spot, rid, ch, note in COMPARE:
        s = res["solves"].get(study)
        if not s or spot not in s.get("spots", {}):
            continue
        row = rows[rid]
        load = channel_value(res["loads"], study, ch)
        hand = row["k"] * load ** row.get("n", 1.0)
        fe_v = s["spots"][spot]["vm_MPa"]
        gap = 100.0 * (fe_v - hand) / hand
        out.append(dict(study=study, spot=spot, row=rid, row_file=row["file"], channel=ch, load_N=round(load, 2),
                        row_MPa=round(hand, 2), fe_MPa=fe_v, gap_pct=round(gap, 1), allowable_MPa=row["allowable"],
                        allowable_name=row.get("allowable_basis", ""), fe_u=round(fe_v / row["allowable"], 4),
                        over_15pct=abs(gap) > GAP_TOL_PCT, note=note))
    return out


# a masked region that is not a sharp CAD corner: the faceted 12-04 GLB flank does not converge (+7.0 %), the STEP
# solve with real radii does (+0.13 %, 137.86 MPa): the mask hides a facet artefact, not a singularity
NC_LABEL = {
    "outplate_v2_glb_rear_stop_e40": (
        "rear slot flank (slot pin N1 patch, bound share 0.5), faceted 12-04 GLB: two-density change {c} % from the "
        "GLB facets, not a CAD corner",
        "masked on the twin-part field only because the faceted GLB flank does not converge; the STEP solve "
        "outplate_v2_rear_stop_e40 (33468b247a7614d1, real radii) converges here (+0.13 %) at 137.86 MPa, u 0.50, "
        "SF 2.00: that is the governing finite peak of OutPlateV2"),
}


def _nc(s: dict, part: str) -> list[dict]:
    if s.get("converged") is not False:
        return []
    import numpy as np
    from tools.fe.twin import part_mesh
    V = np.asarray(part_mesh(part, merged=False).vertices, float)
    d_near = float(np.linalg.norm(V - np.asarray(s["peak_at_B"]), axis=1).min())
    rad = round(max(1.0, d_near + 0.5), 2)  # the twin GLB may predate the STEP (no vertex within 1 mm)
    where = f"{s['name']} peak (sharp CAD corner: two-density change {s['change_pct']} %)"
    note = "singular sharp corner, value grows with refinement: not a finite stress"
    if s["name"] in NC_LABEL:
        w, note = NC_LABEL[s["name"]]
        where = f"{s['name']} peak, " + w.format(c=s["change_pct"])
    return [{"where": where,
             "at_B": s["peak_at_B"], "radius_mm": rad, "values_MPa": [p for p in (s.get("peaks_by_pass") or [])],
             "note": note}]


def manifest_entries(res: dict) -> list[dict]:
    L = res["loads"]
    rs, hp = L["rear_stop_E40"], L["hand_peak_E40"]
    sv = res["solves"]
    ents = []

    def add(study, part, load_case, load, allowable, aname, scaling, mirror_parts=(), mismatch=None, extra=None):
        s = sv.get(study)
        if not s:
            return
        e = dict(part=part, fe_key=s["key"], body=0, load_case=load_case, case_group="latched", load=load,
                 allowable_MPa=allowable, allowable_name=aname, source=f"{SRC}, {study}", scaling=scaling,
                 not_converged=_nc(s, part))
        if mirror_parts:
            e["mirror_parts"] = list(mirror_parts)
        if extra:
            e.update(extra)
        if mismatch:
            e["allow_cad_mismatch"] = True
            e["cad_mismatch_note"] = mismatch
        ents.append(e)

    def lin(channel, ref, src, other=None, ratio=None, note=""):
        return {"mode": "linear", "channel": channel, "ref_load_N": float(ref), "ref_source": src,
                "ratio_check": ({"other_channel": other, "ref_ratio": float(ratio), "tol": 0.15} if other else None),
                "valid_u_max": 1.0, "note": note}

    src_rs = "carriage_statics p2_pick rear stop, E35 x 40/35 (FE-COCK)"
    op = "outplate_v2_glb_rear_stop_e40" if "outplate_v2_glb_rear_stop_e40" in sv else "outplate_v2_rear_stop_e40"
    add(op, "SliderBody_OutPlateV2#1", "latched_rear_stop_E40_cock",
        f"lever pivot reaction {rs['R_piv_N'] / 2:.1f} N per plate, slot pins N1 {rs['N1_N']:.1f} / N2 {rs['N2_N']:.1f} N "
        "at share 0.5 per plate with mu 0.2; E40 rear stop", SY_7075_MPA, "7075-T6 Sy 460 MPa (rows_hand.json)",
        lin("midarm_N", rs["C_N"], src_rs, "slot_front_N", abs(rs["N1_N"]) / rs["C_N"],
            "pivot reaction scales with the midarm force C; ratio_check watches N1/C"),
        mirror_parts=["MirrorSliderBody_OutPlateV2#1"],
        extra=({"field_note": "field from the twin-part solve (same loads/supports); reference numbers from the "
                              "STEP solve outplate_v2_rear_stop_e40 (33468b247a7614d1, real radii, 137.9 MPa converged)",
                "peak_to_nearest_vertex": "fe_node",
                "display_mesh": False,
                "display_mesh_note": "drawn on the twin vertices: a 2 x 14.5k-triangle display mesh pushed the FE-TEX "
                                     "self-test FE-on/off sample-step ratio from 1.116 (main) to 1.112-1.155 against "
                                     "its 1.15 limit (FE-COCK decision 12)",
                "governing_peak_note": "OutPlateV2 governing finite peak 137.86 MPa on the rear slot flank, u 0.50, SF 2.00 "
                                       "(STEP solve 33468b247a7614d1, converged +0.13 %, slot-pin bound share 0.5)",
                "peak_note": "pivot-bore peak 119.1 MPa (the field's highest value outside the masked rear slot flank, "
                             "not the part's governing peak) sits 0.13 mm inside the pivot-bore wall below the y 12.5 "
                             "face; the stress is a through-thickness plateau (116.8 at that face vertex, 117.5 on the far "
                             "face): the FE peak is carried onto its nearest face vertex (+2.0 %, conservative)"}
               if op != "outplate_v2_rear_stop_e40" else
               {"display_mesh": False,
                "display_mesh_note": "FE on SliderBody_OutPlateV2.step (real radii); its surface lies up to 1.0 mm from "
                                     "the faceted 12-04 GLB, over the 0.1 mm dmesh limit: GLB-vertex field only"}))
    mm_carw = ("px2_2026-12-04 GLB carries the pre-CAR-W carriage; FE is the CAR-W STEP (PX2_2026-12-05_b), "
               "the same part as px2_2026-12-07_final: re-export there when p2_pick flips (FE-EXPORT)")
    for side, part in (("L", "PlateSliderV3#1"), ("R", "PlateSliderV3_M#1")) if MESH_SET_HAS_CARW_SPACER else ():
        # the 12-04 GLB carries the pre-CAR-W plate (3 coincident nodes): register with the CAR-W spacer at FE-EXPORT
        add(f"plateslider_carw_{side}_rear_stop_e40", part, "latched_rear_stop_E40_cock",
            f"tooth seat Fx {rs['Fx_plate_N']:.1f} N forward, Fy {rs['Fy_inward_plate_N']:.1f} N inward per side; E40 rear stop",
            SY_7075_MPA, "7075-T6 Sy 460 MPa (rows.json)",
            lin("hook_N", rs["F_N"], src_rs, note="tooth load is the string on the hooks per side"),
            # FE-EXPORT: the CAR-W STEP is the px2_2026-12-07_final plate (max vertex-to-FE 0.044 mm): no mismatch flag,
            # the peak sits 0.26-0.27 mm inside the wall below a face (fe_node, never lowers a value). Its display mesh
            # passes the self-checks but stays off (FE-EXPORT Decision 12: FE-TEX sample-step budget, as decision 12 here)
            extra={"peak_to_nearest_vertex": "fe_node", "display_mesh": False, "display_mesh_note": DMESH_BUDGET_NOTE})
    # The CAR-W SliderSpacer (|y| <= 3.90) cannot be mapped on px2_2026-12-04 (old spacer |y| <= 8.10, median vertex
    # distance 4.2 mm > the 2 mm mismatch limit): register it with FE-EXPORT, when p2_pick moves to 12-07_final.
    # FE-EXPORT (12-09): on px2_2026-12-07_final the spacer field maps (max vertex-to-FE 0.028 mm) but its twin peak
    # reads -12.8 % (FE peak 204.0 MPa 0.73 mm from the nearest vertex, element 0.14 mm: no projection applies), so it
    # fails the field check; it is not registered until Gabriel tags it approximate (DESIGN_LOCK 3) or a twin-part solve
    if MESH_SET_HAS_CARW_SPACER and SPACER_FIELD_OK:
        add("sliderspacer_carw_preload_e40", "SliderSpacer#1", "latched_preload_E40_cock",
            "M2.5 max preload 1490 N + joint moment of the E40 rear-stop tooth load (CAR-W spacer_joint, bound)",
            SY_7075_MPA, "7075-T6 Sy 460 MPa (rows.json)",
            {"mode": "none", "channel": "hook_N", "note": "preload-dominated (1490 N constant): baked at E40 rear stop"},
            mismatch=mm_carw)
    mm_step = "FE on the PX2_2026-12-05_b STEP; px2_2026-12-04 GLB differs (re-export on px2_2026-12-07_final at FE-EXPORT)"
    add("platearm_rear_stop_e40", "PlateArm#1", "latched_rear_stop_E40_cock",
        f"midarm pull C/2 {rs['C_N'] / 2:.1f} N on the crank bore, hand {rs['hand_N'] / 2:.1f} N per plate; E40 rear stop",
        SY_7075_MPA, "7075-T6 Sy 460 MPa (rows_hand.json)",
        lin("midarm_N", rs["C_N"], src_rs, "hand_N", rs["hand_N"] / rs["C_N"], "midarm pull governs; ratio watches hand/C"),
        mismatch=mm_step)
    add("platearm_m_hand_peak_e40", "PlateArm_ M#1", "latched_hand_peak_E40_cock",
        f"midarm pull C/2 {hp['C_N'] / 2:.1f} N, hand {hp['hand_N'] / 2:.1f} N per plate; E40 hand peak",
        SY_7075_MPA, "7075-T6 Sy 460 MPa (rows_hand.json)",
        lin("hand_N", hp["hand_N"], "carriage_statics p2_pick hand peak, E35 x 40/35 (FE-COCK)", "midarm_N",
            hp["C_N"] / hp["hand_N"], "hand-force bending; ratio watches C/hand"), mismatch=mm_step)
    # PlateArm#1 hand peak: the STEP field misses the field self-check by 5.25 % > 5 % at a coincident node and the
    # twin-part re-mesh fails in gmsh (wrong boundary topology); PlateArm#1 keeps its rear-stop field, the hand-peak
    # field is shown on PlateArm_ M#1 (L/R +1.5 %). Registered only once a twin-part solve exists.
    pa = "platearm_glb_hand_peak_e40"
    add(pa, "PlateArm#1", "latched_hand_peak_E40_cock",
        f"midarm pull C/2 {hp['C_N'] / 2:.1f} N, hand {hp['hand_N'] / 2:.1f} N per plate; E40 hand peak",
        SY_7075_MPA, "7075-T6 Sy 460 MPa (rows_hand.json)",
        lin("hand_N", hp["hand_N"], "carriage_statics p2_pick hand peak, E35 x 40/35 (FE-COCK)", "midarm_N",
            hp["C_N"] / hp["hand_N"], "hand-force bending; ratio watches C/hand"), mismatch=mm_step)
    for study, part in (("midarm_v2_rear_stop_e40", "PlateMidarmV2#1"), ("midarm_v2_m_rear_stop_e40", "PlateMidarmV2_M#1")):
        # FE-EXPORT: on px2_2026-12-07_final the GLB sits on the STEP (max 0.38-0.41 mm, no mismatch flag); both peaks lie
        # inside the wall between coarse vertices (-25.8 % / -16 %): carried onto their nearest FE-node vertex (fe_node)
        add(study, part, "latched_rear_stop_E40_cock",
            f"midarm link tension C/2 {rs['C_N'] / 2:.1f} N per plate along the pin line; E40 rear stop",
            SY_7075_MPA, "7075-T6 Sy 460 MPa (rows_hand.json)",
            lin("midarm_N", rs["C_N"], src_rs, note="two-force link: scales with C"), mismatch=mm_step,
            extra={"peak_to_nearest_vertex": "fe_node"})
    return ents


def main():
    res = json.loads(RES.read_text(encoding="utf-8"))
    res["comparison"] = spot_table(res)
    RES.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    for c in res["comparison"]:
        print(f"{c['study']:34s} {c['spot']:22s} {c['row']:30s} row {c['row_MPa']:7.1f}  FE {c['fe_MPa']:7.1f}  "
              f"gap {c['gap_pct']:+6.1f} %  u {c['fe_u']:.3f}")
    ents = manifest_entries(res)
    MANIFEST_D.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_D.write_text(json.dumps({"entries": ents}, indent=1), encoding="utf-8", newline="\n")
    print(f"{len(ents)} entries -> {MANIFEST_D.relative_to(REPO)}")
    if "--no-export" not in sys.argv:
        from tools.fe import twin
        out = twin.export_all()
        print(json.dumps({k: out[k] for k in ("mesh_set", "exported", "total")}, indent=1))


if __name__ == "__main__":
    main()
