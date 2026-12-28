"""Gap of the new 0.3 mm sear pads (|y| 3.2 to 3.5, round the roller axle) to the release block and trigger halves over every
state the sear and trigger can reach (roller not inside the block). Geometry: CAD export 2026-12-25. Rigid, in-plane: simulated."""
from sections import *
import json
SE=(-195.4327,9.5901); TR=(-215.8867,6.0); AX=(-202.2728,0.9687)
rot=lambda g,a:A.rotate(g,a,origin=SE); turn=lambda g,t:A.rotate(g,-t,origin=TR)
R_WALL=4.05
pad={s:sec('Sear#1',s*4.5).union(Point(AX).buffer(1.2)).intersection(Point(AX).buffer(R_WALL,128)).difference(sec('Sear#1',s*2.9).difference(Point(AX).buffer(R_WALL))) for s in (1,-1)}
print('pad area mm2',{s:round(p.area,2) for s,p in pad.items()},'bounds',np.round(pad[1].bounds,2))
blk=unary_union([sec(n,y) for n in ('TriggerReleaseBlock#1','TriggerLeft#1','TriggerRight#1','TriggerBlockDowel#1') for y in (-2.9,-1.5,.02,1.5,2.9)]) # what the roller itself must stay out of
rol=sec('SearRoller#1',.02); print('roller r',round(np.sqrt(Polygon(rol.exterior).area/np.pi),3))
print('drawn gap roller-block',round(Polygon(rol.exterior).distance(blk),3))
ob={}
for s,t in ((1,'TriggerLeft#1'),(-1,'TriggerRight#1')):
    for y in (3.23,3.35,3.47):
        ob[t,y]=(s,sec(t,s*y)); ob['TriggerReleaseBlock#1',s*y]=(s,sec('TriggerReleaseBlock#1',s*y))
ob['TriggerBlockDowel#1',3.35]=(1,sec('TriggerBlockDowel#1',3.35))
near=Point(AX).buffer(25)
c0=Point(AX); best={}
def free(op,t): return turn(blk,t).distance(rot(c0,op))>3.5-.03
def scan(ops,ts,only=None):
    for t in ts:
        KT={k:turn(o.intersection(Point(TR).buffer(45)),t) for k,(s,o) in ob.items() if only is None or k in only}
        for op in ops:
            if not free(op,t): continue
            P={s:rot(p,op) for s,p in pad.items()}
            for k,g in KT.items():
                d=P[ob[k][0]].distance(g)
                if d<best.get(k,(99,))[0]: best[k]=(round(d,3),round(float(op),2),round(float(t),2))
scan(np.arange(-3.5,48.6,1),np.arange(-.6,22.1,.6))
for k in list(best):
    d,op,t=best[k]; scan(np.arange(max(-3.5,op-1),op+1.01,.1),np.arange(max(-.6,t-1),t+1.01,.1),[k])
for k,v in best.items(): print(k,v)
drawn={str(k):round(pad[s].distance(o),3) for k,(s,o) in ob.items()}
print('drawn pose',drawn)
# where along the swing: least gap to the block for sear angles, best over trigger angles
json.dump({'worst':{str(k):v for k,v in best.items()},'drawn':drawn,'pad_wall_R':R_WALL},open('sear_swing.json','w',newline='\n'),indent=1)
# roller end shape and the round's profile next to it
r=M['SearRoller#1']; v=r.vertices-[AX[0],0,AX[1]]; q=np.unique(np.round(np.c_[np.hypot(v[:,0],v[:,2]),v[:,1]],2),axis=0); print('roller r,y points',q.tolist())
v=M['TriggerReleaseBlock#1'].bounds; print('block y',v[:,1])
