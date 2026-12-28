"""One limb clamp from the four studies, on the CAD's own round numbers. Writes only here.
From docs/axle_cap_flush/model.py (nose, bore, R1.0 edge, drift hole), docs/limb_press/shape.py (opened pocket), docs/limbclamp_one/clamp.py (closed end).
Changed against closed_clamp.step: bore centre y -7.85 as in his CAD (solved at -7.843), opening on a round R280 (281.3), his R0.5 at the bore's floor kept (left out there).
Part frame of LimbClamp, mm.   python merge.py -> merged_clamp.step (upper, Default), merge.json. Lower is its mirror about x 10: SolidWorks makes that one (gmsh turns mirrored faces into splines)"""
import json, math, os, sys
from pathlib import Path
os.environ['OMP_NUM_THREADS']='3'
HERE=Path(__file__).resolve().parent; REPO='C:/PX2work/main'
sys.dont_write_bytecode=True; sys.path.insert(0,REPO)
import gmsh
from docs.axle_cap_flush import model as A
from docs.limb_press import shape as S
from docs.limbclamp_one import clamp as L
FILES={'today':REPO+'/docs/cad/DRYFIRE-GAINS/LimbClamp_s31.step','one-piece':REPO+'/docs/limbclamp_one/clamp_new.step','opened':REPO+'/docs/limb_press/clamp_open.step','solid nose':REPO+'/docs/axle_cap_flush/closed_clamp.step'}
RL=280.0; DEPTH=RL-math.sqrt(RL**2-7.5**2)
def start():
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',3); return gmsh.model.occ
def vol(occ,v): return sum(occ.getMass(*x) for x in v if x[0]==3)
def load(occ,f): return [x for x in occ.importShapes(str(f)) if x[0]==3]
out={'opening_each_end_mm':round(DEPTH,4)}
occ=start(); v=S.opened(occ,depth=DEPTH); gmsh.write(str(HERE/'_open280.step')); out['opened280_mm3']=round(vol(occ,v),2); gmsh.finalize()
print('B.PX,PY as solved (moved 0.1):',A.B.PX,A.B.PY); out['bore_centre_as_solved_part_frame']=[A.B.PX,round(A.B.PY-0.1,4)]
A.OPEN=HERE/'_open280.step'; A.B.PX,A.B.PY=10.0,-7.75
occ=start(); v=A.solids(occ,'closed',mouth=1.0)[0]; v=[x for x in v if x[0]==3]; occ.synchronize()
out['without_floor_round_mm3']=round(vol(occ,v),2)
# his R0.5 at the bore's floor: the ring between bore wall and floor, as metal
r,q=3.025,0.5
ring,_=occ.cut([(3,occ.addCylinder(10,-7.75,-9.0,0,0,0.5,r+0.001))],[(3,occ.addCylinder(10,-7.75,-9.1,0,0,0.7,r-q)),(3,occ.addTorus(10,-7.75,-9.0,r-q,q))])
ring=[x for x in ring if x[0]==3]; out['floor_round_mm3']=round(vol(occ,ring),3)
v,_=occ.fuse(v,ring); v=[x for x in v if x[0]==3]
occ.translate(v,0,-0.1,0); occ.synchronize(); assert len(v)==1,len(v)
out['merged_mm3']=round(vol(occ,v),2); out['grams']=round(vol(occ,v)*2.81e-3,2)
gmsh.option.setNumber('Geometry.OCCBoundsUseStl',1); out['box']=[round(t,3) for t in occ.getBoundingBox(*v[0])]
occ.remove([x for x in occ.getEntities(3) if x not in v],recursive=True); occ.synchronize()
gmsh.write(str(HERE/'merged_clamp.step'))
gmsh.finalize()
# against each study, both ways, with the place of every piece over 0.02 mm3
out['against']={}
for n,f in FILES.items():
    occ=start(); a=load(occ,HERE/'merged_clamp.step'); b=load(occ,f)
    row={'its_mm3':round(vol(occ,b),2)}
    for k,(p,s) in {'only_in_merged':(a,b),'only_in_study':(b,a)}.items():
        d,_=occ.cut(occ.copy(p),occ.copy(s)); occ.synchronize()
        big=[x for x in d if x[0]==3 and occ.getMass(*x)>2000]                 # the kernel also hands back the common part when faces lie within microns
        row[k+'_mm3']=round(sum(occ.getMass(*x) for x in d if x[0]==3 and x not in big),3)
        if big: row['common_mm3']=round(occ.getMass(*big[0]),2); d=[x for x in d if x not in big]
        row[k]=[{'mm3':round(occ.getMass(*x),3),'box':[round(t,2) for t in occ.getBoundingBox(*x)]} for x in d if x[0]==3 and occ.getMass(*x)>0.02]
    out['against'][n]=row; gmsh.finalize()
# the limb end in the pocket: 30 x 5, square ends R2.5 as the CAD's limb slot assumes, against the pocket floor, and centred
occ=start(); a=load(occ,HERE/'merged_clamp.step')
for n,(w,t,r) in {'limb 30.0x5.0 round ends':(30,5,2.49),'limb 30.0x5.0 square corners':(30,5,0),'limb 30.05x5.05 round ends':(30.05,5.05,2.5)}.items():
    b=occ.addBox(3,-t/2,0.05-w/2,30,t,w); occ.synchronize(); b=[(3,b)]
    if r: b=occ.fillet([b[0][1]],[e[1] for e in occ.getEntities(1) if e in gmsh.model.getBoundary(gmsh.model.getBoundary(b,oriented=False),combined=False,oriented=False) and (lambda q:q[3]-q[0]>29 and abs(q[1])>1)(occ.getBoundingBox(*e))],[r])
    i,_=occ.intersect(occ.copy(a),b,removeTool=True); out.setdefault('overlap_mm3',{})[n]=round(sum(occ.getMass(*x) for x in i if x[0]==3),3)
gmsh.finalize(); (HERE/'_open280.step').unlink()
(HERE/'merge.json').write_text(json.dumps(out,indent=1)); print(json.dumps(out,indent=1))
