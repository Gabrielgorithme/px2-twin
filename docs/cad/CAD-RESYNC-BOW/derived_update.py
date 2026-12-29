"""CAD-RESYNC-BOW: data/cad_sync/derived.json after the whole-bow read of 12-29 (record 2026-12-29_resyncbow). A newer file goes beside the old one,
which gets superseded_by; nothing is deleted. Refuses unless the guard passes. Run once.

    python docs/cad/CAD-RESYNC-BOW/derived_update.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

TASK, DAY, REC = "CAD-RESYNC-BOW", "2026-12-29", "data/cad_sync/records/2026-12-29_resyncbow.json"
rec = cs.read_json(REPO / REC)
assert cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())["verdict"] == "PASS"
F = rec["cad_files"]["files"]
DER = REPO / "data/cad_sync/derived.json"
d = json.loads(DER.read_text(encoding="utf-8"))
rows, by = d["rows"], {r["derived"]: r for r in d["rows"]}
now = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
H = f"hashed by the {TASK} cad_sync read (record 2026-12-29_resyncbow)"
STEP = H + f"; read-only STEP of the same file (docs/cad/{TASK}/sw_export.json)"


def src(cad, basis=H):
    return {"cad": cad, "sha256": F[cad]["sha256"], "mtime": dt.datetime.fromtimestamp(F[cad]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"), "basis": basis}


def add(new, old, why, sources=None, basis=H, **kw):
    assert new not in by and (REPO / new).exists(), new
    o = by[old]
    row = {"derived": new, "what": o["what"], "task": TASK, "read_on": now, "readers": o["readers"], "sources": sources or [src(s["cad"], basis) for s in o["sources"]], **kw}
    rows.append(row)
    by[new] = row
    o["superseded_by"] = f"{new} ({TASK}, {DAY}: {why})"
    print(new, "<-", old, len(row["sources"]))


shown = {x["product"] for x in json.loads((REPO / f"data/meshes/px2_{DAY}/parts.json").read_text(encoding="utf-8"))["parts"]}
use = {q["file"] for n, q in rec["parts"].items() if n.split("@")[0] in shown}
old = {s["cad"] for s in by["data/meshes/px2_2026-12-27"]["sources"]}
print("mesh sources gone from the CAD:", sorted(old - set(F)))
add(f"data/meshes/px2_{DAY}", "data/meshes/px2_2026-12-27", "p2_sized moved onto the 12-29 set, FE fields re-mapped; kept, nothing reads it as a build",
    [src(c) for c in sorted((old & set(F)) | (use & set(F)))], what=f"the twin's 3D mesh set and FE part map (p2_sized, front page) from the whole-bow read of 12-29 (docs/cad/{TASK}/mesh_set.py)")
add(f"data/cad_exports/{DAY}_{TASK}_cam", "data/cad_exports/2026-12-25_CAD-RESYNC-LAST_cam", "the 4.0 x 0.6 dot on the string side (SMALL-EDITS-CAD); 19.388 -> 19.368 g; kept: nothing reads it as a build", basis=STEP,
    what="cam mass properties of the cam saved 12-28")
for p, o, why in (("SliderBody_OutPlateV2_frameB", "2026-12-25", "holes for the lower posts' pins (POSTS-SCREWS-CAD) and the other edges"), ("TriggerRight", "2026-12-25", "OTHER-EDGES-CAD's soft edges"),
                  ("TriggerLeft", "2026-12-25", "OTHER-EDGES-CAD's soft edges"), ("Tensioner", "2026-12-27", "Gabriel's chamfers (TENSIONER-CHAMFER-CAD); kept: input of committed FE results")):
    v = json.loads((REPO / f"docs/cad/{TASK}/derived_files.json").read_text(encoding="utf-8"))["steps"][p.replace("_frameB", "")]["volume_mm3_old_new"]
    add(f"docs/fe/inputs/{p}_{DAY}.step", f"docs/fe/inputs/{p}_{o}.step", why, basis=STEP, readers=["new FE studies"],
        what=f"{p.replace('_frameB', '')} STEP copy exported read-only from the part saved in his CAD ({v[1]} mm3; {v[0]} before)" + (", frame B with the old copy's affine" if "frameB" in p else ", part frame as the old copy"))
for t in ("trigR", "trigL"):
    add(f"docs/cad/CAD-STALE/{t}_faces_{DAY}.json", f"docs/cad/CAD-STALE/{t}_faces_2026-12-25.json", "OTHER-EDGES-CAD's soft edges", basis=STEP)
S = "the Sear saved 12-28 (OTHER-EDGES)"
add(f"docs/cad/CAD-STALE/sear_rest_{DAY}.json", "docs/cad/CAD-STALE/sear_rest_2026-12-25.json", S, basis=STEP)
for n in ("sear_cad_profiles", "sear_vs_nut"):
    add(f"docs/cad/{TASK}/{n}_{DAY}.json", f"docs/cad/CAD-RESYNC-LAST/{n}_2026-12-25.json", S, basis=STEP)
add(f"docs/cad/CAD-STALE/trigger_zone_envelope_{DAY}.json", "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-27.json", "Tensioner's chamfers, outer plates, inner right plate (its 12-27 outline lacked 66 mm2 of the plate)",
    basis=H + f"; silhouette from mesh set px2_{DAY}")
o = by["data/latch_export/latch_2026-12-25"]
got = json.loads((REPO / f"data/latch_export/latch_{DAY}/parts.json").read_text(encoding="utf-8"))["sources"]
assert all(F[c]["sha256"] == h for c, h in got.items())
gone = [s["cad"] for s in o["sources"] if s["cad"] not in F]
assert not gone, gone
why = {s["cad"]: s.get("why", "") for s in o["sources"]}
print("latch sources new in the export:", sorted(set(got) - set(why)))
add(f"data/latch_export/latch_{DAY}", o["derived"], "trigger halves and midarm of 12-28 and 12-29; contact spots the same", [
    {**{k: v for k, v in src(c).items() if k != "basis"}, "why": why.get(c) or "read by build_latch_export.py"} for c in [*why, *sorted(set(got) - set(why))]], governing=o.pop("governing"))
r = by["docs/sear_bush/searbush_asbuilt_spec.json"]
for s in r["sources"]:
    if F[s["cad"]]["sha256"] != s["sha256"]:
        s.update(src(s["cad"], f"re-read 12-29 (docs/cad/{TASK}/searbush_reread_{DAY}.json): pivots, holes, poses as on 12-25, only the volume moved (edges the spec does not hold)"))
r["task"], r["read_on"] = f"SEAR-BUSH (checked CAD-RESYNC-1219, CAD-RESYNC-1220, CAD-RESYNC-NEXT, CAD-RESYNC-LAST, {TASK})", now
r = by["data/cad_sync/reference.json"]
r["sources"] = [src(c, H + f"; guard PASS {len(rec['parts'])}/{len(rec['parts'])} parts against the reference after the accepts") for c in sorted(F)]
r["task"], r["read_on"] = "CAD-SYNC .. CAD-RESYNC-MOUNT, CAD-RESYNC-HANDLE, CAD-RESYNC-BOW", now
for r in rows:
    if not r.get("superseded_by") and not r.get("pinned"):
        off = [s["cad"] for s in r["sources"] if s["cad"] not in F or F[s["cad"]]["sha256"] != s["sha256"]]
        if off:
            print("STILL BEHIND:", r["derived"], off)
DER.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
