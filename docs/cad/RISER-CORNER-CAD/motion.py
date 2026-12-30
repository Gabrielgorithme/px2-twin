"""Twin's own timeline (dry fire and the default shot): how near each drawn string, cable, limb and moving part's box comes to the metal the edit adds, both sides. Read only."""
import sys, json
sys.dont_write_bytecode=True; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[3]))
import numpy as np
from tools import twin_motion_check as T
from px2_twin.twin.service import TwinService
LO,HI=np.array([-299.0,22.5,16.8]),np.array([-282.5,36.3,30.0])
sv=TwinService(); sv.warm("p2_pick")
for dry in (True,False):
    P=json.loads(sv.timeline("p2_pick",bolt_gr=None if dry else 250.0,dry_fire=dry,ea_kN=300.0,n=241,include_shapes=True,ringdown=True,smooth=True))
    tr,pm=T.tracks(P); best={}
    for k,arr in tr.items():
        for i,p in enumerate(arr):
            if p is None: continue
            for s in (1,-1):
                q=np.array(p)*[1,s,1]
                if k in pm["parts"]:
                    lo,hi=q.min(0),q.max(0); d=np.linalg.norm(np.maximum(0,np.maximum(LO-hi,lo-HI)))
                else:
                    if len(q)>1: q=np.concatenate([a+(b-a)*np.linspace(0,1,40)[:,None] for a,b in zip(q[:-1],q[1:])])
                    d=np.linalg.norm(np.maximum(0,np.maximum(LO-q,q-HI)),axis=1).min()
                if d<best.get(k,(9e9,))[0]: best[k]=(round(float(d),1),P["samples"][i]["phase"])
    print("dry fire" if dry else "shot",sorted(best.items(),key=lambda t:t[1][0]))
