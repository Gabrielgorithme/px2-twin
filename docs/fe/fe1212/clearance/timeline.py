"""FE-1212 session 10: twin timelines (154 gr shot, dry fire) for the string clearance sweep. Run with PYTHONPATH=. from the repo root."""
import json, sys, time
from px2_twin.twin.service import TwinService, DEFAULT_BUILD
s = TwinService(disk_cache=True)
print("build", DEFAULT_BUILD)
b = s.warm(DEFAULT_BUILD)
for tag, kw in [("shot", {}), ("dry", {"dry_fire": True})]:
    t = s.timeline(build=DEFAULT_BUILD, n=None, include_shapes=True, **kw)
    open(f"scratch/clr/tl_{tag}.json", "w", newline=chr(10)).write(t)
    d = json.loads(t)
    S = d["samples"]
    print(tag, len(S), sorted({x["phase"] for x in S}))
    print(" shapes", sorted(S[len(S)//2]["shapes"].keys()))
    print(" poses", sorted(S[len(S)//2]["poses"].keys()))
