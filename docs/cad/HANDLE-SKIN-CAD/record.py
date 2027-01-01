"""HANDLE-SKIN-CAD: change record in data/cad_snapshots with its classification line, and compare.json from scratch/cad/cmp (against.py, bow_split.py). Compares his files with the backup, file by file; writes only in the repository."""
import hashlib
import json
import zipfile
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
Z = CAD / "_backups/PX2_backup_2027-01-01_HANDLE-SKIN-CAD_run2.zip"
NAME = "2027-01-01_HANDLE-SKIN-CAD.json"
VOL = {"HandleCheekLeft": (1802.64, 1826.494, 1.1507), "HandleCheekRight": (1832.942, 1826.618, 1.1508), "HandleStock": (16146.813, 16094.283, 43.4546), "HandleLeft": (15668.896, 15616.369, 42.1642),
       "HandleRight": (14767.643, 14715.004, 39.7305), "HandleBowPiece": (16295.14, 16306.04, 45.82)}
with zipfile.ZipFile(Z) as z:
    old = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith("/") and "~$" not in n}
now = {str(f.relative_to(CAD)).replace("\\", "/"): hashlib.sha256(f.read_bytes()).hexdigest() for d in sorted({n.split("/")[0] for n in old if "/" in n}) for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if "/" in n and now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
assert {Path(n).stem for n in ch} == set(VOL) and not new, (list(ch), list(new))
rec = {"task": "HANDLE-SKIN-CAD", "date": "2027-01-01", "label": "simulated (read from the CAD, SolidWorks 2027)", "approval": "Gabriel 2027-01-01 16:32 \"Yes, put it in\"; sizes docs/handles/skin/CAD.md",
       "backup": {"before": "PX2/_backups/" + Z.name}, "changed_files": ch, "new_files": new, "volumes_mm3": {k: {"before": a, "after": b, "mass_g": m} for k, (a, b, m) in VOL.items()}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / NAME).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(old), "files;", *ch, "| new", *new, sep="\n ")
c = {"label": "simulated geometry: saved files' exports against docs/handles/skin/step, mm, frame B"}
c.update({p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((R / "scratch/cad/cmp").glob("*.json"))})
(Path(__file__).parent / "compare.json").write_text(json.dumps(c, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if NAME not in s:
    a = '  "2027-01-01_HANDLE-REAR-CAD.json"'
    assert s.count(a) == 1
    s = s.replace(a, f'  "{NAME}": "not read yet: HANDLE-SKIN-CAD change record (folding handle: one clean skin cut across both upper woods, the metal strip in HandleStock with HandleLeft and HandleRight, and the bow piece\'s two ends): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s meshes follow at the next CAD resync",\n' + a)
    json.loads(s)
    f.write_text(s, encoding="utf-8", newline="\n")
