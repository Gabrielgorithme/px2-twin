"""KNURL-REAL: change record in data/cad_snapshots with its classification line. Compares his files with the tested backup, file by file; writes only in the repository."""
import hashlib
import json
import zipfile
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
Z = CAD / "_backups/PX2_backup_2027-01-01_KNURL-REAL_run2.zip"
NAME = "2027-01-01_KNURL-REAL.json"
VOL = {"HandleWoodLeft": (5579.329, 5612.233, 3.5357), "HandleWoodRight": (6382.294, 6415.466, 4.0417)}
with zipfile.ZipFile(Z) as z:
    assert z.testzip() is None
    old = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith("/") and "~$" not in n}
now = {str(f.relative_to(CAD)).replace("\\", "/"): hashlib.sha256(f.read_bytes()).hexdigest() for d in sorted({n.split("/")[0] for n in old if "/" in n}) for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if "/" in n and now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
assert {Path(n).stem for n in ch} == set(VOL) and not new, (list(ch), list(new))
rec = {"task": "KNURL-REAL", "date": "2027-01-01", "label": "simulated (read from the CAD, SolidWorks 2027)", "approval": "Gabriel 2027-01-01, run2/specs/KNURL-REAL.md \"would be better if CAD showed how it will actually look\"",
       "backup": {"before": "PX2/_backups/" + Z.name}, "changed_files": ch, "new_files": new, "volumes_mm3": {k: {"before": a, "after": b, "mass_g": m} for k, (a, b, m) in VOL.items()}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / NAME).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(old), "files;", *ch, "| new", *new, sep="\n ")
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if NAME not in s:
    a = '  "2027-01-01_HANDLE-SKIN-CAD.json"'
    assert s.count(a) == 1
    s = s.replace(a, f'  "{NAME}": "not read yet: KNURL-REAL change record (folding handle: the two side woods\' knurl drawn as the 2 mm ball leaves it, same passes, pitch and depth): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s meshes follow at the next CAD resync",\n' + a)
    json.loads(s)
    f.write_text(s, encoding="utf-8", newline="\n")
