import json, time, pickle
from px2_twin.twin.service import SERVICE
from px2_twin.twin.defaults import DEFAULT_BUILD
t=time.time()
SERVICE.warm(DEFAULT_BUILD)
print("warm", time.time()-t)
body = SERVICE.timeline(build=DEFAULT_BUILD, n=241, include_shapes=False, ringdown=True, smooth=True, fe=False)
open("scratch/tl.json","w").write(body)
p=json.loads(body)
print(len(p["samples"]), time.time()-t)
from collections import Counter
print(Counter((s["phase"], s.get("segment")) for s in p["samples"]))
