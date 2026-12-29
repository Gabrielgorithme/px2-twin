"""CARRIAGE-TAPE-CAD: change record in data/cad_snapshots with its classification line. Reads hashes_before.txt here and his files; writes only in the repository."""
import hashlib, json, re
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; CAD = Path("C:/Users/gabri/OneDrive/PX2")
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
old = {}
for ln in (H / "hashes_before.txt").read_text(encoding="utf-8").splitlines():
    h, n = re.split(r"\s+\*?", ln.strip(), maxsplit=1); old[n] = h
now = {f.relative_to(CAD).as_posix(): sha(f) for d in ("Assemblies", "Components", "Fasteners", "Bearings", "Materials") for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
assert set(ch) == {"Assemblies/A. Slider.SLDASM", "Assemblies/PX2.SLDASM", "Components/IgliCoating.SLDPRT", "Components/PlateSliderV3.SLDPRT", "Components/PlateSliderV3_M.SLDPRT", "Components/SliderSpacer.SLDPRT"}, sorted(ch)
assert set(new) == {"Materials/PX2 Tape.sldmat"}, sorted(new)
rec = {"task": "CARRIAGE-TAPE-CAD", "date": "2026-12-29", "label": "simulated (read from the CAD, SolidWorks 2025)", "approval": "Gabriel 12-29: tape on the outer sides, thicker sliders in the room it leaves; spec run2/specs/CARRIAGE-TAPE-CAD.md",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-29_CARRIAGE-TAPE-CAD_run2.zip"}, "changed_files": ch, "new_files": new,
       "volumes_mm3": {"PlateSliderV3": {"before": 959.569, "after": 1066.37, "mass_g": 2.996}, "PlateSliderV3_M": {"before": 915.382, "after": 1021.164, "mass_g": 2.869},
                       "SliderSpacer": {"before": 177.654, "after": 182.209, "mass_g": 0.512}, "IgliCoating": {"before": 1195.179, "after": 675.922, "mass_g": 1.352}},
       "places_abs_y_mm": {"carriage_lane": [7.85, 10.1], "carriage_head_inner": 4.0, "tape": [10.2, 10.5], "inner_plate_outer_face": 7.5}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots/2026-12-29_CARRIAGE-TAPE-CAD.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"; s = f.read_text(encoding="utf-8")
if "2026-12-29_CARRIAGE-TAPE-CAD.json" not in s:
    a = '  "2026-12-29_HANDLE-LOOK-CAD.json"'; assert s.count(a) == 1
    s = s.replace(a, '  "2026-12-29_CARRIAGE-TAPE-CAD.json": "not read yet: CARRIAGE-TAPE-CAD change record (carriage plates 2.25 in the lane, spacer 8.00, PTFE tape 0.30 on the two outer plates, inner sheets out): SHA-256 before/after, volumes, places; the twin\'s plate band, hook edge and liner checks follow at CAD-RESYNC-BOW",\n' + a)
    json.loads(s); f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch), sorted(new))
