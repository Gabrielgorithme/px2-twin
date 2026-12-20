"""Inventory of Gabriel's CAD folder: size, mtime, sha256 of every SolidWorks file (read-only)."""
import hashlib, json, sys, os
from pathlib import Path
root = Path(r"C:/Users/gabri/OneDrive/PX2")
skip = {"_backups", "_archive", "STEP"}
out = {}
for p in sorted(root.rglob("*")):
    rel = p.relative_to(root)
    if rel.parts[0] in skip or not p.is_file():
        continue
    if p.suffix.upper() not in (".SLDPRT", ".SLDASM", ".SLDDRW"):
        continue
    if p.name.startswith("~$"):
        continue
    st = p.stat()
    out[rel.as_posix()] = dict(size=st.st_size, mtime=st.st_mtime, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
Path(sys.argv[1]).write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print(len(out), "files")
