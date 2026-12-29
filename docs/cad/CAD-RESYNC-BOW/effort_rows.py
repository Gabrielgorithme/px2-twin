"""CAD-RESYNC-BOW: px2_twin/effort/rows.json, rows_hand.json and geometry.json on the bow saved 12-28 and 12-29. New rows for the solid clamp, the axle in it, the chamfered
tensioner and the carriage plate's lane corner, each read from a finished solve of the saved shape (effort_src.json, written here); the parts that left the CAD stay as inactive
references. Every other row whose CAD file was saved again gets its new hash, with what the edit was and why the row still holds (or by how much it is off).

    python docs/cad/CAD-RESYNC-BOW/effort_rows.py      (idempotent; no solve)
Simulated on assumed inputs unless a row says hand."""
import json
from functools import reduce
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = "docs/cad/CAD-RESYNC-BOW/effort_src.json"
ROWS, HAND, GEOM = (REPO / f"px2_twin/effort/{n}.json" for n in ("rows", "rows_hand", "geometry"))
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
W = lambda p, d, **k: Path(p).write_text(json.dumps(d, indent=1, **k) + "\n", encoding="utf-8", newline="\n")  # noqa: E731
YIELD = "7075-T6 yield 460 MPa, standard minimum (Gabriel 12-21, one value for the build: docs/audit_next_run/material_7075.md; assumed)"
FATIGUE = "7075-T6 fatigue 338 MPa at 25 000 cycles, 0 to max (5 000 shots x 5; ledger #24, px2_twin/core/allowables.py; assumed)"
CLAMP_RX = ["^LimbClamp$", "^MirrorLimbClamp1?$", "^LimbClamp_Lower$", "^MirrorLimbClamp1_Lower$"]
BOTH, SHOTS = "shots 154 / 250 / 400 gr and dry fire: linear in the ", "bolt shots, 25 000 cycles: linear in the "


def source():
    """The few numbers the new rows read, each from its solve's own file."""
    c, a = J("docs/cad/BOW-EDITS-CAD/clamp_fe.json"), J("docs/axle_play/results.json")["cases"]
    apart = c["dry:2.0"]["corner_read_apart_from_the_pressed_patch"]
    round_, edge = apart["round and floor, tension leading"]["vm_MPa"], apart["inside the metal beside the pressed patch, compression leading"]["vm_MPa"]
    tension = c["shot:2.0"]["spots"]["floor of the bore"]["tension_MPa"]
    case = "axle 26.3|one-piece clamp, loads axle_bend|opened 0.10|mu 0.0|"
    dry, shot = a[case + "dry fire"], a[case + "190 gr shot"]
    t, p = J("docs/dryfire/parts/chamfer.json")["sub"]["cad_light"]["rear"], J("docs/cad/CARRIAGE-TOOTH-CAD/fe_final.json")
    q = p["rows"]["R"]
    s = {"label": "simulated on assumed inputs",
         "clamp": {"dry_axle_N": 4750.0, "round_dry_MPa": round_, "dent_edge_dry_MPa": edge, "shot_axle_N": 2020.0, "round_shot_tension_MPa": tension, "from": "docs/cad/BOW-EDITS-CAD/clamp_fe.json: solid clamp as drawn, R0.5 at the hole's floor, one density"},
         "axle": {"dry_axle_N": dry["F_peak_N"], "dry_MPa": dry["sigma_peak_MPa"], "shot_axle_N": shot["F_peak_N"], "shot_MPa": shot["sigma_peak_MPa"], "from": "docs/axle_play/results.json, " + case.rstrip("|")},
         "tensioner": {"Ts_N": 5050.0, "rear_MPa": t["h 0.12"][0], "rear_coarser_MPa": t["h 0.25"][0], "from": "docs/dryfire/parts/chamfer.json sub.cad_light.rear (the part as saved in his CAD)"},
         "carriage": {"hook_N": 2 * q["load_N"][0], "lane_corner_MPa": q["lane_corner"]["MPa"], "hook_notch_MPa": q["hook_notch"]["MPa"], "from": "docs/cad/CARRIAGE-TOOTH-CAD/fe_final.json rows.R: 208.7 N back and 144.0 N inward a side, two densities; hook_N is the backward pull of both sides"}}
    b, m = J("docs/fe/BOW-FINER-CHECKS/spots.json"), J("docs/cad/CAD-RESYNC-MOUNT/effort_src.json")
    old, core, u = m["mount"], b["screw"]["cut out, 0.12 mm"]["highest 0.6 mm above, +- 0.1"], b["holder"]["rim 0.25"]["fatigue_u"][0]["value"]
    s["knob"] = {"at_N_MPa": [old["knob"]["at_N_MPa"][0], [5050.0, round(b["groove"]["cut out, 0.25 mm"]["groove"][0]["value"], 1)]], "from": "docs/fe/BOW-FINER-CHECKS/spots.json: rope groove of the D18 knob, two cut-out meshes 3.4 % apart; at no load the screw's squeeze as CAD-RESYNC-MOUNT read it at the bore on a coarse mesh (reads high)"}
    s["screw_core"] = {"at_N_MPa": [old["screw_core"]["at_N_MPa"][0], [5050.0, core]], "from": "docs/fe/BOW-FINER-CHECKS/spots.json: worst of the band 0.6 mm above the nut corner, finest cut-out (655 / 649 MPa on two meshes); at no load the squeeze alone, as before"}
    s["holder"] = {"shot_clamp_N": m["holder"]["shot_clamp_N"], "shot_fatigue_u": u, "shot_fatigue_eq_MPa": round(338 * u, 1), "from": "docs/fe/BOW-FINER-CHECKS/spots.json: rim at 0.22 mm, last two meshes 1.4 % apart"}
    L = J("docs/cad/CAD-RESYNC-LAST/effort_src.json")["loads_N"]
    S, D, c, a, t = L["shot"], L["dry_fire"], s["clamp"], s["axle"], s["tensioner"]
    s["loads_N"] = L                                                               # the design table's own loads; the parts not here keep CAD-RESYNC-MOUNT's
    s["table"] = {"limb_tips": {"shot": round(c["round_shot_tension_MPa"] * S["pin"] / c["shot_axle_N"] / 338, 3), "dry_fire": round(c["dent_edge_dry_MPa"] * D["pin"] / c["dry_axle_N"] / 460, 3)},
                  "axle_pin": {"shot": round(a["shot_MPa"] * S["pin"] / a["shot_axle_N"] / 951.6, 3), "dry_fire": round(a["dry_MPa"] * D["pin"] / a["dry_axle_N"] / 3150, 3)},
                  "tensioner": {"shot": J("docs/cad/CAD-RESYNC-MOUNT/effort_src.json")["table"]["tensioner"]["shot"], "dry_fire": round(t["rear_MPa"] * D["Ts"] / t["Ts_N"] / 460, 3)},
                  "cable_anchor": {"shot": m["table"]["cable_anchor"]["shot"], "dry_fire": round(s["knob"]["at_N_MPa"][1][1] / 460, 3)},
                  "knob_screw": {"shot": round((s["screw_core"]["at_N_MPa"][0][1] + (core - s["screw_core"]["at_N_MPa"][0][1]) * S["Ts"] / 5050.0) / 1080, 3), "dry_fire": round(core / 1080, 3)},
                  "rear_holder": {"shot": round(u * S["clamp"] / s["holder"]["shot_clamp_N"], 3), "dry_fire": m["table"]["rear_holder"]["dry_fire"]}}
    W(REPO / SRC, s)
    return s


def line(name, Ts):
    a, b = J(SRC)[name]["at_N_MPa"]
    return a[1] + (b[1] - a[1]) * (Ts - a[0]) / (b[0] - a[0])


def finer(old):
    """BOW-FINER-CHECKS: the three rows its finer meshes moved; same names, same limits."""
    out = []
    for rid, name, check, tag, note in (("cableknob_m8", "knob", "rope groove of the D18 knob, screw clamped, yield", "simulated (contact solve and cut-outs, two densities 279 / 288 MPa; screw clamp 9.2 kN and friction 0.35 assumed)", "u 0.63 at 5050 N in the rope groove; the 0.65 at the largest knob's bore rim was a coarse mesh (u 0.40 there on a fine one)"),
                                        ("knob_screw_m8_core", "screw_core", old["knob_screw_m8_core"]["check"], "simulated (contact solve and cut-outs, two densities 655 / 649 MPa; screw clamp 9.2 kN and friction 0.35 assumed)", "u 0.60 at 5050 N, mostly its own tightening; 0.71 before was one coarse mesh")):
        a, b = line(name, 0.0), line(name, 5050.0)
        out.append({**old[rid], "check": check, "k": float(f"{(b - a) / 5050:.10g}"), "offset": a, "source_file": SRC, "source_key": f"{name}.at_N_MPa", "tag": tag, "note": "CAD-RESYNC-BOW: " + note + " (BOW-FINER-CHECKS)",
                    "derive": {"kind": "py_line", "module": "docs.cad.CAD-RESYNC-BOW.effort_rows", "fn": "line", "pre": [name], "post": [], "at": [0.0, 5050.0]}})
    h, r = J(SRC)["holder"], old["rear_holder_fatigue"]
    out.append({**r, "k": float(f"{h['shot_fatigue_eq_MPa'] / h['shot_clamp_N']:.7g}"), "source_file": SRC, "source_key": "holder.shot_fatigue_eq_MPa / holder.shot_clamp_N", "tag": "simulated (joint that can slip, last two densities 1.4 % apart; friction and screw pull assumed)",
                "note": "CAD-RESYNC-BOW: u 0.62 at 1608 N, 0.66 at the design case (BOW-FINER-CHECKS, Goodman), shown as u times 338 MPa", "derive": {"kind": "json_point", "stress": [SRC, ["holder", "shot_fatigue_eq_MPa"]], "load": [SRC, ["holder", "shot_clamp_N"]]}})
    return out


def row(rid, part, contract, rx, check, load, s, ld, tag, valid, note, allowable, basis, material="7075-T6", fatigue=False, bolt_only=None):
    at = lambda q: reduce(lambda v, k: v[k], q, J(SRC))  # noqa: E731
    return {"id": rid, "part": part, "contract_parts": contract, "cad_products": rx, "check": check + (", fatigue over 25 000 shots" if fatigue else ""), "load": load, "mode": "scaled",
            "k": float(f"{at(s) / at(ld):.7g}"), "n": 1.0, "stress_unit": "MPa", "allowable": allowable, "allowable_basis": basis, "material": material, "source_file": SRC,
            "source_key": f"{'.'.join(s)} / {'.'.join(ld)}", "tag": tag, "valid_for": valid, "active": True, **({"bolt_only": True} if (fatigue if bolt_only is None else bolt_only) else {}),
            "note": "CAD-RESYNC-BOW: " + note, "derive": {"kind": "json_point", "stress": [SRC, s], "load": [SRC, ld]}}


def new_rows(old):
    tips, solid = ["limb_tip_left", "limb_tip_right"], "one-piece limb clamp, R0.5 round at the floor of the axle's hole"
    ax = {k: old[k] for k in ("axle_pin_limbs", "axle_pin_limbs_fatigue")}
    beam = "simulated (beam and rod model in time, the axle's play in the solid clamp and the limbs' twist included; limb shear stiffness and damping assumed)"
    return [
        row("limbclamp_round", "limb_tips", tips, CLAMP_RX, solid + ", yield", "axle_N", ["clamp", "round_dry_MPa"], ["clamp", "dry_axle_N"], "simulated, one density (elastic-plastic contact solve of the part as drawn)",
            BOTH + "axle load", "u 0.66 at 4750 N, away from the dent the axle presses beside it (limbclamp_dent_edge)", 460.0, YIELD),
        row("limbclamp_dent_edge", "limb_tips", tips, CLAMP_RX, "one-piece limb clamp, under the edge of the dent the axle presses, 0.2 mm inside, yield", "axle_N", ["clamp", "dent_edge_dry_MPa"], ["clamp", "dry_axle_N"], "simulated, one density (elastic-plastic contact solve of the part as drawn)",
            BOTH + "axle load", "u 1.05 at 4750 N, in compression, 0.17 % strain: part of the small dent Gabriel accepted 12-23 (its middle 603 MPa, 2.7 % strain; docs/handoffs/BOW-EDITS-CAD.md)", 460.0, YIELD),
        row("limbclamp_round_fatigue", "limb_tips", tips, CLAMP_RX, solid, "axle_N", ["clamp", "round_shot_tension_MPa"], ["clamp", "shot_axle_N"], "simulated, one density (contact solve of the part as drawn; largest tension)",
            SHOTS + "axle load", "u 0.66 at the design case, 2020 N", 338.0, FATIGUE, fatigue=True),
        row("axle_pin_limbs", "axle_pin", tips, ax["axle_pin_limbs"]["cad_products"], "6 x 26.3 axle: bending between the two limbs, yield", "axle_N", ["axle", "dry_MPa"], ["axle", "dry_axle_N"], beam, BOTH + "axle load",
            "AXLE-PLAY's solve with the solid clamp (1696 MPa with the old one). Set at the dry fire: in a 190 gr shot the model reads 606 MPa where this line gives 661 (safe side)", 3150.0, ax["axle_pin_limbs"]["allowable_basis"], ax["axle_pin_limbs"]["material"]),
        row("axle_pin_limbs_fatigue", "axle_pin", tips, ax["axle_pin_limbs"]["cad_products"], "6 x 26.3 axle: bending between the two limbs", "axle_N", ["axle", "shot_MPa"], ["axle", "shot_axle_N"], beam, SHOTS + "axle load, from the 190 gr shot solved at 1814 N",
            "u 0.71 at the design case (2020 N): 606 MPa where the older model, which held the axle without play, read 526 (u 0.62). In this bow's own 190 gr shot (1361 N) u 0.48", 951.6, ax["axle_pin_limbs_fatigue"]["allowable_basis"], ax["axle_pin_limbs"]["material"], True),
        row("tensioner_rear_corner", "tensioner", [], ["^Tensioner$"], "rear corner of the arm, yield", "Ts_N", ["tensioner", "rear_MPa"], ["tensioner", "Ts_N"], "simulated (two meshes, 359 / 359 MPa)", BOTH + "cable load",
            "u 0.78 at 5050 N, the part's worst spot since the pocket under its middle is filled (TENSIONER-CHAMFER-CAD)", 460.0, YIELD),
        row("tensioner_rear_corner_fatigue", "tensioner", [], ["^Tensioner$"], "rear corner of the arm", "Ts_N", ["tensioner", "rear_MPa"], ["tensioner", "Ts_N"], "simulated (two meshes, 359 / 359 MPa)", SHOTS + "cable load", "u 0.32 at 1520 N; the knob hole's edge governs in a shot", 338.0, FATIGUE, fatigue=True),
        row("slider_lane_corner_fatigue", "carriage", ["carriage"], ["^PlateSliderV3(_M)?$"], "carriage plate, corner between its lane and its head, cocking to the rear stop, fatigue over 25 000 shots", "hook_N", ["carriage", "lane_corner_MPa"], ["carriage", "hook_N"],
            "simulated (two densities, 0.7 % apart; right plate, the left one reads 209 MPa)", "static draw with the string on the hooks (full draw to rear stop); FE solved in the rear-stop load direction, scaled by the hook force", "u 0.78 at the design load, 417 N of backward pull; the string's notch reads 152 MPa there, u 0.45 (CARRIAGE-TOOTH-CAD)", 338.0, FATIGUE, fatigue=False)]


RETIRE = {"limbclamp_slot_face": "limbclamp_dent_edge", "limbclamp_slot_face_fatigue": "limbclamp_round_fatigue", "limbclamp_cap_mouth": "limbclamp_dent_edge", "limbclamp_cap_mouth_fatigue": "limbclamp_round_fatigue",
          "limbclamp_half_bore": "limbclamp_round", "tensioner_pocket_corner": "tensioner_rear_corner", "tensioner_pocket_corner_fatigue": "tensioner_rear_corner_fatigue", "slider_notch_r15": "slider_lane_corner_fatigue"}
GONE = {"limbclamp": "the clamp of two halves, whose caps left the CAD 12-28", "tensioner": "the pocket under the plate's middle, filled 12-28 (220 MPa there at 5050 N now)", "slider": "the plate before its string tooth (CAR-W) and the 2.25 lane"}
CAM = "solved on the cam of 12-24 (docs/cad/CAM-FLOW-CAD/LeftCam_cf1.step); since then only Gabriel's dot, 4.0 x 0.6 on the string side at (-16.5, 17.5), 4 mm of metal left, its own margin 1.64 in a dry fire (docs/handoffs/FRONT-SAFE.md)"
CLAMP = "hand row on the clamp's 3.1 mm walls and its floor, the same in the one-piece clamp, whose end wall and opened mouth only help (LIMBCLAMP-ONE, LIMB-PRESS)"
ARM = "since 12-22: a ring at the crank hole, hub R5.0 -> R5.7, both holes blind (SMALL-EDITS-CAD, BOW-EDITS-CAD); "
MID = "hand row on the eyes and the shank; since 12-22: front screw out, trigger pocket's front redrawn, neck by the rear pin 0.5 thicker, R0.5 at the crank hole's outer mouth: bores and pins the same. The neck itself is solved in EAR-AND-NECK (u 0.79 snapping back in the hand)"
TRIG = "12-28 and 12-29 edits: soft edges, lower tip, web edge, all away from the "
SAME = {
    "cam_": CAM, "limbclamp_slot_wall": CLAMP, "limbclamp_exit_edge": CLAMP, "limbclamp_end_wall": CLAMP, "limb_end_face_bearing": CLAMP,
    "slider_spacer_bearing": "the spacer is 8.0 wide instead of 7.8 (CARRIAGE-TAPE-CAD): the edge it presses on is as long, the row holds",
    "r9a_": "contact on the nose, which the 12-28 edit leaves as it was: it adds two 0.3 pads in the roller's pocket (SMALL-EDITS-CAD)",
    "sear_stop_lug": "solved on the sear before the two 0.3 pads in the roller's pocket (SMALL-EDITS-CAD); solved again with them, the lug and foot read the same and the axle's bore 0.67 instead of 0.78 (docs/handoffs/SMALL-PARTS.md)",
    "trigger_sear_bore": "hand row on the sear's pivot bore; the two 0.3 pads of 12-28 are in the roller's pocket",
    "trigger_cheek": TRIG + "cheek. The release block's pin hole went 1.0 -> 1.1 in the cheek: 15 % more stress there than this row shows (SMALL-PARTS: u 0.41 -> 0.47), not the governing spot",
    "trigger_halves_bore": TRIG + "pivot bore",
    "riser_window_end": "solved on the riser before 12-27; since then the 10 mm pin's holes at the rear holder and, on 12-29, the front posts' pin holes and flat, 4 mm more metal round the pocket (POSTS-SCREWS-CAD), both away from the window's end nearest the body",
    "midarm_": MID, "crank_pin": "the pin is 24 long instead of 27, held in blind holes (SMALL-EDITS-CAD); the span between the lever plates it bends over is the same",
    "lever_arm_bending": ARM + "the scanned sections lie between them", "lever_inboard": ARM + "the least section between the holes only gains metal", "lever_crank_bore": ARM + "the ring makes the crank hole's band longer: safe side",
    "lever_pivot_bore": ARM + "1.0 mm of the 4.3 mm pivot seat is a floor now: 30 % more bearing stress than this row shows, still far under yield. The hole's edge is solved in BOW-EDITS-CAD: 402 MPa at the rear stop, u 0.87 at one node",
    "lever_pivot_pin": "the lever's own 31.4 pin since 12-28 (3x31.4 Dowel, was a 3x33): 3 mm, same steel, same arm of bending",
    "body_plate_pivot": "hand row on the 3 mm hole in the 2.0 outer plate; R0.3 on its outer edge since 12-28 (BOW-EDITS-CAD): at most 18 % more than this row shows, not governing",
    "slot_flank": "hand row on the slot's flanks, which the edits of 12-28 and 12-29 leave as they were: magnet slot, lower front pin hole, folding pocket and its rim (POSTS-SCREWS-CAD, POCKET-RIM-CAD)",
    "tensioner_hole_edge_fatigue": "solved before the 12-28 chamfers, which also break the knob holes' edges; the joint solved with them reads 277 MPa round the knob where the old part read 295 (docs/dryfire/parts/chamfer.json), so the row is on the safe side"}


def main():
    source()
    F = J("data/cad_sync/records/2026-12-29_resyncbow.json")["cad_files"]["files"]
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    new = new_rows({r["id"]: r for r in t["rows"]})
    fresh = {r["id"]: r for r in [*new, *finer({r["id"]: r for r in t["rows"]})]}
    t["rows"] = [fresh.pop(r["id"], r) for r in t["rows"]]                       # a row that keeps its name keeps its place
    t["rows"] += list(fresh.values())
    for r in t["rows"]:
        if r["id"] in RETIRE:
            r["active"] = False
            if "CAD-RESYNC-BOW" not in r["note"]:
                r["note"] = f"Reference only since CAD-RESYNC-BOW: {next(w for s, w in GONE.items() if r['id'].startswith(s))}; replaced by {RETIRE[r['id']]}. " + r["note"]
    W(ROWS, t, ensure_ascii=False)
    s = HAND.read_text(encoding="utf-8")
    HAND.write_text(s.replace("^3x33 Dowel$", "^3x31.4 Dowel$").replace("(3x33 dowel)", "(3x31.4 dowel)"), encoding="utf-8", newline="\n")
    g = json.loads(GEOM.read_text(encoding="utf-8"))
    q = g["rows"]
    for k in RETIRE:
        q.pop(k, None)
    file_of = {"limb_tips": ["Components/LimbClamp.SLDPRT", "Components/MirrorLimbClamp.SLDPRT"], "axle_pin": ["Bearings/6X25.SLDPRT", "Bearings/Mirror6X25.SLDPRT"], "tensioner": ["Components/Tensioner.SLDPRT"],
               "carriage": ["Components/PlateSliderV3.SLDPRT", "Components/PlateSliderV3_M.SLDPRT"]}
    basis = {"limb_tips": "solved on this save's STEP (docs/cad/BOW-EDITS-CAD/clamp_fe.json)", "axle_pin": "solved at 26.3 mm, the length the punch is cut to; drawn 26.2 (BOW-EDITS-CAD)",
             "tensioner": "solved on this shape (docs/dryfire/parts/chamfer.json cad_light); the bolt hold's bracket screws moved since (25 mm3 of metal more, POSTS-SCREWS-CAD), away from the arms", "carriage": "solved on this save's STEP (docs/cad/CARRIAGE-TOOTH-CAD/fe_final.json)"}
    for r in new:
        q[r["id"]] = {"parts": [{"cad": f, "sha256": F[f]["sha256"]} for f in file_of[r["part"]]], "basis": basis[r["part"]]}
    for p in q["lever_pivot_pin_bending_dowel"]["parts"]:
        p["cad"] = p["cad"].replace("3x33 Dowel", "3x31.4 Dowel")
    left = []
    for k, v in q.items():
        off = [p for p in v["parts"] if F.get(p["cad"], {}).get("sha256") != p["sha256"]]
        if off:
            why = next((w for s, w in SAME.items() if k.startswith(s)), None)
            if why is None or any(p["cad"] not in F for p in off):
                left.append(k)
                continue
            for p in off:
                p["sha256"] = F[p["cad"]]["sha256"]
            v["basis"] = why
    g["note"] = g["note"].replace("as read 2026-12-27", "as read 2026-12-29")
    W(GEOM, g)
    print(len(t["rows"]), "rows; still on an older save:", left)
    for r in new:
        print(r["id"], r["k"], r["allowable"])


if __name__ == "__main__":
    main()
