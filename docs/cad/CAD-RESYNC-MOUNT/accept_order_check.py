"""CAD-RESYNC-MOUNT: the accept commands of the handoff replayed on a scratch copy of the reference, in order (nothing written). First the read of 12-26 (HOLDER-CAD's),
which then closes; then this task's read of 12-27, where only the folding handle's parts may still refuse.

    python docs/cad/CAD-RESYNC-MOUNT/accept_order_check.py"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(Path(__file__).resolve().parent)]
from mesh_set import ACCEPT, HANDLE, HANDLE_NEW  # noqa: E402
from tools import cad_sync as cs  # noqa: E402

ref, reg = cs.load_reference(), cs.load_registry()
left = lambda rec: sorted({f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]})  # noqa: E731
q = lambda names: " ".join(f'"{n}"' if " " in n else n for n in names)  # noqa: E731
for name, pick in (("2026-12-26_holdercad", None), ("2026-12-27_resyncmount", ACCEPT)):
    f = REPO / f"data/cad_sync/pending/{name}.json"
    rec = json.loads(f.read_text(encoding="utf-8"))
    was = left(rec)
    take = [p for p in was if pick is None or not p.startswith((*HANDLE, *HANDLE_NEW))]
    cs.accept_parts(ref, rec, take, "scratch", reg)
    print(f"python -m tools.cad_sync accept {q(take)} --by CAD-RESYNC-MOUNT --record data/cad_sync/pending/{name}.json")
    print("  still refused:", left(rec))
