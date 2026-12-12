"""CAD-SYNC2: map every registered FE study onto px2_2026-12-12 into scratch (no repo write, no solve). Run from the repo root with PYTHONPATH=. ."""
import json, sys, time, traceback
from pathlib import Path
from tools.fe import twin
root = Path("scratch/fe_remap/out")
entries = twin.manifest_entries()
print("entries", len(entries), flush=True)
log = open("scratch/fe_remap/result.jsonl", "w", newline="\n")
for i, e in enumerate(entries):
    t = time.time()
    d = Path(f"scratch/fe_remap/m/{i:03d}"); d.mkdir(parents=True, exist_ok=True)
    (d / "manifest.json").write_text(json.dumps({"entries": [e]}), newline="\n")
    rec = dict(i=i, part=e["part"], case=e["load_case"])
    try:
        r = twin.export_all(manifest_path=d / "manifest.json", mesh_set="px2_2026-12-12", out_root=root, quiet=True)
        rec.update(ok=True, n=r["total"])
    except Exception as ex:
        rec.update(ok=False, err=f"{type(ex).__name__}: {ex}"[:600])
    rec["s"] = round(time.time() - t, 1)
    log.write(json.dumps(rec) + "\n"); log.flush()
    print(json.dumps(rec), flush=True)
print("done", flush=True)
