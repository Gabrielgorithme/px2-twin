"""STOP-LIP-CAD: change record in data/cad_snapshots with its classification line. Compares his files with the tested backup; writes only in the repository."""
import hashlib
import json
import zipfile
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
Z = CAD / "_backups/PX2_backup_2027-01-01_KNURL-REAL_run2_round2.zip"
NAME = "2027-01-02_STOP-LIP-CAD.json"
with zipfile.ZipFile(Z) as z:
    assert z.testzip() is None
    old = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith("/") and "~$" not in n}
now = {str(f.relative_to(CAD)).replace("\\", "/"): hashlib.sha256(f.read_bytes()).hexdigest() for d in sorted({n.split("/")[0] for n in old if "/" in n}) for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if "/" in n and now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
print(len(old), "files;", *ch, "| new", *new, sep="\n ")
assert list(ch) == ["Components/StopBlock98A.SLDPRT"] and not new
rec = {"task": "STOP-LIP-CAD", "date": "2027-01-02", "label": "simulated (read from the CAD, SolidWorks 2027)", "approval": "Gabriel 2027-01-02 on docs/cards/STOP-LIP-CAD_lip.png: \"Yes, put it in\"",
       "backup": {"before": "PX2/_backups/" + Z.name}, "changed_files": ch, "new_files": new, "volumes_mm3": {"StopBlock98A": {"before": 166.667, "after": 173.401}},
       "lip_mm": {"Lip_Step": 0.25, "Lip_T": 0.7, "Lip_H": 1.2}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / NAME).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if NAME not in s:
    a = '  "2027-01-01_KNURL-REAL.json"'
    assert s.count(a) == 1
    s = s.replace(a, f'  "{NAME}": "not read yet: STOP-LIP-CAD change record (sear\'s rubber stop block: a lip over the steel bar\'s lower edge): SHA-256 before/after, volumes; no drift row comes from it, the twin follows at CAD-RESYNC-BAR",\n' + a)
    json.loads(s)
    f.write_text(s, encoding="utf-8", newline="\n")
