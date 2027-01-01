"""TENS-TIP-CONFIG: the records take the hash of the bar saved with two more configurations, only because today's configuration reads the same (readback.json: 212 of 212 faces, volume, area, centre of mass, features).
Same rule as docs/cad/CAD-HASH-2027/restamp.py: a source changes only if it holds the hash of the file before this save. Writes nothing without --write."""
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.cad_stale import cad_dir, sha256  # noqa: E402

CAD, OLD, NEW = "Components/Tensioner.SLDPRT", "b31c12b51b854c614ddd640524e0db6689fb9d865f4efcdb16f96ce2f5383796", "417cdd8490d8d146a629c4e948f6b262e23eccca06555a0494285be9ac5e662d"
r = json.loads((REPO / "docs/cad/TENS-TIP-CONFIG/readback.json").read_text(encoding="utf-8"))
assert r["active"] == "Default" and r["faces"] == [212, 212] and r["largest_gap_kind_area_box"] == 0 and r["his_features_same"]
assert all(r[k][0] == r[k][1] for k in ("volume_mm3", "area_mm2", "com_mm", "mass_g"))
assert r["sha256"] == [OLD, NEW] and sha256(cad_dir() / CAD) == NEW
WHY = "2027-01-01 TENS-TIP-CONFIG: saved with two more configurations, today's shape the same (docs/cad/TENS-TIP-CONFIG/readback.json); hash before " + OLD[:12]
when = dt.datetime.fromtimestamp((cad_dir() / CAD).stat().st_mtime).strftime("%Y-%m-%d %H:%M")
for f in ("data/cad_sync/derived.json", "px2_twin/effort/geometry.json"):
    p = REPO / f
    raw = p.read_text(encoding="utf-8")
    d = json.loads(raw)
    ascii_ = raw.isascii()
    rows = d["rows"] if isinstance(d["rows"], list) else list(d["rows"].values())
    n = 0
    for row in rows:
        for s in row.get("sources", []) + row.get("parts", []):
            if isinstance(s, dict) and s.get("cad") == CAD and s.get("sha256") == OLD:
                s["sha256"], s["restamped"] = NEW, WHY
                if "mtime" in s:
                    s["mtime"] = when
                n += 1
    print(f, n)
    if "--write" in sys.argv:
        p.write_text(json.dumps(d, indent=1, ensure_ascii=ascii_) + "\n", encoding="utf-8", newline="\n")
