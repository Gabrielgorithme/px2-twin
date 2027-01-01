"""SCREW-HEADS-CAD: his files against the backup, file by file -> data/cad_snapshots/2027-01-01_SCREW-HEADS-CAD.json and its classification line. Writes only in the repository."""
import hashlib
import json
import zipfile
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
Z = CAD / "_backups/PX2_backup_2027-01-01_SCREW-HEADS-CAD_run2.zip"
NAME = "2027-01-01_SCREW-HEADS-CAD.json"
VOL = {"FrontLimbHolder": (2816.041, 3580.161), "RearLimbHolder": (12874.436, 14947.205), "RiserStock": (34554.557, 34598.288), "RiserLeft": (34554.557, 34598.288), "RiserRight": (34554.817, 34598.548), "LimbCushion": (2127.6, 2127.6),
       "10x12 Dowel": (924.858, 964.128), "SliderBody_OutPlateV2": (7883.379, 7868.535), "MirrorSliderBody_OutPlateV2": (7883.379, 7889.646), "M3x10 Countersunk": (None, 84.907), "M3x25 Countersunk": (None, 188.109), "M4x10 LowHead": (None, 223.603)}
ASM = {"A. Riser", "A. Slider", "PX2"}
with zipfile.ZipFile(Z) as z:
    old = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith("/") and "~$" not in n}
now = {str(f.relative_to(CAD)).replace("\\", "/"): hashlib.sha256(f.read_bytes()).hexdigest() for d in sorted({n.split("/")[0] for n in old if "/" in n}) for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if "/" in n and now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
assert {Path(n).stem for n in ch} | {Path(n).stem for n in new} == set(VOL) | ASM and len(new) == 3 and all(v["after"] for v in ch.values()), (list(ch), list(new))
rec = {"task": "SCREW-HEADS-CAD", "date": "2027-01-01", "label": "simulated (read from the CAD, SolidWorks 2027)", "approval": "Gabriel 2027-01-01 16:19 \"All three places\"; sizes docs/screws/SIZES.md",
       "backup": {"before": "PX2/_backups/" + Z.name}, "changed_files": ch, "new_files": new, "volumes_mm3": {k: {"before": a, "after": b} for k, (a, b) in VOL.items()}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / NAME).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if NAME not in s:
    a = '  "2027-01-01_HANDLE-SKIN-CAD.json"'
    assert s.count(a) == 1
    s = s.replace(a, f'  "{NAME}": "not read yet: SCREW-HEADS-CAD change record (sunk screw heads: both limb holders 1 mm thicker, riser front holes M3, bow body front screw countersunk, pin 12.5, three new screw files): SHA-256 before/after, volumes; no drift row comes from it, the twin follows at the next CAD resync",\n' + a)
    json.loads(s)
    f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files compared")
for n, v in {**ch, **new}.items():
    print(n, (v["before"] or "new")[:8], "->", v["after"][:8])
