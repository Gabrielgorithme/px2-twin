import json, sys
sys.path.insert(0, "docs/fe/twin_fe_time")
from audit import verdict
G = {"rest":"rest","unstow":"rest","draw":"cock","close":"cock","pull_away":"latch","return_cocked":"latch","tilt":"latch","trigger_pull":"latch","release":"latch","launch":"shot","after_shot":"after","ring_down":"after"}
rows = json.load(open(sys.argv[1]))
M = {}
for r in rows:
    g = G[r["segment"]]
    for v in r.get("cats") or [verdict(r)]:
        M.setdefault(r["part"], {}).setdefault(g, set()).add(v)
order = ["rest","cock","latch","shot","after"]
short = {"NODATA":"nodata","APPROX":"approx","REF":"REF","FROZEN":"FROZEN","OK":"OK","frozen":"FROZEN","frozen(const load)":"frz-c","baked-ref (no channel)":"REF","rest":"rest"}
for p, d in M.items():
    print(f"{p[:28]:28s} " + " ".join(f"{'/'.join(sorted(short[x] for x in d.get(g,[]))):12s}" for g in order))
