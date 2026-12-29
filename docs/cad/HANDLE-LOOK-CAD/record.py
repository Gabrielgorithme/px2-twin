"""HANDLE-LOOK-CAD: the change record in data/cad_snapshots with its classification line. Reads scratch/hashes_before.txt and his files; writes only in the repository."""
import hashlib
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parents[3]
CAD = Path("C:/Users/gabri/OneDrive/PX2")
VOL = {"HandleBowPiece": (16159.3, 15950.33, 44.82), "HandleBoneLeft": (33846.743, 33812.754, 95.01), "HandleBoneRight": (40618.766, 40584.685, 114.04), "HandleLever": (919.678, 910.411, 2.56), "HandleKey": (3058.002, 3056.635, 8.59), "M6x18": (None, None, 7.05)}
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
old = {}
for ln in (R / "scratch/hashes_before.txt").read_text(encoding="utf-8").splitlines():
    h, n = re.split(r"\s+\*?", ln.strip(), maxsplit=1)
    old[n] = h
now = {str(f.relative_to(CAD)).replace("\\", "/"): sha(f) for d in ("Assemblies", "Components", "Fasteners", "Bearings", "Materials") for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
ch = {n: {"before": h, "after": now.get(n)} for n, h in old.items() if now.get(n) != h}
new = {n: {"before": None, "after": h} for n, h in now.items() if n not in old}
rec = {"task": "HANDLE-LOOK-CAD", "date": "2026-12-29", "label": "simulated (read from the CAD, SolidWorks 2025)", "approval": "spec run2/specs/HANDLE-LOOK-CAD.md, shapes docs/handles/look/CAD.md with the coordinator's five changes",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-29_POSTS-SCREWS-CAD_run2.zip"}, "changed_files": ch, "new_files": new,
       "volumes_mm3": {k: {"before": a, "after": b, "mass_g": m} for k, (a, b, m) in VOL.items()}, "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots/2026-12-29_HANDLE-LOOK-CAD.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch), sorted(new))
f = R / "data/cad_snapshots/classification.json"
s = f.read_text(encoding="utf-8")
if "2026-12-29_HANDLE-LOOK-CAD.json" not in s:
    a = '  "2026-12-29_POSTS-SCREWS-CAD.json"'
    assert s.count(a) == 1
    s = s.replace(a, '  "2026-12-29_HANDLE-LOOK-CAD.json": "not read yet: HANDLE-LOOK-CAD change record (folding handle: bevels and rounds on bow piece, grip halves, lever and key, two M6x18 in A. Handles, single-solution cam mates in PX2): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s meshes follow at the next CAD resync",\n' + a)
    f.write_text(s, encoding="utf-8", newline="\n")
