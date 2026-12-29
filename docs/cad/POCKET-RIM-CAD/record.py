"""POCKET-RIM-CAD: change record in data/cad_snapshots with its classification line. Reads hashes_before.txt here and his files; writes only in the repository."""
import hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; CAD = Path("C:/Users/gabri/OneDrive/PX2")
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
old = {l[66:]: l[:64] for l in (H / "hashes_before.txt").read_text(encoding="utf-8").splitlines()}
now = {f.relative_to(CAD).as_posix(): sha(f) for d in ("Assemblies", "Components", "Fasteners", "Bearings", "Materials") for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
assert set(now) == set(old), set(now) ^ set(old)
ch = {n: {"before": h, "after": now[n]} for n, h in old.items() if now[n] != h}
assert set(ch) == {"Components/SliderBody_SlotMaster.SLDPRT", "Components/SliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT"}, sorted(ch)
E = json.loads((H / "edit_saved.json").read_text(encoding="utf-8")); N = "2026-12-29_POCKET-RIM-CAD.json"
vol = {n: {"before": E["before"][n]["volume_mm3"], "after": E["after"][n]["volume_mm3"], "mass_g": 35.478} for n in ("SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2")}
rec = {"task": "POCKET-RIM-CAD", "date": "2026-12-29", "label": "simulated (read from the CAD, SolidWorks 2025)",
       "approval": "geometry for margin without asking (Gabriel 12-21); spec run2/specs/POCKET-RIM-CAD.md; SliderBody_SlotMaster added by the coordinator's answer of 12-29",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2.zip"}, "changed_files": ch,
       "dimensions_mm": {"Nose_X@MidPocket@SliderBody_SlotMaster": {"before": 14.2, "after": 14.0}}, "volumes_mm3": vol,
       "same_solid_before_and_after_rebuild": {n: v for n, v in E["after"].items() if E["before"][n] == v}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / N).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"; s = f.read_text(encoding="utf-8")
if N not in s:
    a = '  "2026-12-29_CARRIAGE-TOOTH-CAD.json"'; assert s.count(a) == 1
    s = s.replace(a, '  "%s": "not read yet: POCKET-RIM-CAD change record (both inner plates: front edge of the carriage notch 0.22 mm further out, Nose_X 14.2 to 14.0 in SliderBody_SlotMaster): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s mesh follows at CAD-RESYNC-BOW",\n' % N + a)
    json.loads(s); f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch))
