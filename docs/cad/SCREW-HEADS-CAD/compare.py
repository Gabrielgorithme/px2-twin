"""SCREW-HEADS-CAD: px2_check.py's two files against each other.   python docs/cad/SCREW-HEADS-CAD/compare.py OLD.json NEW.json"""
import json
import math
import sys

old, new = (json.load(open(p)) for p in sys.argv[1:3])
NAMES = {"M4x10": "M3x10 Countersunk", "M4x8": "M4x10 LowHead", "M3x25": "M3x25 Countersunk"}
out = {}
for cfg in old:
    o, n = old[cfg], new[cfg]
    moved = {k: [round(math.dist(p[9:], n["places"][k][9:]) * 1e3, 4), round(max(abs(a - b) for a, b in zip(p[:9], n["places"][k][:9])), 6)] for k, p in o["places"].items() if k in n["places"]}
    moved = {k: v for k, v in moved.items() if v[0] > 1e-3 or v[1] > 1e-6}
    hits = lambda q: {tuple(sorted((h["a"], h["b"]))): h["volume_mm3"] for k, r in q["hits"].items() for h in sorted(r, key=lambda h: h["volume_mm3"])}  # noqa: E731
    ho, hn = hits(o), hits(n)
    out[cfg] = {"messages": [o["messages opened"] + o["messages"], n["messages opened"] + n["messages"]], "parts": [len(o["places"]), len(n["places"])], "moved_mm_and_turned": moved, "gone": sorted(set(o["places"]) - set(n["places"])),
                "new": sorted(set(n["places"]) - set(o["places"])), "configuration changed": {k: [v, n["configs"][k]] for k, v in o["configs"].items() if k in n["configs"] and n["configs"][k] != v},
                "overlap only now, mm3": {" + ".join(k): v for k, v in hn.items() if k not in ho}, "overlap only before": {" + ".join(k): v for k, v in ho.items() if k not in hn},
                "overlap changed": {" + ".join(k): [ho[k], v] for k, v in hn.items() if k in ho and abs(ho[k] - v) > 1e-3}}
print(json.dumps(out, indent=1))
