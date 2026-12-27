"""CAD-RESYNC-MOUNT: is the latch where the export latch_2026-12-25 has it, in this task's read? CLOSER-IN-SIM's comparison (its
functions and its 0.001 mm limit), with the committed record of 12-27 in place of a new SolidWorks read. If yes the export
stays and the changed assemblies' hashes go into its row.

    python docs/cad/CAD-RESYNC-MOUNT/latch_places.py [--stamp]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "docs/cad/CLOSER-IN-SIM")]
import latch_places as L  # noqa: E402
from px2_twin import cad_stale as CS  # noqa: E402

NEW = "data/cad_sync/pending/2026-12-27_resyncmount.json"
L.OUT = HERE / "latch_places.json"
ref, rec = (json.loads((REPO / p).read_text(encoding="utf-8")) for p in (L.REC, NEW))
der = CS.load_manifest()
row = next(r for r in der["rows"] if r["derived"] == L.ROW)
F = rec["cad_files"]["files"]
asm = [s["cad"] for s in row["sources"] if s["cad"].endswith(".SLDASM")]
changed = [s["cad"] for s in row["sources"] if F[s["cad"]]["sha256"] != s["sha256"]]
bad = [f"{f}: file changed" for f in changed if f not in asm]
files = {s["cad"] for s in row["sources"]}
rows = []
for k, a in ref["parts"].items():
    if a["file"] not in files:
        continue
    b = rec["parts"].get(k)
    if b is None or abs(a["volume_mm3"] - b["volume_mm3"]) > 0.001:
        bad.append(f"{k}: gone or volume changed")
        continue
    ia, ib = ({i["name"]: i["transform"] for i in x["instances"]} for x in (a, b))
    for n in sorted(set(ia) & set(ib)):
        s = float(np.linalg.norm(L.places(ia[n], a["box_mm"]) - L.places(ib[n], a["box_mm"]), axis=1).max())
        rows.append(dict(part=k, instance=n, shift_mm=round(s, 6)))
rc = L.judge({"label": "measured in CAD (SolidWorks reads of 12-25 and 12-27, Load)", "before": L.REC, "after": NEW, "limit_mm": L.LIMIT,
              "changed_assemblies": changed, "differences": bad, "rows": rows}, ref)
if rc == 0 and "--stamp" in sys.argv:
    top = json.loads(L.OUT.read_text(encoding="utf-8"))["max_shift_mm"]
    import datetime as dt
    for s in row["sources"]:
        if s["cad"] in changed:
            assert CS.sha256(CS.cad_dir() / s["cad"]) == F[s["cad"]]["sha256"]
            s.update(sha256=F[s["cad"]]["sha256"], mtime=dt.datetime.fromtimestamp(F[s["cad"]]["mtime_ns"] / 1e9).strftime("%Y-%m-%d %H:%M"),
                     basis=f"re-stamped by CAD-RESYNC-MOUNT: every part file of the export is byte-identical and its latch parts moved at most {top} mm "
                           "between the reads of 12-25 and 12-27 (docs/cad/CAD-RESYNC-MOUNT/latch_places.json)")
    CS.MANIFEST.write_text(json.dumps(der, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("stamped", changed)
sys.exit(rc)
