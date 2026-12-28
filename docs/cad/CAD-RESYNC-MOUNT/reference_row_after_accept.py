"""CAD-RESYNC-MOUNT, for the coordinator, AFTER the accept commands in docs/handoffs/CAD-RESYNC-MOUNT.md: refresh the data/cad_sync/reference.json row of
data/cad_sync/derived.json with this task's read (record 2026-12-27_resyncmount) for every CAD file but the handle's.

The folding handle's parts are not accepted (CAD-RESYNC-HANDLE's), so its files and the two assemblies that hold them keep the hash of the last accepted read and
stay listed by cad_stale. Refuses (exit 1, nothing written) while the guard still refuses any part outside the handle. Changes no guard, threshold or reference value.

    python docs/cad/CAD-RESYNC-MOUNT/reference_row_after_accept.py          (--dry: accepts on a scratch copy, writes nothing, prints what would stay stale)
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(Path(__file__).resolve().parent)]
from mesh_set import ACCEPT, HANDLE, HANDLE_NEW  # noqa: E402
from tools import cad_sync as cs  # noqa: E402

REC = "data/cad_sync/pending/2026-12-27_resyncmount.json"
KEEP = ("A. Handles.SLDASM", "PX2.SLDASM")


def main() -> int:
    dry, rec, ref, reg = "--dry" in sys.argv, cs.read_json(REPO / REC), cs.load_reference(), cs.load_registry()
    if dry:
        cs.accept_parts(ref, rec, ACCEPT, "scratch dry run", reg)
    left = sorted({f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]})
    other = [p for p in left if not p.startswith((*HANDLE, *HANDLE_NEW))]
    if other:
        print("guard still refuses parts outside the handle, run the accepts first:", other)
        return 1
    der = REPO / "data/cad_sync/derived.json"
    d = json.loads(der.read_text(encoding="utf-8"))
    row = next(r for r in d["rows"] if r["derived"] == "data/cad_sync/reference.json")
    old = {s["cad"]: s for s in row["sources"]}
    row["sources"], stay = [], []
    for f, v in sorted(rec["cad_files"]["files"].items()):
        name = f.replace("\\", "/").rsplit("/", 1)[-1]
        if name in KEEP or name.startswith((*HANDLE, *HANDLE_NEW)):
            if f in old and old[f]["sha256"] != v["sha256"]:
                stay.append(f)
            if f in old:
                row["sources"].append(old[f])
            continue
        row["sources"].append({"cad": f, "sha256": v["sha256"], "mtime": dt.datetime.fromtimestamp(v["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                               "basis": "hashed by the CAD-RESYNC-MOUNT cad_sync read (record 2026-12-27_resyncmount); only the folding handle's parts still refuse"})
    row["task"] = "CAD-SYNC .. CAD-RESYNC-LAST, CAD-RESYNC-MOUNT (accepts by the coordinator; the handle waits for CAD-RESYNC-HANDLE)"
    row["read_on"] = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    print("stay stale until CAD-RESYNC-HANDLE:", stay, "| refused parts, all the handle's:", left)
    if not dry:
        der.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("reference.json row refreshed from", REC)
    return 0


if __name__ == "__main__":
    sys.exit(main())
