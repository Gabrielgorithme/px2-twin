"""CAD-RESYNC-1220 (copy of CAD-RESYNC-1219 searbush_reread.py): SEAR-BUSH's re-read check (docs/sear_bush/reread_check.py, unchanged) run on this task's 12-21
cad_sync record, written here instead of over SEAR-BUSH's own docs/sear_bush/reread_check.json.

    python docs/cad/CAD-RESYNC-1219/searbush_reread.py  -> docs/cad/CAD-RESYNC-1219/searbush_reread_2026-12-21.json
Labels: measured (CAD as saved, read by cad_sync); expectations from the spec and SEAR-BUSH's change log.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs" / "sear_bush"))
import reread_check as R  # noqa: E402

R.OUT = HERE / "searbush_reread_2026-12-21.json"
if __name__ == "__main__":
    R.main(str(ROOT / "data" / "cad_sync" / "pending" / "2026-12-21_resync1220.json"))
