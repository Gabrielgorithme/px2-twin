"""CAD-RESYNC-MOUNT: the cad_sync read and guard (tools/cad_sync.py, unchanged), with the assembly STEP written into the
repo instead of OneDrive\\PX2\\STEP (Gabriel 12-22: "Don't export for machining"; nothing is written in his folder).

    python docs/cad/CAD-RESYNC-MOUNT/read_cad.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

OUT = REPO / "data" / "cad_exports" / "2026-12-27_CAD-RESYNC-MOUNT_raw"
OUT.mkdir(exist_ok=True)
_read = cs.sw_export_and_read
cs.sw_export_and_read = lambda *a, **k: _read(*a, **{**k, "step_dir": OUT})
sys.exit(cs.main(["cosmetic", "--no-mesh", "--task", "CAD-RESYNC-MOUNT", "--tag", "resyncmount"]))
