"""SHOT-RING's own fatigue count (docs/ballistics/shot_ring/count.py; its push.py first, for the shots) on this task's meshes: low rear edge in 30 ordinary shots, lip hold, 190 gr stiff cord.  shotcount.py name ...   (name_lip solved)"""
import sys, json
from pathlib import Path
HD=Path(__file__).resolve().parent; REPO=HD.parents[2]; sys.path[:0]=[str(REPO),str(REPO/'docs/dryfire/ring_parts')]
from docs.ballistics.shot_ring import count as C
import hist as H
sys.path.insert(0,str(HD))
from ring import *
R=[r['cable'] for r in C.runs('still','190stiff').values()]; top=C.spread([c.max() for c in R])['p90']; print('shots',len(R),'cable p90',top,flush=True)
for name in sys.argv[1:]:
    c=Case(name,'lip'); fr=c.fr[c.fr<42e3]; m=len(fr); res={}
    for zn in ('corner_low','corner_top'):
        i=np.flatnonzero(c.Z[zn])
        for d in (0,.0087):
            gl=(c.G[0]+d*c.G[1])[:m]/c.w[:m]**2; ss=c.Ss[0][i]+d*c.Ss[1][i]; sn=np.moveaxis(c.Sm[:m][:,i,:],0,2)
            most=mises(ss)+(mises(np.moveaxis(sn,1,2))*np.abs(gl)).sum(1); k=np.unique(np.r_[np.argsort(-most)[:60],np.argsort(-mises(ss))[:15]])
            S=np.concatenate([ss[k][None],(sn[k]*gl).transpose(2,0,1)])
            for z in (.02,.05):
                v=[]
                for p in R:
                    x=np.vstack([p,[H.sdof(p,q,z,2e-6)-p for q in fr]])
                    V=np.concatenate([mises(np.tensordot(x[:,a:a+2000:2].T,S,1)) for a in range(0,x.shape[1],2000)])
                    v.append(max((C.one_pull(C.along_worst(S[:,j],x,2*int(V[:,j].argmax()))[0]),V.max(),int(j)) for j in np.argsort(-V.max(0))[:6]))
                a=np.array(v); q=np.percentile(a[:,0],90); w=c.X[i[k[int(np.median(a[:,2]))]]].round(2).tolist()
                res[f'{zn} {z} {"down" if d else "level"}']=[round(q,1),round(q/338,3),round(q/338*1520/top,3),w]
                print(name,zn,z,'0.5 down' if d else 'level','one pull MPa',round(q,1),'u at',round(top),'N',round(q/338,3),'u at 1520 N',round(q/338*1520/top,3),w,flush=True)
    json.dump(res,open(HERE+f'shot_{name}.json','w'),indent=1)
