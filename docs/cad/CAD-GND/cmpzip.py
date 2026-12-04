import zipfile, os
r = r"C:\Users\gabri\OneDrive\PX2\_backups"
a = set(n.replace(chr(92),'/').lower() for n in zipfile.ZipFile(os.path.join(r,"PX2_backup_2026-12-04_CAD-STR_run2.zip")).namelist())
b = set(n.replace(chr(92),'/').lower() for n in zipfile.ZipFile(os.path.join(r,"PX2_backup_2026-12-04_CAD-GND.zip")).namelist())
print(len(a), len(b), len(a-b), len(b-a)); print(sorted(a-b)[:15]); print(sorted(b-a)[:10])
