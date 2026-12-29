"""Whole-bow check, new against old: python docs/cad/BOW-EDITS-CAD/compare_px2.py <new.json> <old.json>     (px2_check.py's files): errors, parts in and out, parts that moved, clashes."""
import json
import sys

import numpy as np

N, O = (json.load(open(f)) for f in sys.argv[1:3])
for c in N:
    n, o = N[c], O[c]
    print("==", c, "errors", n["errors"], "| old", o["errors"], "| parts", n["n"], "old", o["n"], "| outside", n["outside"])
    a, b = set(n["pos"]), set(o["pos"])
    short = lambda s: sorted({q.replace("MirrorA.", "A.").split("/")[-1] for q in s})  # noqa: E731
    print("  in:", len(a - b), short(a - b), "\n  out:", len(b - a), short(b - a))
    for k in sorted(a & b):
        p, q = np.array(n["pos"][k]), np.array(o["pos"][k])
        if np.abs(p[9:] - q[9:]).max() > 1e-6 or np.abs(p[:9] - q[:9]).max() > 1e-5:
            print("  moved", k, ((p - q)[9:] * 1e3).round(3).tolist(), "turn", float(np.abs(p[:9] - q[:9]).max().round(5)))
    x, y = n["clash_mm3"], o["clash_mm3"]
    for k in sorted(set(x) | set(y)):
        if abs(x.get(k, 0) - y.get(k, 0)) > 0.02:
            print("  clash", k, "new", x.get(k), "old", y.get(k))
