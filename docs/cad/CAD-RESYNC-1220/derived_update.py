"""CAD-RESYNC-1220: data/cad_sync/derived.json rows after this task's read (record 2026-12-21_resync1220), each with the
SHA-256 / mtime of its own read (docs/cad/CAD-RESYNC.md step 5, CAD-STALE decision 2: a newer extraction goes beside the
old file, which gets superseded_by; nothing is deleted).

    python docs/cad/CAD-RESYNC-1220/derived_update.py
"""
import datetime as dt
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PX2 = Path("C:/Users/gabri/OneDrive/PX2")
DER = REPO / "data" / "cad_sync" / "derived.json"
REC = "data/cad_sync/pending/2026-12-21_resync1220.json"
TASK = "CAD-RESYNC-1220"


def src(cad, basis):
    p = PX2 / cad
    return {"cad": cad, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "mtime": dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M"), "basis": basis}


def file_sources(rel):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))["source"]["files"]


def main():
    d = json.loads(DER.read_text(encoding="utf-8"))
    rows = d["rows"]
    by = {r["derived"]: r for r in rows}
    rec = json.loads((REPO / REC).read_text(encoding="utf-8"))
    now = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    log = []

    def add(row, old=None, why=None):
        assert row["derived"] not in by, row["derived"]
        rows.append(row)
        by[row["derived"]] = row
        if old:
            by[old]["superseded_by"] = f"{row['derived']} ({TASK}, {now[:10]}: {why})"
        log.append((row["derived"], old))

    # 1. the new mesh set: every CAD file this read hashed (record cad_files.files)
    mesh_src = [{"cad": f, "sha256": v["sha256"],
                 "mtime": dt.datetime.fromtimestamp(v["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                 "basis": f"hashed by the {TASK} cad_sync read (record 2026-12-21_resync1220)"}
                for f, v in sorted(rec["cad_files"]["files"].items())]
    add({"derived": "data/meshes/px2_2026-12-21",
         "what": "the twin's 3D mesh set and FE part map (p2_sized, front page) from the 12-21 read (STEP PX2_2026-12-21; "
                 "guard PASS on the reference with the accepts written for the coordinator)",
         "task": TASK, "read_on": now, "readers": ["px2_twin/web/3d (p2_sized)", "tools/fe display maps"],
         "sources": mesh_src},
        "data/meshes/px2_2026-12-20",
        "p2_sized moved onto the 12-21 set and every FE field re-mapped onto it (export-all); this set holds the cam before "
        "GAB-CAM-EDIT, the dog-bone slot, BackerBar7075 and the sharp Sear; kept, nothing reads it as a build")
    # 2. trigger-zone envelope (envelope_update.py)
    rel = "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json"
    add({"derived": rel, "what": by["docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json"]["what"], "task": TASK,
         "read_on": now, "readers": ["docs/trigger_hw/hw_geom.py plates(), plate_material()"], "sources": file_sources(rel)},
        "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json", "SLOT-TBONE's T-bone slot in both MidPlateV2")
    # 3-5. Sear files (sear_files.py)
    rel = "docs/cad/CAD-STALE/sear_rest_2026-12-21.json"
    add({"derived": rel, "what": by["docs/cad/CAD-STALE/sear_rest_2026-12-19.json"]["what"], "task": TASK,
         "read_on": now, "readers": ["docs/trigger_hw/hw_geom.py sear_B(), roller_B()"], "sources": file_sources(rel)},
        "docs/cad/CAD-STALE/sear_rest_2026-12-19.json", "SEAR-EDGE's rounded Sear; silhouette +0.027 mm2, nose hole same")
    for name, reader in (("sear_cad_profiles", ["docs/sear_chk/*, docs/sear_7075*/* (new runs)"]),
                         ("sear_vs_nut", ["docs/trigger_hw/hw_geom.py sear_vs_nut_B()"])):
        rel = f"docs/cad/CAD-RESYNC-1220/{name}_2026-12-21.json"
        old = f"docs/cad/CAD-RESYNC-1219/{name}_2026-12-20.json"
        add({"derived": rel, "what": by[old]["what"].replace("SEAR-CAD's two-plate 7075 sear",
                                                                 "SEAR-EDGE's rounded two-plate 7075 sear"),
             "task": TASK, "read_on": now, "readers": reader, "sources": file_sources(rel)},
            old, "SEAR-EDGE's rounded Sear (12-21 02:36)")
    # 6. latch twin spec: re-read check on this record (searbush_reread_2026-12-21.json) = the 12-20 one but the sear
    #    volume (SEAR-EDGE's rounds, outside the latch faces: sear_vs_nut unchanged within 1.5 mm of the nut contact)
    r = by["docs/sear_bush/searbush_asbuilt_spec.json"]
    for s in r["sources"]:
        if s["cad"].endswith("/Sear.SLDPRT"):
            s.update(src(s["cad"], "re-read 12-21 (docs/cad/CAD-RESYNC-1220/searbush_reread_2026-12-21.json): every check "
                                   "as on 12-20 but the sear volume 947.529 -> 952.420 mm3 (SEAR-EDGE's layer-step rounds); "
                                   "the latch faces unchanged (sear_vs_nut_2026-12-21: no change within 1.5 mm of the nut "
                                   "contact B(-192.036, 13.694)); the spec holds no layer-step geometry"))
    r["task"] = "SEAR-BUSH (checked CAD-RESYNC-1219, CAD-RESYNC-1220)"
    r["read_on"] = now
    log.append((r["derived"], "checked"))
    # 7. TWIN-MESH cam mass export: checked, not re-extracted (CAD-RESYNC-1219 decision 5's rule)
    r = by["data/cad_exports/2026-12-14_TWIN-MESH_cam"]
    lc = rec["parts"]["LeftCam"]
    for s in r["sources"]:
        s.update(src(s["cad"], "checked 12-21 (record 2026-12-21_resync1220): LeftCam / MirrorLeftCam "
                               f"{lc['volume_mm3']:.3f} mm3, {lc['mass_g']:.3f} g after GAB-CAM-EDIT's floor-end re-shape: "
                               "+0.0012 % volume, mass 17.535 -> 17.536 g since this export (TWIN-MESH 12-14); "
                               "masses.py reads mass and CoM, both inside their print precision"))
    r["task"] = "TWIN-MESH (checked CAD-RESYNC-1219, CAD-RESYNC-1220)"
    r["read_on"] = now
    log.append((r["derived"], "checked"))
    # 8. CAD-RESYNC-1219's CAD-11 re-read: a dated comparison record (its only reader is its own compare script)
    r = by["docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20"]
    r["pinned"] = ("kept on purpose (CAD-RESYNC-1220): the 12-20 re-read is the record cad11_compare_2026-12-20.json was "
                   "made from (CAD-11's 12-01 cam grooves vs that day's CAD); GAB-CAM-EDIT changed only the floor end "
                   "(Sketch_FloorDrop, Cut_FloorRamp_R05, Fillet_StepCorner_R02), not Sketch1 / Sketch4 / Cut-Sweep2 "
                   "that the compare reads; the cam's current shape is in the 12-21 cad_sync record and mesh set")
    log.append((r["derived"], "pinned"))
    DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    for x in log:
        print(x)


if __name__ == "__main__":
    main()
