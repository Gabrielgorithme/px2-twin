"""Every part's place and the findings of two check.py files: python places.py before.json after.json"""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
for k in b:
    if "/" not in k:
        print(k, a[k], b[k]); continue
    p, q = a[k]["places"], b[k]["places"]
    mv = {n: max(abs(x - y) for x, y in zip(p[n][9:], q[n][9:])) for n in p if n in q}
    rot = {n: max(abs(x - y) for x, y in zip(p[n][:9], q[n][:9])) for n in p if n in q}
    print(k, "errors", a[k]["wrong"], b[k]["wrong"], "parts", len(p), len(q), "gone", sorted(n.split("/")[-1] for n in set(p) - set(q)), "new", sorted(n.split("/")[-1] for n in set(q) - set(p)))
    print("   moved > 0.001 mm:", {n.split("/")[-1]: round(v, 4) for n, v in mv.items() if v > 1e-3}, "turned:", {n.split("/")[-1]: round(v, 4) for n, v in rot.items() if v > 1e-5})
    for c in ("cable_gaps", "cable_overlaps"):
        if c in b[k]:
            for side in b[k][c]:
                print("   ", c, side, "\n       before", a[k][c][side][:7], "\n       after ", b[k][c][side][:7])
