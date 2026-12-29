"""CAD-RESYNC-BOW: the twin's stress pictures after the 12-28 and 12-29 edits. New here: the solid limb clamp, the chamfered Tensioner and the two carriage plates and the slotted bush, each a solve of the
saved shape. The knobs and rear holders keep their solves (same shape, drawn with a finer mesh). Every other part edited since its solve keeps its picture, marked "older shape".

    python docs/cad/CAD-RESYNC-BOW/fields.py entries      -> data/fe_fields/manifest.d/CAD-RESYNC-BOW.json (older entries stay in their files, superseded)
    python docs/cad/CAD-RESYNC-BOW/fields.py plate        -> the inner plates' entry in FE-MOVE.json (after plate_solve.py and plate_stations.py)
    python docs/cad/CAD-RESYNC-BOW/fields.py shapes       -> field_shapes.json (after the export)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import field_shape as F  # noqa: E402
from tools.fe.case import settings  # noqa: E402
from tools.fe.twin import manifest_entries  # noqa: E402

TASK, SET, NEXT = "CAD-RESYNC-BOW", "px2_2026-12-29", "BOW-FIELDS"
MAN = REPO / f"data/fe_fields/manifest.d/{TASK}.json"
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
SY, FAT = (460.0, "7075-T6 Sy 460 MPa (rows.json)"), (338.0, "7075-T6 fatigue 338 MPa, 25 000 cycles (px2_twin/core/allowables.py)")
NEW = {"LimbClamp": "docs/cad/BOW-EDITS-CAD/LimbClamp_cad.step", "Tensioner": "docs/cad/CAD-RESYNC-BOW/steps/Tensioner.step", "PlateSliderV3": "docs/cad/CAD-RESYNC-BOW/steps/PlateSliderV3.step"}
PIN_END = [{"where": "strip where the pin's end presses the hole's wall", "at_B": [7.5, 4.5, 6.35], "radius_mm": 1.25,      # in the post's own solve frame
            "note": "line contact: reads higher the finer the mesh (171 to 234 MPa here). Judged in the yielding cut-out: a mark under 0.1 mm deep, accepted by Gabriel 12-28; 179 MPa, u 0.65, 0.2 mm beside it (docs/handoffs/RETAINER-FLAT.md)"}]
GONE = "FrontLimbHolder"                                   # 4 mm of 6061 in its solve, 6 mm of 7075 in his CAD: neither its shape nor its limit says anything of today's part
WHY = "solved on the part before the edits of 12-28 and 12-29; replaced by the entry below (CAD-RESYNC-BOW)"
PRESS = "contact pressure under the axle, all compression: the accepted mark, not judged on von Mises (docs/handoffs/BOW-EDITS-CAD.md)"
MID = "since 12-28 the trigger pocket's front is redrawn, the front screw is gone and the neck is 0.5 mm thicker; neck judged in docs/handoffs/EAR-AND-NECK.md"
ARM = "since 12-28 a ring at the crank hole, a bigger hub and blind holes; hinge hole judged in docs/cad/BOW-EDITS-CAD/arm_fe.json (u 0.87 at one node at the rear stop)"
OUTER = "since 12-28 a leftover circle, the hinge hole's edge round 0.3 and the lower front pin's hole (0.2 % of the metal)"
OLDER = {"LeftCam": "Gabriel's dot, 4.0 x 0.6 on the string side, since 12-28 (0.1 % of the metal, away from the grooves; its own margin 1.64 in a dry fire)",
         "SliderBody_OutPlateV2": OUTER, "PlateArm": ARM, "PlateArm_ M": ARM, "PlateMidarmV2": MID, "PlateMidarmV2_M": MID,
         "ArmSpacer": "magnet pocket 2.2 deep instead of 2.8 since 12-28; 2 MPa in it",
         "Sear": "0.3 mm pads inside the roller's pocket since 12-28; solved with them, the axle's bore falls from u 0.78 to 0.67, the highest spot stays 0.77 (docs/handoffs/SMALL-PARTS.md)",
         "TriggerLeft": "lower tip, front corner and web edge redrawn 12-28 and 12-29, away from the pin's cheek", "TriggerRight": "lower tip, front corner and web edge redrawn 12-28 and 12-29, away from the pin's cheek"}
older = lambda name: OLDER.get(name) or OLDER.get(name.removeprefix("Mirror")) or OLDER.get(name.replace("Right", "Left"))  # noqa: E731


def place(part, off, i=0):
    """rotate_B and translate_B that put a solve made in the part's own frame (shifted by off) where the CAD read has the part."""
    t = np.array(J("data/cad_sync/records/2026-12-29_resyncbow.json")["parts"][part]["instances"][i]["transform"], float)
    u, _, v = np.linalg.svd(t[:9].reshape(3, 3).T)
    R = u @ v
    assert np.linalg.det(R) > 0 and np.abs(R - t[:9].reshape(3, 3).T).max() < 1e-4
    return {"rotate_B": {"R": R.round(9).tolist(), "about": [0.0, 0.0, 0.0], "fit": "the part's place in the CAD read data/cad_sync/records/2026-12-29_resyncbow.json (exact, not fitted)"},
            "translate_B": (t[9:12] - R @ np.array(off)).round(6).tolist()}


def limb_root():
    """Limb posts, front holders and riser halves on their shapes of 12-29 (limb_root_solve.py)."""
    d = J(f"docs/cad/{TASK}/limb_root.json")
    S, Q = d["solves"], d["loads"]
    M, K = np.diag([1.0, -1.0, 1.0]), np.diag([1.0, 1.0, -1.0])
    p = place("TopCylLimbRetainer", [-7.6398, 20.1509, -(5.6562 - 2.5 + 0.0005)])     # its solve: post axis at 0, x along the limb, y towards it
    Rs, ts = np.array(p["rotate_B"]["R"]) @ np.array([[0, 1.0, 0], [-1, 0, 0], [0, 0, 1]]), np.array(p["translate_B"])

    def spot(my, mz):                                                              # left/right about y -0.05, upper/lower about the riser web's middle, z 23.4
        m = (M if my else np.eye(3)) @ (K if mz else np.eye(3))
        return {**({"mirror_y": True} if my else {}), **({"mirror_z": 0.0} if mz else {}), "rotate_B": {"R": (m @ Rs @ m).round(9).tolist(), "about": [0.0, 0.0, 0.0], "fit": p["rotate_B"]["fit"]},
                "translate_B": (m @ ts + [0, -0.1 if my else 0.0, 46.8 if mz else 0.0]).round(6).tolist()}
    out, case = [], {"latched": ("latched", "bow latched"), "shot": ("shot_peak", "design shot (190 gr, limb E 37)"), "dry": ("dry_fire", "one dry fire")}
    scale = lambda q, why: {"mode": "none", "channel": "clamp_N", "ref_load_N": 2.0 * q["limb_end"], "ref_source": f"docs/cad/{TASK}/limb_root.json", "valid_u_max": 1.0, "note": why}  # noqa: E731
    for w, name, right in (("top", "TopCylLimbRetainer", "TopCylLimbRetainer#2"), ("bottom", "BottomCylLimbRetainer", "BottomCylLimbRetainer#2")):
        for k, (group, event) in case.items():
            c = next(c for c in (f"post_{w}_{k}_b", f"post_{w}_{k}_a") if c in S)
            out.append({"part": f"{name}#1", **spot(False, w == "bottom"), "body": 0, "fe_key": S[c]["key"], "load_case": f"{k}_{Q[k]['post']:.0f}N_pins", "case_group": group,
                        "allowable_MPa": 276.0 if k == "dry" else 264.0, "allowable_name": "6061-T6 yield 276 MPa" if k == "dry" else "6061-T6, 25 000 cycles, 264 MPa (assumed)",
                        "load": f"limb's push {Q[k]['post']:.0f} N on the crown, {event}, hardest cushion (assumed); M5 at 5 kN",
                        "source": f"docs/cad/{TASK}/limb_root_solve.py {c}: contact on two pins, no friction, on the saved part; " + ("two densities" if c.endswith("_b") else "one density")
                        + ". The strip under 0.1 mm deep where the pin's end presses, which Gabriel accepted on 12-28, is marked, not judged here (docs/handoffs/POST-ONE-KIND.md)",
                        "scaling": scale(Q[k], "contact: solved at this push only"), "not_converged": PIN_END, "peak_to_nearest_vertex": "bore_wall", "display_mesh": False, "display_mesh_note": "twin-vertex field",
                        "mirror_parts": [{"part": right, **spot(True, w == "bottom")}]})
    f = S["front"]
    for k, (group, event) in case.items():
        out.append({"part": "FrontLimbHolder#1", **place("FrontLimbHolder", [0, 0, 0]), "body": 0, "fe_key": f["key"], "load_case": f"{k}_{f['push_per_cushion_N']}N_6mm", "case_group": group,
                    "allowable_MPa": SY[0], "allowable_name": SY[1], "load": f"{f['push_per_cushion_N']} N on each cushion, the worst of full draw, shot and dry fire (this load's own: {Q[k]['cushion']} N), hardest cushion (assumed); two M4 at 2.69 kN",
                    "source": f"FEWER-SCREWS' contact solve of this shape ({f['source']}, docs/fe/fewer_screws/front_results.json), a quarter completed by its mirror images; two densities, {f['peak_vm_MPa']:.0f} and 388 MPa at the hole's edge. "
                    "Judged on yield: most of it is the screws' steady squeeze; 25 000 shots between rest and here u 0.50 (hand)",
                    "scaling": scale(Q[k], "contact and tightened screws: solved at this push only"), "not_converged": [], "display_mesh": False, "display_mesh_note": "twin-vertex field", "peak_to_nearest_vertex": "bore_wall",
                    "mirror_parts": [{"part": "FrontLimbHolder#2", **place("FrontLimbHolder", [0, 0, 0], 1)}]})
    for k, (group, event) in case.items():
        q, c = Q[k], S[f"riser_{k}"]
        al, name = SY if k == "dry" else FAT
        out.append({"part": "RiserLeft#1", "body": 0, "fe_key": c["key"], "load_case": f"{k}_E37_pins", "case_group": group, "allowable_MPa": al, "allowable_name": name,
                    "load": f"{event}, per limb: post {q['post']:.0f} N, along the limb {q['limb_end']} N, rear holder {q['rear']} N, cushion {q['cushion']} N; hardest cushion (assumed)",
                    "source": f"docs/cad/{TASK}/limb_root_solve.py riser_{k}: his RiserLeft of 12-29 alone, linear, pins pressing their holes without friction; {'two densities, ' + format(c['change_pct'], '+.1f') + ' %' if c['change_pct'] is not None else 'one density'}. "
                    "Left out: the M5's and M4s' own squeeze. At the front pin's hole the judged value is the contact solve's (309 MPa, u 0.67, dry fire, docs/handoffs/RETAINER-FLAT.md)",
                    "scaling": scale(q, "the pushes don't grow together: shown at this load only"), "not_converged": [], "display_mesh": False, "display_mesh_note": "twin-vertex field", "peak_to_nearest_vertex": "bore_wall",
                    "mirror_parts": [{"part": "RiserRight#1", "mirror_y": True, "mirror_y0": -0.05}]})
    return out


def entries():
    c, t, p = J(f"docs/cad/{TASK}/clamp_solve.json"), J(f"docs/cad/{TASK}/tensioner_solve.json"), J("docs/cad/CARRIAGE-TOOTH-CAD/fe_final.json")["rows"]
    off = [0.0, 0.1, 0.0]                                # the clamp solve's part sits 0.1 up in y of the drawn one
    up, K = place("LimbClamp", off), np.diag([1.0, 1.0, -1.0])

    def lower(m, dy):                                    # his Lower configuration is the upper clamp's mirror image about z 23.4007 (0.03 mm on the meshes), not the same part turned
        S = m @ K
        return {"mirror_z": 0.0, "rotate_B": {"R": (S @ np.array(up["rotate_B"]["R"]) @ S).round(9).tolist(), "about": [0.0, 0.0, 0.0], "fit": "the upper clamp's place, mirrored about z 23.4007" + (" and y -0.05" if dy else "")},
                "translate_B": (S @ np.array(up["translate_B"]) + [0.0, dy, 46.8014]).round(6).tolist()}
    clamp = {"part": "LimbClamp#1", **up, "body": 0, "fe_key": c["key"], "load_case": "shot_190gr_E37_axle2020_solid", "case_group": "shot_peak",
             "allowable_MPa": FAT[0], "allowable_name": FAT[1], "load": "axle 2020 N in the design shot (190 gr, limb E 37)",
             "source": "BOW-EDITS-CAD's contact solve of the one-piece clamp as saved in his CAD, solved again with a finer mesh over the hole (docs/cad/CAD-RESYNC-BOW/clamp_solve.py). Largest tension at the hole's floor 210 MPa here, 223 in the first solve, which is the one judged (u 0.66)",
             "scaling": {"mode": "none", "channel": "axle_N", "ref_load_N": 2020.0, "ref_source": "docs/ballistics/cord/loads.json", "valid_u_max": 1.0, "note": "the axle presses on a small patch that grows with the load: solved at 2020 N only"},
             "not_converged": [{"where": w, "at_B": q, "radius_mm": r, "note": n} for w, q, r, n in (
                 ("the patch the axle presses at its hole's floor", [11.5, -5.5, -9.9], 3.0, PRESS), ("the patch the axle presses, far edge", [13.0, -7.4, -9.8], 1.7, PRESS), ("the hole's mouth, where the bent axle presses", [8.6, -9.9, -16.0], 2.8, PRESS),
                 ("the solve's own hold at the outer corner (not a real load)", [19.0, -5.2, -16.6], 3.2, "a small ball is kept from drifting there; nothing on the crossbow does"))],
             "display_mesh": False, "display_mesh_note": "twin-vertex field", "peak_to_nearest_vertex": "fe_node",
             "mirror_parts": [{"part": "LimbClamp_Lower#1", **lower(np.eye(3), 0.0)}, {"part": "MirrorLimbClamp#1", "mirror_z": 0.0, **place("MirrorLimbClamp", off)},
                              {"part": "MirrorLimbClamp1_Lower#1", "mirror_y": True, **lower(np.diag([1.0, -1.0, 1.0]), -0.1)}]}
    out = [clamp]
    joint = [{"where": f"knob joint ({i} of 3), {'+' if s > 0 else '-'}y side", "at_B": [-189.5, (38.55 if s > 0 else -38.65), z], "radius_mm": 12.0, "note": "the arm alone: the screw's steady squeeze round the hole is not in this solve; judged in docs/dryfire/parts/knob_edge.json (25 000 shots, u 0.44)"}
             for i, z in enumerate((9.0, 14.0, 19.0), 1) for s in (1, -1)]
    held = [{"where": f"edge of the held face, {s}y side", "at_B": [-230.54, y, 22.0], "radius_mm": 2.0, "note": "the model holds the arm's root rigidly at the handle: a mark of the hold, not a stress of the part"} for s, y in (("+", 10.5), ("-", -10.6))]
    for n, (lc, group, load, (al, name)) in {"shot": ("shot_190gr_1416N_chamfer", "shot_peak", "cable 1416 N, direction [0.753, 0.658], the design shot (190 gr, limb E 37)", FAT),
                                             "latched": ("latched_580N_chamfer", "latched", "cable 580 N, direction [0.904, 0.427], bow latched", FAT),
                                             "dry": ("dry_fire_5050N_chamfer", "dry_fire", "cable 5050 N, direction [0.753, 0.658], one dry fire (rule 28)", SY)}.items():
        src = f"the arm alone, linear, on his part of 12-29, docs/cad/{TASK}/tensioner_solve.py {n}; one density"
        if n == "dry":
            src += f". Rear corner {t[n]['max_vm_MPa']['rear corner']:.0f} MPa here, 359 in the contact solve of the whole joint on two meshes, which is the one judged (u 0.78, docs/dryfire/parts/chamfer.json)"
        out.append({"part": "Tensioner#1", "sym_y": -0.05, "body": 0, "fe_key": t[n]["key"], "load_case": lc, "case_group": group, "allowable_MPa": al, "allowable_name": name, "load": load + "; solved on the arm alone", "source": src,
                    "scaling": {"mode": "linear", "channel": "Ts_N", "ref_load_N": t[n]["Ts_N"], "ref_source": f"docs/cad/{TASK}/tensioner_solve.json", "ratio_check": None, "valid_u_max": 1.0, "note": "linear elastic, away from the knob joint"},
                    "not_converged": joint + held, "display_mesh": False, "display_mesh_note": "Half model (cut at y -0.05): the twin-vertex field is drawn on both halves, as for the fields it replaces.", "peak_to_nearest_vertex": "bore_wall"})
    for part, k, dy in (("PlateSliderV3#1", "L", 0.1), ("PlateSliderV3_M#1", "R", -0.1)):
        q = p[k]
        out.append({"part": part, "translate_B": [0.0, dy, 0.0], "body": 0, "fe_key": q["key"], "load_case": "latched_rear_stop_E37_tooth", "case_group": "latched", "allowable_MPa": FAT[0], "allowable_name": FAT[1],
                    "load": "string on the tooth, 208.7 N back and 144.0 N inward per side; rear stop, limb E 37",
                    "source": f"CARRIAGE-TOOTH-CAD: the plate as saved 12-29, docs/cad/CARRIAGE-TOOTH-CAD/fe_final.json {k}, two densities; lane corner {q['lane_corner']['MPa']:.0f} MPa, u {q['lane_corner']['u']:.2f}",
                    "scaling": {"mode": "linear", "channel": "hook_N", "ref_load_N": 2 * q["load_N"][0], "ref_source": "docs/cad/CARRIAGE-TOOTH-CAD/fe_final.json", "ratio_check": None, "valid_u_max": 1.0, "note": "tooth load is the string on the hooks per side"},
                    "not_converged": [], "display_mesh": False, "display_mesh_note": "drawn on the twin's own vertices, as the field it replaces", "peak_to_nearest_vertex": "fe_node"})
    old, q = next(e for e in J("data/fe_fields/manifest.d/FE-KNOB.json")["entries"] if e["part"] == "EccentricBush#1"), J(f"docs/cad/{TASK}/bush_solve.json")
    out.append({**old, "fe_key": q["key"], "load_case": "trigger_overtravel_45N_bush_slot", "not_converged": [], "peak_to_nearest_vertex": "fe_node",
                "source": f"docs/cad/{TASK}/bush_solve.py: FE-KNOB's load on the bush with one straight slot, saved 12-28; {q['peak_vm_MPa']:.1f} MPa, u 0.02, last refinement {q['change_pct']:+.0f} % (far below any limit)"})
    out += limb_root()
    mine = {(e["part"], e["load_case"]) for e in out}
    if MAN.exists():
        sup = J(MAN.relative_to(REPO))["supersedes"]
        for q in sup:                                    # the pictures session 2 had to take out are made now
            for a in ("; no picture until it is solved again (CAD-RESYNC-BOW)", "; no picture until they are solved again. Judged in docs/handoffs/POST-ONE-KIND.md (CAD-RESYNC-BOW)", "; the dry fire keeps its picture, marked older, until RISER-FLAT (CAD-RESYNC-BOW)"):
                q["why"] = q["why"].replace(a, "; solved again on the new shape (CAD-RESYNC-BOW)")
        sup += [q for q in ({"part": f"Riser{s}#1", "load_case": "dry_fire_EA300_E40", "why": "the riser before the rear pin holes (12-27) and the front posts' pins and flat (12-29); solved again on the new shape (CAD-RESYNC-BOW)"} for s in ("Left", "Right")) if q not in sup]
    else:
        names = {"LimbClamp", "EccentricBush", "Tensioner", "PlateSliderV3", "PlateSliderV3_M"}
        sup = [{"part": e["part"], "load_case": e["load_case"], "why": WHY} for e in manifest_entries() if e["part"].split("#")[0] in names and (e["part"], e["load_case"]) not in mine]
        sup += [{"part": e["part"], "load_case": e["load_case"], "why": "a 4 mm holder of 6061: since 12-29 it is 6 mm of 7075 with rounds and four M4 (POSTS-SCREWS-CAD); no picture until it is solved again (CAD-RESYNC-BOW)"}
                for e in manifest_entries() if e["part"].split("#")[0] == GONE]
        sup += [{"part": e["part"], "load_case": e["load_case"], "why": "the front limb posts on three screws: since 12-29 two pins, a thicker back, a round foot, a third of the solved shape differs (POSTS-SCREWS-CAD); no picture until they are solved again. Judged in docs/handoffs/POST-ONE-KIND.md (CAD-RESYNC-BOW)"}
                for e in manifest_entries() if "CylLimbRetainer" in e["part"]]
        sup += [{"part": e["part"], "load_case": e["load_case"], "why": "its one judged spot (26 to 31 MPa, u 0.07) lay in the front post's old seat, redrawn 12-29; the dry fire keeps its picture, marked older, until RISER-FLAT (CAD-RESYNC-BOW)"}
                for e in manifest_entries() if e["part"].startswith("Riser") and "dry_fire" not in e["load_case"]]
    MAN.write_text(json.dumps({"supersedes": sup, "entries": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(out), "entries,", len(sup), "superseded;", len(manifest_entries()), "in all")


def plate():
    """The moving-load fields of the inner and outer plates, in place in their own files as before (a part and load case is registered once), each with its new station cache."""
    for part, man, case, cache, src in (("SliderBody_MidPlateV2#1", "FE-MOVE", ("plate_solve", "midplateV2_station"), "moving_midplate_v9", "plate_stations.py"),
                                        ("SliderBody_OutPlateV2#1", "FE-MOVE3", ("outplate_solve", "outplate_station"), "moving_outplate_v5", "outplate_solve.py stations")):
        q = J(f"docs/cad/{TASK}/{case[0]}.json")["cases"][case[1]]
        meta = json.loads((settings()["cache"] / cache / "meta.json").read_text(encoding="utf-8"))
        assert q["key"] in meta.values(), part
        diff = (meta.get("reference_vs_ccx") or {}).get("diff_pct", float("nan"))
        path = MAN.parent / f"{man}.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        (e,) = [e for e in d["entries"] if e["part"] == part]
        if e["fe_key"] != q["key"]:
            old = e["fe_key"]
            e["fe_key"], e["scaling"]["station_cache"] = q["key"], cache
            e["load"] = e["load"].replace("px2_2026-12-27 plates", "px2_2026-12-29 plates")
            e["scaling"]["note"] = e["scaling"]["note"].rstrip(".") + f"; plate of 12-29: station study {q['key']} ({cache}, {TASK})."
            e["source"] = f"{TASK} re-solve on his plates of 12-29: docs/cad/{TASK}/{case[0]}.py, study {q['key']} ({q['n_nodes']:,} nodes; {q['peak_vm_MPa']:.1f} MPa), stations {src} ({cache}; in-house vs CalculiX {diff:+.3f} %). Before: {old}. " + e["source"]
            e["accuracy"]["note"] += f" [plates of 12-29 ({TASK}): stations re-built on {q['key']}; the slow-slide frames were not re-run; in-house reference against CalculiX {diff:+.3f} %]"
            path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(part, e["fe_key"], cache, q["peak_vm_MPa"], diff)


def shapes():
    got, new, shown = F.rows(), [], {}
    note = {"LimbClamp": "solved on LimbClamp_cad.step, exported from the saved part (5639.7 mm3)", "Tensioner": f"solved on docs/cad/{TASK}/steps/Tensioner.step, the saved part", "EccentricBush": "solved on this mesh set's part", "SliderBody_MidPlateV2": "solved on docs/cad/CAD-RESYNC-BOW/steps, the saved plates", "PlateSliderV3": "solved on the saved part (docs/cad/CARRIAGE-TOOTH-CAD)",
            "CylLimbRetainer": "solved on docs/cad/POSTS-SCREWS-CAD/step, the saved part", "Riser": f"solved on docs/cad/{TASK}/steps/RiserLeft.step, the saved part (right: its mirror image)",
            "FrontLimbHolder": "FEWER-SCREWS' shape pock3_two, 2816.6 mm3 meshed, the saved part 2816.0",
            "CableKnob": "same knob, drawn with finer facets in this set", "RearLimbHolder": "same holder, drawn with finer facets in this set"}
    for e, part in F.targets():
        name, k = part.split("#")[0], (part, e["load_case"])
        base = "SliderBody_MidPlateV2" if e["load_case"] == "moving_cocking_outplate_E40" else next((n for n in note if n in name), None)
        if base:
            new.append(F.make_row(e, part, mesh_set=SET, note=note[base]))
            continue
        r = {q: v for q, v in got[k].items() if q != "older"}
        shown.setdefault(part, F.fingerprint(part, SET))
        d = F.difference(r["shape"], shown[part])
        if d > F.TOL:
            r["older"] = {"note": older(name), "until": NEXT}
            assert r["older"]["note"], name
            print(f"{part} / {e['load_case']}: older shape, {100 * d:.3f} %")
        new.append(r)
    F.write(new)
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown, or marked older")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
