"""The records of this task: data/cad_snapshots/2026-12-28_BOW-EDITS-CAD.json with its line in classification.json, tables.json, real_runs.jsonl, px2_check.json.     python docs/cad/BOW-EDITS-CAD/records.py"""
import hashlib
import json
from pathlib import Path

from hashes import changed

HERE = Path(__file__).resolve().parent
R, O, W = HERE.parents[2], Path("C:/Users/gabri/OneDrive/PX2"), Path("C:/PX2work/sw_jobs/BOW-EDITS-CAD")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
diff, new, gone = changed(O)
assert len(diff) == 23 and len(new) == 2 and len(gone) == 6, (len(diff), new, gone)
A = O / "_archive/BOW-EDITS-CAD_2026-12-28"
runs = [json.loads(ln) for ln in (W / "real.jsonl").open(encoding="utf-8")]
assert len(runs) == 12 and not any("FAILED" in r for r in runs)
dims, vol = {}, {}
for r in runs:
    for f, c in r["changes"].items():
        if c.get("volume_mm3") and f.endswith("PRT"):
            vol.setdefault(f, [c["volume_mm3"][0], None])[1] = c["volume_mm3"][1]
        if c.get("dims"):
            dims.setdefault(f, {}).update({k.rsplit("@", 1)[0]: v for k, v in c["dims"].items()})
px, was = json.load(open(W / "real_px2.json")), json.load(open(W / "orig_px2.json"))
sw = json.load(open(HERE / "swing.json"))
low = lambda c: {k: [was[c]["clash_mm3"].get(k), px[c]["clash_mm3"].get(k)] for k in px[c]["clash_mm3"] if abs(was[c]["clash_mm3"].get(k, 0) - px[c]["clash_mm3"][k]) > .02}  # noqa: E731
rec = dict(task="BOW-EDITS-CAD", date="2026-12-28", label="simulated (read from the CAD, SolidWorks 2025, every file opened again after its save)",
           approval="solid clamps: Gabriel 12-28 14:32; the rest: margin or safety by geometry, passed studies, 'Don't wait for me for CAD' (Gabriel 12-27)",
           backup=dict(before="PX2/_backups/PX2_backup_2026-12-28_BOW-EDITS-CAD_run2.zip"),
           changed_files={n: dict(before=a, after=b) for n, (a, b) in diff.items()}, new_files={n: sha(O / n) for n in new},
           moved_to_archive={n: dict(to=str((A / n).relative_to(O).as_posix()), sha256=sha(A / n)) for n in gone},
           existing_files_checked_unchanged=265 - len(diff) - len(gone), volumes_mm3=vol, changed_dimensions=dims,
           PX2=dict(errors_after_rebuild={"Preload": px["Preload"]["errors"], "Load": px["Load"]["errors"]}, parts={c: [was[c]["n"], px[c]["n"]] for c in px}, saved=True,
                    clash_mm3_changed_old_new={c: low(c) for c in px}, new_clashes=[k for c in px for k in px[c]["clash_mm3"] if k not in was[c]["clash_mm3"]],
                    note="A. Slider-1 in Load is SolidWorks' 'needs a rebuild' mark (a warning, code 1); A. Slider itself has no error; gone in Preload after one rebuild"),
           lever=dict(full_swing="docs/cad/BOW-EDITS-CAD/swing.json", stop_bolt_under_hub_mm=sw["cover_new"], magnets_folded_gap_mm=sw["magnets_new"]["gap_z_mm"]))
for n in rec["moved_to_archive"]:
    pass
(R / "data/cad_snapshots/2026-12-28_BOW-EDITS-CAD.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
c = R / "data/cad_snapshots/classification.json"
s = c.read_bytes().decode("utf-8")
if "2026-12-28_BOW-EDITS-CAD.json" not in s:
    k = '  "2026-12-28_SMALL-EDITS-CAD.json":'
    assert s.count(k) == 1
    s = s.replace(k, '  "2026-12-28_BOW-EDITS-CAD.json": "not read yet: BOW-EDITS-CAD change record (solid limb-tip clamps with opened pocket ends, caps, spacers and their screws out, cam axle drawn 26.2; block magnet across the inner plates instead of the steel strip; lever pivot 31.4 in closed holes, hub R5.7; headed carriage pins; two slots on the safety bolt; mid arms and trigger tip kept apart at the rear stop): hashes before/after, volumes, dimensions, clashes; no drift row comes from it",\n' + k)
    json.loads(s)
    c.write_bytes(s.encode("utf-8"))
for a, b in (("tables.json", "tables.json"), ("real.jsonl", "real_runs.jsonl")):
    (HERE / b).write_text((W / a).read_text(encoding="utf-8").rstrip() + "\n", encoding="utf-8", newline="\n")
print("new clashes", rec["PX2"]["new_clashes"], "changed", rec["PX2"]["clash_mm3_changed_old_new"], vol)
