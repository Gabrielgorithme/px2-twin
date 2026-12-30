"""RISER-CORNER-CAD: change record in data/cad_snapshots with its classification line. Reads hashes_before.txt here and the CAD folder given; writes only in the repository.

    python docs/cad/RISER-CORNER-CAD/record.py <CAD folder>"""
import hashlib, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; CAD = Path(sys.argv[1])
old = {l[66:]: l[:64] for l in (H / "hashes_before.txt").read_text(encoding="utf-8").splitlines()}
now = {f.relative_to(CAD).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for d in ("Assemblies", "Components", "Fasteners", "Bearings", "Materials") for f in (CAD / d).rglob("*") if f.is_file() and "~$" not in f.name}
assert set(now) == set(old), set(now) ^ set(old)
ch = {n: {"before": h, "after": now[n]} for n, h in old.items() if now[n] != h}
assert set(ch) == {f"Components/{n}.SLDPRT" for n in ("RiserStock", "RiserLeft", "RiserRight")}, sorted(ch)
N = "2026-12-30_RISER-CORNER-CAD.json"
rec = {"task": "RISER-CORNER-CAD", "date": "2026-12-30", "label": "simulated (read from the CAD, SolidWorks 2025)", "approval": "geometry for margin without asking (rule of 12-21); spec run2/specs/RISER-CORNER-CAD.md; coordinator's go after the rehearsal, 12-30",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2_round4.zip"}, "changed_files": ch,
       "dimensions_mm": {"BodyCorner_R@Sketch4 (RiserStock)": {"before": "3.0, shared with the other window corners", "after": 6.0}},
       "volumes_mm3": {"RiserStock": {"before": 34400.608, "after": 34554.557}, "RiserLeft": {"before": 34400.608, "after": 34554.557, "mass_g": 97.098}, "RiserRight": {"before": 34400.92, "after": 34554.817, "mass_g": 97.099}},
       "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / N).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"; s = f.read_text(encoding="utf-8")
if N not in s:
    a = '  "2026-12-29_HANDLE-LIP-CAD.json"'; assert s.count(a) == 1
    s = s.replace(a, '  "%s": "not read yet: RISER-CORNER-CAD change record (both riser halves: window corner by the body R3 to R6): SHA-256 before/after, volumes; no drift row comes from it, the twin\'s riser mesh and masses follow at CAD-RESYNC-RISER",\n' % N + a)
    json.loads(s); f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch))
