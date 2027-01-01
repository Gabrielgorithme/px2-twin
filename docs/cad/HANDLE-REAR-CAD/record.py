"""HANDLE-REAR-CAD: change record in data/cad_snapshots with its classification line. Compares his files with the backup, file by file; writes only in the repository."""
import hashlib
import json
import zipfile
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
Z = CAD / "_backups/PX2_backup_2027-01-01_TENS-TIP-CONFIG_run2.zip"
NAME = "2027-01-01_HANDLE-REAR-CAD.json"
VOL = {"HandleBowPiece": (15950.33, 16295.14, 45.789), "HandleBoneLeft": (33812.754, 34440.432, 96.778), "HandleBoneRight": (40584.685, 41271.761, 115.974), "HandleWoodLeft": (5532.211, 5579.329, None),
       "HandleWoodRight": (6335.037, 6382.294, None), "HandleSeal": (None, 358.02, 0.437), "MirrorLimbClamp1": (5639.72, 5639.72, 15.848)}
with zipfile.ZipFile(Z) as z:
    old = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith("/") and "~$" not in n}
now = {str(f.relative_to(CAD)).replace("\\", "/"): hashlib.sha256(f.read_bytes()).hexdigest() for d in sorted({n.split("/")[0] for n in old if "/" in n}) for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if "/" in n and now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
rec = {"task": "HANDLE-REAR-CAD", "date": "2027-01-01", "label": "simulated (read from the CAD, SolidWorks 2025)",
       "approval": "Gabriel 2027-01-01 12:06 (shape and soft strip), R2 corner the same day, limb clamp's colour the same day; sizes docs/handles/rear/CAD.md. His redrawn upper woods were rejected and are not in the files",
       "backup": {"before": "PX2/_backups/" + Z.name}, "changed_files": ch, "new_files": new, "volumes_mm3": {k: {"before": a, "after": b, "mass_g": m} for k, (a, b, m) in VOL.items()}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / NAME).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(old), "files;", *ch, "| new", *new, sep="\n ")
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if NAME not in s:
    a = '  "2027-01-01_TENS-TIP-CONFIG.json"'
    assert s.count(a) == 1
    s = s.replace(a, f'  "{NAME}": "not read yet: HANDLE-REAR-CAD change record (folding handle: bow piece\'s rounded ends and R2 corner, grip halves carried up at the rear with the strip\'s pockets, side woods\' tip, new printed strip HandleSeal in A. Handles; lower right limb clamp\'s appearance): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s meshes follow at the next CAD resync",\n' + a)
    json.loads(s)
    f.write_text(s, encoding="utf-8", newline="\n")
