"""hashes.py zip: every CAD file equals the backup zip. hashes.py after: what differs from hashes_before.txt."""
import hashlib, sys, zipfile
from pathlib import Path
CAD = Path("C:/Users/gabri/OneDrive/PX2")
ZIP = CAD / "_backups/PX2_backup_2026-12-31_CAD-HASH-2027_run2.zip"
old = {l[67:]: l[:64] for l in Path(__file__).with_name("hashes_before.txt").read_text(encoding="utf-8").splitlines()}
old = {k.lstrip("./"): v for k, v in old.items()}
sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
if sys.argv[1] == "zip":
    with zipfile.ZipFile(ZIP) as z:
        assert z.testzip() is None
        names = set(z.namelist())
        miss = [k for k in old if k not in names]
        bad = [k for k in old if k in names and sha(z.read(k)) != old[k]]
    print(len(old), "files; not in the zip:", miss, "; differ from the zip:", bad)
now = {str(p.relative_to(CAD)).replace("\\", "/"): p for p in CAD.rglob("*.SLD*") if not str(p.relative_to(CAD)).startswith(("_", "Handoff")) and not p.name.startswith("~$") and (p.suffix.upper() in (".SLDPRT", ".SLDASM", ".SLDDRW") or str(p.relative_to(CAD)).replace("\\", "/") in old)}
new = {k: sha(p.read_bytes()) for k, p in now.items()}
print("changed:", *[f"\n  {k} {old[k][:12]} -> {new[k][:12]}" for k in sorted(old) if k in new and new[k] != old[k]], "\ngone:", sorted(set(old) - set(new)), "\nnew:", [(k, new[k][:12]) for k in sorted(set(new) - set(old))], "\nsame:", sum(new.get(k) == v for k, v in old.items()))
