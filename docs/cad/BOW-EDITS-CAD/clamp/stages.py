"""Volume of the merged clamp after each feature, in the tree order of scripts/limbclamp_edit.py: numbers for its checks. python stages.py -> stages.json"""
import json, math, os
os.environ['OMP_NUM_THREADS']='3'
import gmsh
from pathlib import Path
H=Path(__file__).resolve().parent
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',3); o=gmsh.model.occ
def vol(v): return sum(o.getMass(*x) for x in v if x[0]==3)
def prism(loops,x0,dx):
    ls=[]
    for q in loops:
        n=len(q); P=[o.addPoint(x0,*p[0]) for p in q]; E=[]
        for i,(p,c) in enumerate(q):
            a,b=P[i],P[(i+1)%n]
            E.append(o.addLine(a,b) if c is None else o.addCircleArc(a,o.addPoint(x0,*c),b))
        ls.append(o.addCurveLoop(E))
    return [x for x in o.extrude([(2,o.addPlaneSurface(ls))],dx,0,0) if x[0]==3]
slot=[((2.55,-12.45),None),((2.55,12.55),(0,12.55)),((0,15.10),(0,12.55)),((-2.55,12.55),None),((-2.55,-12.45),(0,-12.45)),((0,-15.0),(0,-12.45))]
out=[((0,-17.0),(0,-12.45)),((4.55,-12.45),None),((4.55,12.55),(0,12.55)),((0,17.10),None),((-1.10,17.10),(-1.10,12.55)),((-5.65,12.55),None),((-5.65,-6.5),None),((-14.85,-6.5),None),((-14.85,-17.0),None)]
r={}
b=prism([out,slot],0,20); r['Boss-Extrude1']=vol(b); o.synchronize()
def ed(v,test):
    es={abs(e[1]) for f in gmsh.model.getBoundary(v,oriented=False) for e in gmsh.model.getBoundary([f],oriented=False)}
    return [e for e in es if test(o.getBoundingBox(1,e))]
near=lambda a,b:abs(a-b)<0.02
def bx(t,y=None,z=None,x=None):
    return (y is None or near(t[1],y) and near(t[4],y)) and (z is None or near(t[2],z) and near(t[5],z)) and (x is None or near(t[0],x) and near(t[3],x))
gmsh.option.setNumber('Geometry.OCCBoundsUseStl',1)
b=o.fillet([b[0][1]],ed(b,lambda t:bx(t,-5.65,-6.5)),[5.0]); b=[x for x in b if x[0]==3]; o.synchronize(); r['Fillet1 (R5)']=vol(b)
e=ed(b,lambda t:bx(t,-14.85,None,0) or bx(t,-14.85,None,20)); assert len(e)==2,e
b=o.fillet([b[0][1]],e,[7.0]); b=[x for x in b if x[0]==3]; o.synchronize(); r['NoseCorner (R7)']=vol(b)
b,_=o.cut(b,[(3,o.addCylinder(10,-7.85,-17,0,0,8.5,3.025))]); r['Cut-Extrude1 (bore)']=vol(b)
b,_=o.cut(b,[(3,o.addCylinder(10,-20,0,0,40,0,1.5))]); r['Cut-Extrude2 (pin hole)']=vol(b); o.synchronize()
w=prism([slot],0,3); b,_=o.fuse(b,w); b=[x for x in b if x[0]==3]; o.synchronize(); r['EndWall, no chamfer yet']=vol(b)
s=5.1; n=2000; d=lambda x:280-math.sqrt(280**2-(x-11)**2)
r['each opening cut takes (before the mouth round)']=sum(d(11+9*(i+.5)/n) for i in range(n))*9/n*s
r['BlindBoreCornerR0.5 adds']=0.992
r['BoreMouth R1.0 takes']=2*math.pi*(3.025+0.2234)*(1-math.pi/4)
r['DriftHole takes']=15.07/2                                              # its wall 15.07 mm2 on merged_clamp.step, radius 1: it leaves through the R5 round
r['final']=json.load(open(H/'merge.json'))['merged_mm3']
r['chamfers and mouth R1.5 together take']=r['EndWall, no chamfer yet']-2*r['each opening cut takes (before the mouth round)']+.992-r['BoreMouth R1.0 takes']-r['DriftHole takes']-r['final']
gmsh.finalize(); r={k:round(v,2) for k,v in r.items()}; json.dump(r,open(H/'stages.json','w'),indent=1); print(json.dumps(r,indent=1))
