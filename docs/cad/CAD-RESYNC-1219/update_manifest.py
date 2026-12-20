"""CAD-RESYNC-1219: update data/cad_sync/derived.json for what this task re-read, re-exported or checked.

Every hash written here is the one this task's own reads took: the cad_sync record
data/cad_sync/records/2026-12-20_resync1219.json (cad_files.files: each CAD file's SHA-256 and mtime at the read) and,
for the single-part STEP exports and the Sear, docs/cad/CAD-RESYNC-1219/sw_export_2026-12-20.json (same hashes).
Old files that stay as they are get `superseded_by` (the newer file named) or `pinned` (kept on purpose, with why);
nothing is deleted. Idempotent.

    python docs/cad/CAD-RESYNC-1219/update_manifest.py
"""
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAN = ROOT / "data" / "cad_sync" / "derived.json"
REC = ROOT / "data" / "cad_sync" / "records" / "2026-12-20_resync1219.json"
TASK = "CAD-RESYNC-1219"
READ_ON = "2026-12-20T02:41"      # start of the read (SolidWorks open of PX2, 12-20 second session)
D = "docs/cad/CAD-RESYNC-1219/"


def main():
    man = json.loads(MAN.read_text(encoding="utf-8"))
    files = json.loads(REC.read_text(encoding="utf-8"))["cad_files"]["files"]
    rows = {r["derived"]: r for r in man["rows"]}

    def src(cad, basis):
        f = files[cad]
        return {"cad": cad, "sha256": f["sha256"],
                "mtime": dt.datetime.fromtimestamp(f["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis}

    def refresh(path, basis, task=None, read_on=READ_ON, extra_sources=()):
        r = rows[path]
        cads = [s["cad"] for s in r["sources"] if s["cad"] in files] + [c for c in extra_sources if c in files]
        r["sources"] = [src(c, basis) for c in dict.fromkeys(cads)]
        r["read_on"] = read_on
        r["task"] = task or f"{r['task'].split(' (')[0]} (checked {TASK})"
        return r

    def add(path, what, readers, cads, basis, **kw):
        r = {"derived": path, "what": what, "task": TASK, "read_on": READ_ON,
             "sources": [src(c, basis) for c in cads if c in files], "readers": readers}
        r.update(kw)
        if path in rows:
            rows[path].clear()
            rows[path].update(r)
        else:
            man["rows"].append(r)
            rows[path] = r

    rb = "hashed by the CAD-RESYNC-1219 cad_sync read (record 2026-12-20_resync1219)"
    # 1. reference: every part accepted by CAD-RESYNC-1219 or held unchanged; the guard on the 12-20 read passes
    refresh("data/cad_sync/reference.json", rb + "; guard PASS 120/120 parts against it", task="CAD-SYNC .. CAD-RESYNC-1219",
            extra_sources=["Components/StopBlock98A.SLDPRT", "Components/BackerBar7075.SLDPRT"])
    if "CAD-RESYNC-1219 (12-20)" not in rows["data/cad_sync/reference.json"].get("note", ""):
        rows["data/cad_sync/reference.json"]["note"] = (rows["data/cad_sync/reference.json"].get("note", "") +
            " CAD-RESYNC-1219 (12-20): accepts from the 12-19 CAD-STALE and the 12-20 reads after the re-validations "
            "(docs/handoffs/CAD-RESYNC-1219.md); every source hash is the 12-20 read's.").strip()
    # 2. mesh sets
    m17 = rows["data/meshes/px2_2026-12-17"]
    add("data/meshes/px2_2026-12-20", "3D mesh set and part map from the guard-PASS 12-20 read (STEP PX2_2026-12-20); "
        "not yet a build's set (see the 12-17 row)", ["px2_twin/web/3d (selectable by ?mesh=px2_2026-12-20)"],
        [s["cad"] for s in m17["sources"]] + ["Components/StopBlock98A.SLDPRT", "Components/BackerBar7075.SLDPRT"], rb)
    m17["pinned"] = ("kept on purpose (CAD-RESYNC-1219): p2_sized's set, the FE fields are baked on it (FE-LIMB, "
                     "FE-MOVE2, FE-TRIG ...; tests/test_fe_pick.py, tests/test_fe_export.py name it); the CAD-current "
                     "set is data/meshes/px2_2026-12-20; moving p2_sized onto it needs the fields re-baked (follow-up)")
    rows["data/meshes/px2_2026-12-14"]["pinned"] = (
        "kept on purpose (LIMB-TWIN 12-17, tools/cad_sync.py TWIN_BUILD note): p2_pick / p2_pick_strbal keep the rigid "
        "snapshot limb that this set draws; a set from today's CAD would draw the sized limb on p2_pick. The CAD-current "
        "set is data/meshes/px2_2026-12-20")
    # 3. FE STEP copies: new copies beside the old ones
    steps = json.loads((HERE / "fe_steps.json").read_text(encoding="utf-8"))["rows"]
    for part, s in steps.items():
        old = s["old_copy"]
        add(s["new_copy"], f"{part} STEP copy re-exported read-only (selection cleared; volume {s['new_step_volume_mm3']} "
            f"mm3, SolidWorks {s['sw_volume_mm3']}, {s['new_vs_sw_pct']:+.4f} %)" +
            (", frame B with the old copy's affine" if s["affine_3x4"] else ", part frame as the old copy"),
            ["new FE studies (the old copy's readers still name the old file)"], [s["cad"]],
            "hashed by the CAD-RESYNC-1219 export (sw_export_2026-12-20.json) and its cad_sync read")
        rows[old]["superseded_by"] = (f"{s['new_copy']} (CAD-RESYNC-1219; old copy kept: input of committed FE results, "
                                      f"volume {s['old_step_volume_mm3']} -> {s['new_step_volume_mm3']} mm3)")
    # 4. sear: profiles and the slice the nut sees
    add(D + "sear_cad_profiles_2026-12-20.json", "sear layer outlines (cheek +Y / centre / cheek -Y bands), volumes, "
        "centroids, rest pose, frame B (SEAR-CAD's two-plate 7075 sear)", ["docs/sear_chk/*, docs/sear_7075*/* (new runs)"],
        ["Components/Sear.SLDPRT"], "hashed by the CAD-RESYNC-1219 export (sw_export_2026-12-20.json)")
    rows["docs/sear_chk/cad_profiles.json"]["superseded_by"] = (
        D + "sear_cad_profiles_2026-12-20.json (SEAR-CAD's 7075 sear; this file is the 12-16 steel sear SEAR-CHK and "
        "SEAR-7075* sized from, kept as their record)")
    add(D + "sear_vs_nut_2026-12-20.json", "the sear as the nut sees it (|y_B| <= 3.33 slice, nose dowel), rest pose, frame B",
        ["docs/trigger_hw/hw_geom.py sear_vs_nut_B()"], ["Components/Sear.SLDPRT"],
        "hashed by the CAD-RESYNC-1219 export (sw_export_2026-12-20.json)")
    tf = rows["docs/trigger_fix/trigfix_spec.json#profiles_rel_B.sear"]
    tf["superseded_by"] = ("docs/cad/CAD-STALE/sear_rest_2026-12-19.json (sear body, roller) and " + D +
                           "sear_vs_nut_2026-12-20.json (sear_vs_nut_B(), CAD-RESYNC-1219)")
    tf["readers"] = ["docs/trigger_hw/hw_geom.py historical=True only"]
    # 5. files checked against the CAD, no re-extraction (each basis says what was compared)
    refresh("docs/sear_bush/searbush_asbuilt_spec.json",
            "re-read 12-20 (docs/cad/CAD-RESYNC-1219/searbush_reread_2026-12-20.json): every geometry the spec holds matches; "
            "the Sear lug, the new spring offset band and TRIG-STOCK's trigger channel are recorded in its cad_resync_1219 block",
            extra_sources=["Components/SearSpring.SLDPRT"])
    refresh("data/string_spec.json", "checked 12-20: the CAD string parts' volumes and boxes equal the 12-17 LIMB-PATH read; "
            "their cord diameters are this spec's (STR-MODEL-CAD read 2.673 / 1.895 / 2.117 ...); the 12-17 saves re-posed "
            "the paths only (Load primary +1.43 mm3 = 2 x 0.253 mm of the 1.895 zone)")
    refresh("docs/cad/CAD-STR/string_geometry.json", "checked 12-20: string_geometry.py regenerates this file byte-identical "
            "from string_paths.py; the CAD strings were drawn from it by LIMB-PATH 12-17 04:12-04:40 (lengths read back "
            "equal) and are unchanged since (volumes equal the 12-17 read)", read_on="2026-12-17T04:32")
    refresh("data/cad_snapshots/2026-12-03_CAD-D1_nut.json", "checked 12-20: NutV2 volume 745.0369 mm3 and mass 5.856 g equal "
            "CAD-D1's read; the file was not saved after 12-03 20:25 (frozen nut, DESIGN_LOCK 3)")
    refresh("data/cad_exports/2026-12-14_TWIN-MESH_cam", "checked 12-20: LeftCam / MirrorLeftCam volume 6240.379 -> 6240.447 "
            "mm3 (+0.0011 %), mass +0.0002 g, CoM <= 0.0002 mm since this export (12-14 23:28 save): below every use "
            "(shot mass to 0.001 %); not re-extracted (CAD-RESYNC-1219 decision)")
    # 6. CAD-11's cam / hook snapshot: re-read 12-20 (cad11_reread.py), compared (cad11_compare.py), kept as a record
    rr = D + "cad11_reread_2026-12-20"
    add(rr, "LeftCam, PlateSliderV3, PlateSliderV3_M re-read read-only (feature tree + dimensions, sketches, every face, "
        "mass): what CAD-11's 12-01 snapshot was built from, today", [D + "cad11_compare.py"],
        ["Components/LeftCam.SLDPRT", "Components/PlateSliderV3.SLDPRT", "Components/PlateSliderV3_M.SLDPRT"],
        "hashed by cad11_reread.py (read_meta.json, unchanged across the read) and the cad_sync record; equal",
        read_on="2026-12-20T03:30")
    cg = rows["data/cad_snapshots/2026-12-01_cam_grooves_hooks.json"]
    cg.pop("why_unknown", None)
    have = {x["cad"] for x in cg["sources"]}
    for c in ("Components/PlateSliderV3.SLDPRT", "Components/PlateSliderV3_M.SLDPRT"):
        if c not in have:
            cg["sources"].append({"cad": c, "sha256": "unknown", "mtime": None,
                                  "why": "no hash kept at the read (2026-12-01T00:00); CAD saved since (2026-12-06)"})
    cg["readers"] = ["px2_twin/core/string_seat.py", "px2_twin/core/validation.py",
                     "px2_twin/sims/string_opt/buildable.py", "px2_twin/sims/string_opt/cad_grooves.py",
                     "px2_twin/sims/carriage_statics/plate_notch_geom.py", "px2_twin/sims/carriage_statics/rear_stop_study.py"]
    cg["pinned"] = ("kept on purpose (CAD-RESYNC-1219, " + D + "cad11_compare_2026-12-20.json against the 12-20 re-read "
        "cad11_reread_2026-12-20/): its primary cam track is today's CAD (sketch, profile and all 29 sweep faces "
        "identical; R6 end 132.079 deg), so buildable / cad_grooves' primary stay current; its cable track is the "
        "pre-cam-D cam (CAD-A redrew it 12-03; today's cam: FE-1212's 2026-12-13 LeftCam record, cam_outline_px2_2026-12-17) "
        "and its hooks are the pre-CAR-W 1.9 mm plate (today's: CAD-CARW 2026-12-05 snapshot, V3 volume equal; teeth in "
        "core/string_handover.py). string_seat keeps the |y| 10 sharp-edge draw seat on purpose (STR-HAND decision 3, "
        "conservative +8 % rear-stop force); STR-16's carriage_statics and the cable comparison are studies of that "
        "older geometry. Re-pointing a reader is that reader's own task")
    if f"rows updated {TASK}" not in man.get("built", ""):
        man["built"] = man.get("built", "") + f"; rows updated {TASK} 2026-12-20"
    MAN.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("rows:", len(man["rows"]))


if __name__ == "__main__":
    main()
