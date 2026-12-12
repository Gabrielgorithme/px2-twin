"""PERF-FE3: turn guard.js's JSON line (python -u probe.py with EXP=guard.js > log) into the closure/pixel tables and
the before/after/diff crops under docs/twin/PERF-FE3/. Usage: python guard_report.py <log> <out dir>"""
import json, sys
from pathlib import Path
from PIL import Image
res = next(json.loads(l) for l in open(sys.argv[1]) if l.startswith("{"))
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
if "err" in res: sys.exit(res["err"])
cl = res["closure"]
print("parts", len(cl), "closed", sum(c["closed"] for c in cl.values()), "culled", sum(c["side"] == "front" for c in cl.values()))
for n, c in sorted(cl.items()):
    if not c["closed"] or c.get("normalsInwardTris") or c["degenerate"]:
        print(" ", n, {k: c[k] for k in ("tris", "open", "nonManifold", "flipped", "degenerate", "volume", "mirrored", "side", "dmesh", "normalsInwardTris") if k in c})
tot = sum(v["changed"] for v in res["views"]); inte = sum(v["interior"] for v in res["views"])
print("views", len(res["views"]), "changed px", tot, "interior", inte, "max", max(v["max"] for v in res["views"]))
for v in res["views"]: print(" ", {k: v[k] for k in v if k != "interiorAt"}); [print("     at", a) for a in v.get("interiorAt", [])[:8]]
print("per part (px over all views, max channel diff, interior):")
for n, r in sorted(res["parts"].items(), key=lambda kv: -kv[1]["px"]): print(f"  {n:45s} {r['px']:6d} {r['max']:4d} {r['interior']:4d}")
for k, c in enumerate(res["crops"]):
    a = Image.frombytes("RGB", (32, 32), bytes(c["before"])); b = Image.frombytes("RGB", (32, 32), bytes(c["after"]))
    d = Image.frombytes("RGB", (32, 32), bytes(min(255, 4 * abs(x - y)) for x, y in zip(c["before"], c["after"])))
    strip = Image.new("RGB", (3 * 32 * 4 + 8, 32 * 4), (255, 255, 255))
    for j, im in enumerate((a, b, d)): strip.paste(im.resize((128, 128), Image.NEAREST), (j * 132, 0))
    name = f"crop{k + 1}_{c['look']}_s{c['idx']}_az{c['az']}_x{c['x0']}_y{c['y0']}_d{c['d']}.png"
    strip.save(out / name); print(" crop", name)
