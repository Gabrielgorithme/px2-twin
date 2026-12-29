"""CAD-RESYNC-BOW: the two bolts whose material this task set (coordinator, 12-29), put into the record of the read made just before. Also proves that no other CAD file changed.

    python docs/cad/CAD-RESYNC-BOW/bolt_material.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

REC = ROOT / "data/cad_sync/pending/2026-12-29_resyncbow.json"
NEW = {"M3x10": ("Fasteners/M3/M3x10.SLDPRT", 1.0097), "M4x10": ("Fasteners/M4/M4x10.SLDPRT", 2.0329)}      # g, read back from the saved files by SolidWorks
rec = cs.read_json(REC)
F, now = rec["cad_files"]["files"], S.cad_file_list()
assert set(F) == set(now)
moved = sorted(k for k in now if cs.sha256(S.PX2_DIR / k) != F[k]["sha256"])
assert moved in (sorted(f for f, _ in NEW.values()), []), moved
log = {"label": "read (SolidWorks, saved files)", "task": "CAD-RESYNC-BOW", "asked_by": "COORDINATOR 2026-12-29", "backup": "OneDrive/PX2/_backups/PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2_round2.zip",
       "what": "material Alloy Steel (SOLIDWORKS Materials) set, none before; black (dark powdercoat) kept, now on the body over the material's own bright look; shape unchanged, 0 rebuild errors",
       "other_files_identical": len(now) - len(NEW), "changed_files": {}}
for n, (f, g) in NEW.items():
    was = dict(F[f])
    F[f] = {"size": now[f][0], "mtime_ns": now[f][1], "sha256": cs.sha256(S.PX2_DIR / f)}
    q = rec["parts"][n]
    log["changed_files"][f] = {"before": was["sha256"], "after": F[f]["sha256"], "mass_g": [q["mass_g"], g], "volume_mm3": q["volume_mm3"]}
    q.update(material="Alloy Steel", density_g_cm3=7.7, mass_g=round(q["volume_mm3"] * 7.7 / 1e3, 6))
    assert abs(q["mass_g"] - g) < 1e-3
rec["cad_files"]["sha256"] = hashlib.sha256(json.dumps(F, sort_keys=True).encode()).hexdigest()
rec["cad_files"]["note"] = "M3x10 and M4x10: read again after this task set their material (data/cad_snapshots/2026-12-29_CAD-RESYNC-BOW.json)"
if moved:
    cs.write_json(REC, rec)
    (ROOT / "data/cad_snapshots/2026-12-29_CAD-RESYNC-BOW.json").write_text(json.dumps(log, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(log, indent=1), moved)
