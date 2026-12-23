"""CAD-RESYNC-NEXT: the handoff's accept / pending --close order replayed on an in-memory copy of data/cad_sync/reference.json
(nothing written): the close must pass and the guard on this read must PASS.

    python docs/cad/CAD-RESYNC-NEXT/accept_order_check.py
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

REC = REPO / "data/cad_sync/pending/2026-12-22_resyncnext.json"
GROUPS = (["Tensioner", "TriggerLeft", "TriggerRight", "TriggerReleaseBlock"], ["M6x16 Countersunk", "M6x20 Countersunk"],
          ["SearNeedle", "M4x14"], ["BoltGuide", "HandleLeft", "HandleRight", "IgliCoating", "PlateSliderV3_M", "M2.5x16"])
ref, rec, reg = json.loads(cs.REFERENCE.read_text(encoding="utf-8")), cs.read_json(REC), cs.load_registry()
for g in GROUPS:
    print("accept", g, "->", cs.accept_parts(ref, rec, g, "dry run", reg))
    left = sorted({f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]})
    print("   guard still refuses:", left)
sys.exit(bool(left))
