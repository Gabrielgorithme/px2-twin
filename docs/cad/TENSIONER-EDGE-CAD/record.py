"""TENSIONER-EDGE-CAD: change record in data/cad_snapshots with its classification line. Reads hashes_before.txt here and the CAD folder given; writes only in the repository.

    python docs/cad/TENSIONER-EDGE-CAD/record.py <CAD folder>"""
import hashlib, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; CAD = Path(sys.argv[1])
old = {l[66:]: l[:64] for l in (H / "hashes_before.txt").read_text(encoding="utf-8").splitlines()}
now = {n: hashlib.sha256((CAD / n).read_bytes()).hexdigest() for n in old}
ch = {n: {"before": h, "after": now[n]} for n, h in old.items() if now[n] != h}
assert set(ch) == {"Components/Tensioner.SLDPRT"}, sorted(ch)
N = "2026-12-30_TENSIONER-EDGE-CAD.json"
rec = {"task": "TENSIONER-EDGE-CAD", "date": "2026-12-30", "label": "simulated (read from the CAD, SolidWorks 2025)", "approval": "geometry for margin without asking (rule of 12-21); spec run2/specs/TENSIONER-EDGE-CAD.md; coordinator's go after the rehearsal, 12-30",
       "backup": {"before": "PX2/_backups/PX2_backup_2026-12-30_TENSIONER-EDGE-CAD_run2.zip"}, "changed_files": ch,
       "dimensions": {"Block_Z@Sketch_CornerRib": {"before": 10.55, "after": 9.55}, "Slope_A@Sketch_CornerRib": {"before": 116.5, "after": 135.0}, "Rib_R@Sketch_CornerRib": {"before": 4.0, "after": 5.5}, "Rib_Y@Sketch_CornerRib": {"before": 6.65, "after": 6.0},
                      "Climb_A@Sketch_RibDirection": {"before": 19.5, "after": 28.0}, "Rib_L@Boss_CornerRib": {"before": 14.0, "after": 10.5}, "Valley_R@Fillet_RibValley": {"before": None, "after": 3.0}, "LowEdge_W@Chamfer_LowRear": {"before": None, "after": 1.3}, "LowEdge_A@Chamfer_LowRear": {"before": None, "after": 45.0}},
       "volumes_mm3": {"Tensioner": {"before": 28532.888, "after": 28526.92, "mass_g": 80.161}},
       "rebuild_errors": 0, "files_compared": len(old)}
(R / "data/cad_snapshots" / N).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
f = R / "data/cad_snapshots/classification.json"; s = f.read_text(encoding="utf-8")
if N not in s:
    a = '  "2026-12-29_HANDLE-LIP-CAD.json"'; assert s.count(a) == 1
    s = s.replace(a, '  "%s": "not read yet: TENSIONER-EDGE-CAD change record (Tensioner: rib under the rear corner without a ledge, hollow round R3, low edge broken 1.3 x 45, both hands): SHA-256 before/after, dimensions, volume; no drift row comes from it, the twin\'s mesh follows at the next CAD resync",\n' % N + a)
    json.loads(s); f.write_text(s, encoding="utf-8", newline="\n")
print(len(old), "files;", sorted(ch))
