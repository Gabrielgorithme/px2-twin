"""TENS-BAR-CAD: bow.py's two readings side by side -> check.json. python bow_diff.py <before.json> <after.json> [out.json]. Simulated geometry; mm, mm3."""
import json
import sys
from pathlib import Path

b, a = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
o = {"label": "CAD read in SolidWorks, mm and mm3", "errors on opening": [b["opened_with"], a["opened_with"]], "rows": {}}
for k in a["rows"]:
    p, q = b["rows"][k], a["rows"][k]
    mv = {n: round(max(abs(x - y) for x, y in zip(v[9:], q["places"][n][9:])), 4) for n, v in p["places"].items() if n in q["places"]}
    tu = {n: max(abs(x - y) for x, y in zip(v[:9], q["places"][n][:9])) for n, v in p["places"].items() if n in q["places"]}
    gp, gq = ({n: d for d, n in r["gaps"]} for r in (p, q))
    op, oq = ({n: v for n, v in r["overlaps"]} for r in (p, q))
    o["rows"][k] = {"errors and warnings": [p["wrong"] + p["handles_wrong"], q["wrong"] + q["handles_wrong"]], "parts": [p["parts"], q["parts"]], "parts missing or new": sorted(set(p["places"]) ^ set(q["places"])),
                    "parts moved over 0.001": {n: v for n, v in mv.items() if v > .001}, "parts turned": [n for n, v in tu.items() if v > 1e-6],
                    "overlaps before, after": {n: [op.get(n, 0), oq.get(n, 0)] for n in sorted({*op, *oq})},
                    "gaps under 1.5 before, after": {n: [gp.get(n), gq.get(n)] for n in sorted({*gp, *gq}) if min(gp.get(n) or 9, gq.get(n) or 9) < 1.5}}
print(json.dumps(o, indent=1))
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
