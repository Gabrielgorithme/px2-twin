import hashlib, json, os, sys
from pathlib import Path
root=Path(r"C:/Users/gabri/OneDrive/PX2")
out={}
for p in root.rglob("*"):
    rel=p.relative_to(root).as_posix()
    if rel.split("/")[0] in ("_archive","_backups") or p.name.startswith("~$"): continue
    if p.suffix.upper() not in (".SLDPRT",".SLDASM",".SLDDRW"): continue
    st=p.stat(); out[rel]=dict(size=st.st_size,mtime=st.st_mtime,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
json.dump(out,open(sys.argv[1],"w",newline="\n"),indent=1,sort_keys=True)
print(len(out))
