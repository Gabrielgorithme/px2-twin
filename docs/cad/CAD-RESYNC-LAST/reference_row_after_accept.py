"""CAD-RESYNC-LAST, for the coordinator, AFTER the accept commands in docs/handoffs/CAD-RESYNC-LAST.md: refresh the
data/cad_sync/reference.json row of data/cad_sync/derived.json with this task's read (record 2026-12-25_resynclast).

It refuses (exit 1, nothing written) unless the guard on that record passes against the committed reference, i.e. the
accepts have been run; it changes no guard, threshold or reference value, only the row's source hashes.

    python docs/cad/CAD-RESYNC-LAST/reference_row_after_accept.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

REC = "data/cad_sync/pending/2026-12-25_resynclast.json"


def main() -> int:
    rec = cs.read_json(REPO / REC)
    g = cs.guard(rec["parts"], cs.load_reference(), cs.load_registry())
    if g["verdict"] != "PASS":
        print("guard still refuses against the committed reference: run the accepts first:",
              sorted({f["part"] for f in g["findings"] if f["refuse"]}))
        return 1
    der = REPO / "data" / "cad_sync" / "derived.json"
    d = json.loads(der.read_text(encoding="utf-8"))
    row = next(r for r in d["rows"] if r["derived"] == "data/cad_sync/reference.json")
    row["sources"] = [{"cad": f, "sha256": v["sha256"],
                       "mtime": dt.datetime.fromtimestamp(v["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                       "basis": "hashed by the CAD-RESYNC-LAST cad_sync read (record 2026-12-25_resynclast); guard PASS "
                                f"{len(rec['parts'])}/{len(rec['parts'])} parts against the reference after the accepts"}
                      for f, v in sorted(rec["cad_files"]["files"].items())]
    row["task"] = "CAD-SYNC .. CAD-RESYNC-1220, CAD-RESYNC-NEXT, CAD-RESYNC-LAST (accepts by the coordinator)"
    row["read_on"] = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    der.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("reference.json row refreshed from", REC)
    return 0


if __name__ == "__main__":
    sys.exit(main())
