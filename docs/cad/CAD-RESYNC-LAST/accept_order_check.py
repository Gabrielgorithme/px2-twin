"""CAD-RESYNC-LAST: the handoff's accept and close order replayed on an in-memory copy of data/cad_sync/reference.json (nothing
written). `pending --close` re-runs the guard on the refusal's own record, so an older refusal closes only while the reference holds
that day's parts: each record is accepted and closed in the order of the reads, today's last. Prints the commands.

    python docs/cad/CAD-RESYNC-LAST/accept_order_check.py
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

READS = ("2026-12-23_safepocket", "2026-12-23_searrounds", "2026-12-23_stopblockkeep", "2026-12-25_resynclast")
ALSO = ["Tensioner", "BoltGuide", "Sear"]     # changed under the guard's 1 %: named so that the reference holds today's values

if __name__ == "__main__":
    ref, reg = json.loads(cs.REFERENCE.read_text(encoding="utf-8")), cs.load_registry()
    bad = 0
    for r in READS:
        f = f"data/cad_sync/pending/{r}"
        rec = cs.read_json(REPO / f"{f}.json")
        still = lambda: sorted({x["part"] for x in cs.guard(rec["parts"], ref, reg)["findings"] if x["refuse"]})  # noqa: E731, B023
        parts = still() + (ALSO if r == READS[-1] else [])
        cs.accept_parts(ref, rec, parts, "dry run", reg)
        left = still()
        bad += bool(left)
        print(f"python -m tools.cad_sync accept {' '.join(json.dumps(p) if ' ' in p else p for p in parts)} --by CAD-RESYNC-LAST --record {f}.json")
        print(f"python -m tools.cad_sync pending --close {f}.pending.json --by CAD-RESYNC-LAST" + (f"    # WOULD FAIL: {left}" if left else ""))
    sys.exit(bad)
