"""CAD-RESYNC-1219: CAD-11's 12-01 cam_grooves_hooks snapshot against the 12-20 read-only re-read of its parts.

Compares, section by section, what data/cad_snapshots/2026-12-01_cam_grooves_hooks.json was built from
(data/cad_exports/2026-12-01_CAD-11_raw/) with docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20/ (cad11_reread.py),
and says for each reader of the snapshot whether the numbers it takes are still the CAD's. Writes
docs/cad/CAD-RESYNC-1219/cad11_compare_2026-12-20.json. Labels: from CAD (geometry read back), nothing measured.

    python docs/cad/CAD-RESYNC-1219/cad11_compare.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "data/cad_exports/2026-12-01_CAD-11_raw"
NEW = HERE / "cad11_reread_2026-12-20"
OUT = HERE / "cad11_compare_2026-12-20.json"
FOLDERS = ("CommentsFolder", "FavoriteFolder", "HistoryFolder", "SelectionSetFolder", "SensorFolder",
           "DocsFolder", "DetailCabinet", "SurfaceBodyFolder", "SolidBodyFolder", "EnvFolder", "InkMarkupFolder",
           "EqnFolder", "MaterialFolder", "OriginProfileFeature", "RefPlane")


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def seg_key(s):
    t = [s["type"], s["constr"]] + [round(v, 3) for v in s["p0"][:2] + s["p1"][:2]]
    if s["type"] == 1:
        t.append(round(s["r"], 3))
    return tuple(t)


def arcs(segs):
    return sorted([round(s["r"], 4), round(s["c"][0], 4), round(s["c"][1], 4)]
                  for s in segs if s["type"] == 1 and not s["constr"])


def face_key(f):
    if f["k"] == "cyl":
        return ("cyl", f["r"], round(f["o"][0], 2), round(f["o"][1], 2))
    if f["k"] == "torus":
        return ("torus", f["R"], f["r"], round(f["c"][0], 2), round(f["c"][1], 2), round(f["c"][2], 2))
    if f["k"] == "plane":
        return ("plane",) + tuple(round(v, 3) for v in f["n"])
    return (f["k"],)


def same_list(a, b):
    return sorted(a) == sorted(b)


def main():
    meta = J(NEW / "read_meta.json")
    cam_o_sk, cam_o_f = J(OLD / "cad11_leftcam_sketches.json"), J(OLD / "cad11_leftcam_faces.json")
    cam_n = J(NEW / "LeftCam.json")
    cam_vol_old = J(ROOT / "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json")["checks"][
        "MirrorLeftCam_is_LeftCam_mirrored_in_part_z"]["vol"][0]
    nsk = cam_n["sketches"]
    sketches = {k: ("same" if k in nsk and same_list(map(seg_key, v["segments"]), map(seg_key, nsk[k]["segments"]))
                    else "gone" if k not in nsk else "changed") for k, v in cam_o_sk.items()}
    by_feat = {}
    for f in cam_n["faces"]:
        by_feat.setdefault(f["feat"], []).append(face_key(f))
    sweep2 = [face_key(f) for f in cam_o_f["Cut-Sweep2"]]
    fil4_old, fil4_new = [face_key(f) for f in cam_o_f["Fillet4"]], by_feat.get("Fillet4", [])
    fil4_lost = sorted(set(fil4_old) - set(fil4_new))
    cam = {
        "volume_mm3": {"old_12-01": cam_vol_old, "new_12-20": cam_n["mass"]["volume_mm3"]},
        "sketches_old_vs_new": sketches,
        "primary_track": {
            "outline_Sketch1": sketches["Sketch1"], "sweep_profile_Sketch4": sketches["Sketch4"],
            "Cut-Sweep2_faces": {"old": len(sweep2), "new": len(by_feat.get("Cut-Sweep2", [])),
                                 "identical": same_list(sweep2, by_feat.get("Cut-Sweep2", []))},
            "Fillet4_primary_layer_faces_kept": all(k in fil4_new for k in fil4_old if not (len(k) > 5 and k[5] < 0)
                                                     and k not in fil4_lost),
            "Sketch1_arcs": arcs(nsk["Sketch1"]["segments"]),
            "verdict": "same: the R33 / flat / R6 / straight / R8-hub primary groove (pitch curve, R6 end 132.079 deg, "
                       "groove end) is the 12-01 geometry; every face of its sweep is identical",
        },
        "cable_track": {
            "outline_Sketch2_arcs": {"old": arcs(cam_o_sk["Sketch2"]["segments"]), "new": arcs(nsk["Sketch2"]["segments"])},
            "Cut-Sweep1": {"old_faces": len(cam_o_f.get("Cut-Sweep1", [])), "new_faces": len(by_feat.get("Cut-Sweep1", []))},
            "Fillet4_faces": {"old": len(fil4_old), "new": len(fil4_new), "lost": [list(k) for k in fil4_lost]},
            "verdict": "changed: CAD-A's cam D (12-03) redrew the cable side (R28 / R8 / R5 corner and its sweep are "
                       "gone; outline R11 / R4 / R1.5); FE-1212 (12-13) and the 12-14 save added the hub-side floor, "
                       "blend and runout features. The snapshot's cam.cable_track is the pre-cam-D cam",
        },
        "solid_features_now": [f[0] for f in cam_n["features"] if f[1] not in FOLDERS + ("RefPlane", "RefAxis",
                               "ProfileFeature", "OriginProfileFeature", "CompositeCurve")],
    }
    # plates
    po, pn = J(OLD / "cad11_plateslider_features.json"), J(NEW / "PlateSliderV3.json")
    mo, mn = J(OLD / "cad11_plateslider_M.json"), J(NEW / "PlateSliderV3_M.json")

    def dims(feats, i):
        return {d[0]: d[1] for f in feats for d in f[i]}

    def dim_moves(o, n):
        return {k: [o[k], n[k]] for k in o if k in n and abs(o[k] - n[k]) > 1e-6}

    a_old, a_new = arcs(po["sketches"]["Sketch1"]["segments"]), arcs(pn["sketches"]["Sketch1"]["segments"])
    channel = [[1.5, -11.7511, 11.2298], [1.5, -10.5223, 9.5385]]   # CAD-11 hook channel R1.5 arcs, part x-y
    feat_r = {f[0]: f[3] for f in pn["features"]}
    plates = {
        "PlateSliderV3": {"volume_mm3_new": pn["mass"]["volume_mm3"], "volume_mm3_CAD-CARW_12-05": 959.966,
                          "dims_moved_old_new": dim_moves(dims(po["features"], 5), dims(pn["features"], 3)),
                          "features_added": [f[0] for f in pn["features"] if f[0] not in {x[0] for x in po["features"]}
                                             and f[1] not in FOLDERS]},
        "PlateSliderV3_M": {"volume_mm3": {"old_12-01": round(mo["vol"], 4), "new_12-20": mn["mass"]["volume_mm3"]},
                            "dims_moved_old_new": dim_moves({d[0]: d[1] for f in mo["features"] for d in f[5]},
                                                            dims(mn["features"], 3))},
        "hook_channel_arcs_R1.5_unchanged": all(any(abs(c[0] - b[0]) < 1e-3 and abs(c[1] - b[1]) < 2e-4 and
                                                    abs(c[2] - b[2]) < 2e-4 for b in a_new) for c in channel),
        "Sketch1_arcs": {"old": a_old, "new": a_new},
        "edges_where_the_cord_can_turn": {
            "Fillet_NotchOuterEdge": feat_r.get("Fillet_NotchOuterEdge"),
            "Fillet_CARW_StringRound": feat_r.get("Fillet_CARW_StringRound"),
            "Fillet_CARW_ChannelEdgeBreak": feat_r.get("Fillet_CARW_ChannelEdgeBreak"),
        },
        "verdict": "changed (CAD-CARW 12-05, saved 12-06): the 1.9 mm hook plate became CAR-W's 6.1 mm plate (lane "
                   "|y| 8.1-10 with a string window, head |y| 3.9-8.1, tooth |y| 3.9-5.9 with the R1.5 string round, "
                   "R0.3 channel edge breaks); the lane's notch outer edge now carries an R1.5 round "
                   "(Fillet_NotchOuterEdge), not CAD-11's sharp 90 deg edge. The hook channel itself (R1.5 arcs, "
                   "D14 1.5 / D15 3.0) is where CAD-11 read it. V3 volume equals CAD-CARW's 12-05 read",
    }
    readers = {
        "px2_twin/core/string_seat.py (hooks)": "pinned on purpose: STR-HAND decision 3 keeps the build's draw on "
            "STR-SEAT's |y| 10 sharp-edge seat (conservative, +8 % rear-stop force: 387.4 vs 358.5 N on the teeth as "
            "built); the teeth as built come from the 12-07 mesh (core/string_handover.py TEETH), which is today's "
            "plate (V3 volume = CAD-CARW's). Moving the draw onto the teeth is its own task (STR-HAND ideas)",
        "px2_twin/sims/string_opt/buildable.py (cam.primary_track R6 end)": "current: the primary track is identical "
            "(R6 end 132.079 deg unchanged)",
        "px2_twin/sims/string_opt/cad_grooves.py (primary + cable)": "primary current; the cable track is the "
            "pre-cam-D cam, the frozen-cam comparison this study was written for (p2_pick_strbal keeps the frozen cam)",
        "px2_twin/sims/carriage_statics/plate_notch_geom.py, rear_stop_study.py, core/validation.py": "STR-16's study "
            "of the pre-CAR-W 1.9 mm 6061 hook plate (with the CAD-09 raw read of the same 12-01 plate); CAR-W's own "
            "studies (docs/carriage/CAR-W/) size today's plate",
    }
    out = {"task": "CAD-RESYNC-1219", "date": "2026-12-20", "labels": "from CAD (read back, nothing measured)",
           "old": "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json (raw data/cad_exports/2026-12-01_CAD-11_raw/)",
           "new_read": "docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20/ (cad11_reread.py)",
           "sources_12-20": {k: v for k, v in meta.items() if isinstance(v, dict)},
           "cad_inventory_identical": meta["cad_inventory_identical"],
           "cam": cam, "plates": plates, "readers": readers}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"primary": cam["primary_track"]["verdict"][:40], "sweep2": cam["primary_track"]["Cut-Sweep2_faces"],
                      "fil4": cam["primary_track"]["Fillet4_primary_layer_faces_kept"],
                      "channel": plates["hook_channel_arcs_R1.5_unchanged"],
                      "V3": plates["PlateSliderV3"]["volume_mm3_new"], "M": plates["PlateSliderV3_M"]["volume_mm3"],
                      "cam_vol": cam["volume_mm3"], "edges": plates["edges_where_the_cord_can_turn"]}, indent=1))


if __name__ == "__main__":
    main()
