"""PLATE-BAR-FIT: bow.py's two readings side by side -> check.json. python bow_cmp.py <before.json> <after.json>. CAD geometry, mm, mm3."""
import json
import sys
from pathlib import Path

b, a = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
o = {"label": "CAD read in SolidWorks, mm and mm3", "errors on opening": [b["opened_with"], a["opened_with"]], "rows": {}}
for k, q in a["rows"].items():
    p = b["rows"][k]
    both = [n for n in p["places"] if n in q["places"]]
    r = o["rows"][k] = {"errors and warnings": [p["wrong"] + p["sub_wrong"], q["wrong"] + q["sub_wrong"]], "handle": q["handle"], "parts": [p["parts"], q["parts"]], "parts missing or new": sorted(set(p["places"]) ^ set(q["places"])),
                        "parts moved over 0.001": [n for n in both if max(abs(x - y) for x, y in zip(p["places"][n][9:], q["places"][n][9:])) > .001],
                        "parts turned": [n for n in both if max(abs(x - y) for x, y in zip(p["places"][n][:9], q["places"][n][:9])) > 1e-6], "constraint status": [p["status"], q["status"]], "around": {}}
    for w in q["gaps"]:
        g, h, u, v = p["gaps"][w], q["gaps"][w], p["overlaps"][w], q["overlaps"][w]
        r["around"][w] = {"overlaps before, after": {n: [u.get(n, 0), v.get(n, 0)] for n in sorted({*u, *v})}, "gaps that changed": {n: [g.get(n), h.get(n)] for n in sorted({*g, *h}) if g.get(n) != h.get(n)}, "gaps read": len(h)}
Path(__file__).with_name("check.json").write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=1))
