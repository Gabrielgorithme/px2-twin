"""The fresh backup before saving in his CAD (coordinator 12-25): the same folders as the run's own zips, read back and compared file by file."""
import hashlib
import os
import zipfile

CAD = "C:/Users/gabri/OneDrive/PX2"
OLD = CAD + "/_backups/PX2_backup_2026-12-25_DRYFIRE-PARTS-CAD_run2.zip"
NEW = CAD + "/_backups/PX2_backup_2026-12-25_MOUNT-TAKEUP_run2.zip"
sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
assert not os.path.exists(NEW), NEW
with zipfile.ZipFile(OLD) as z:
    old = {n: sha(z.read(n)) for n in z.namelist() if not n.endswith("/")}
tops = {n.split("/")[0] for n in old if "/" in n}
files = [fn for fn in os.listdir(CAD) if os.path.isfile(CAD + "/" + fn) and fn.lower().endswith((".sldasm", ".sldprt", ".slddrw"))]
for t in sorted(tops):
    for root, _, fs in os.walk(CAD + "/" + t):
        files += [os.path.relpath(os.path.join(root, f), CAD).replace(os.sep, "/") for f in fs if not f.startswith("~$")]
with zipfile.ZipFile(NEW, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(CAD + "/" + f, f)
with zipfile.ZipFile(NEW) as z:
    assert z.testzip() is None
    new = {n: sha(z.read(n)) for n in z.namelist()}
assert all(new[f] == sha(open(CAD + "/" + f, "rb").read()) for f in files)
print(len(new), "files, read back equal to the disk;", "against the 12-25 zip: changed", sorted(k for k in new if k in old and new[k] != old[k]),
      "new", sorted(set(new) - set(old))[:10], "gone", sorted(set(old) - set(new))[:10])
