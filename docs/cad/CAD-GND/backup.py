import os, zipfile
root = r"C:\Users\gabri\OneDrive\PX2"
out = os.path.join(root, "_backups", "PX2_backup_2026-12-04_CAD-GND.zip")
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk(root):
        if os.path.abspath(d).startswith(os.path.join(root, "_backups")):
            continue
        for f in files:
            if f.startswith("~$"): continue
            if f.upper().endswith((".SLDPRT", ".SLDASM", ".SLDDRW")):
                p = os.path.join(d, f)
                z.write(p, os.path.relpath(p, root)); n += 1
with zipfile.ZipFile(out) as z:
    print("files", n, "testzip", z.testzip(), "size", os.path.getsize(out))
