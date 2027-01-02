"""TENS-BAR-CAD: every CAD file against the backup zip (SHA-256). python files.py [out.json]"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

CAD = Path.home() / "OneDrive/PX2"
z = zipfile.ZipFile(CAD / "_backups/PX2_backup_2027-01-02_TENS-BAR-CAD_run2.zip")
sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
was = {n: sha(z.read(n)) for n in z.namelist() if not n.endswith("/")}
now = {n: sha((CAD / n).read_bytes()) if (CAD / n).exists() else None for n in was}
new = [str(p.relative_to(CAD)).replace("\\", "/") for d in {n.split("/")[0] for n in was} for p in (CAD / d).rglob("*") if p.is_file() and p.suffix.upper() in (".SLDPRT", ".SLDASM", ".SLDDRW") and not p.name.startswith("~$") and str(p.relative_to(CAD)).replace("\\", "/") not in was]
nut = next(n for n in was if n.endswith("NutV2.SLDPRT"))
o = {"backup": Path(z.filename).name, "files compared": len(was), "changed": {n: [was[n], now[n]] for n in was if was[n] != now[n]}, "new": new, "NutV2 unchanged": was[nut] == now[nut]}
print(json.dumps(o, indent=1))
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
