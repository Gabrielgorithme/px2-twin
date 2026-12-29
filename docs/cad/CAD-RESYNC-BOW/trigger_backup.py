"""CAD-RESYNC-BOW: before the trigger corner's edit: a tested zip of every CAD file, the hash list, and a rehearsal copy. No SolidWorks."""
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402
from tools import cad_sync_sw as S  # noqa: E402

ZIP = S.PX2_DIR / "_backups/PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2_round3.zip"
COPY = Path("C:/PX2work/sw_jobs/CAD-RESYNC-BOW/copy")
assert not ZIP.exists() and not COPY.exists()
files = {f: cs.sha256(S.PX2_DIR / f) for f in S.cad_file_list()}
rec = cs.read_json(ROOT / "data/cad_sync/records/2026-12-29_resyncbow.json")["cad_files"]["files"]
print(len(files), "files; different from the 12-29 read:", [f for f in files if f not in rec or rec[f]["sha256"] != files[f]])
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(S.PX2_DIR / f, f)
with zipfile.ZipFile(ZIP) as z:
    assert z.testzip() is None and len(z.namelist()) == len(files)
for f in files:
    (COPY / f).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(S.PX2_DIR / f, COPY / f)
    assert cs.sha256(COPY / f) == files[f]
(Path(__file__).parent / "trigger_hashes_before.json").write_text(json.dumps(files, indent=0) + "\n", encoding="utf-8", newline="\n")
print("backup", ZIP, round(ZIP.stat().st_size / 1e6), "MB, tested; copy", COPY)
