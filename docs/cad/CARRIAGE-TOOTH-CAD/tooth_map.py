"""CARRIAGE-TOOTH-CAD: smallest distance from each area of the left tooth to the pocket of MidPlateV2 over the fold, from STEP files (meshes, 0.12 mm).
    python tooth_map.py <plate.step>   (pushed: 0.10 off each y gap where the floor is a plane)"""
import json, math, sys
from pathlib import Path
import numpy as np, gmsh, trimesh
R=Path(__file__).resolve().parents[3]; W=R/"scratch"; PL=json.loads((W/"places.json").read_text())
def tess(step,size,sel=None):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.model.occ.importShapes(str(step)); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",size); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",30); gmsh.model.mesh.generate(2)
    t,X,_=gmsh.model.mesh.getNodes(); ix=np.zeros(int(t.max())+1,int); ix[t.astype(int)]=np.arange(len(t)); X=X.reshape(-1,3); F=[]
    for _,s in gmsh.model.getEntities(2):
        e,_,n=gmsh.model.mesh.getElements(2,s)
        for a,b in zip(e,n):
            if a==2: F.append(ix[b.astype(int)].reshape(-1,3))
    gmsh.finalize(); return X,np.vstack(F)
def place(X,T): T=np.array(T); return X@T[:9].reshape(3,3)+T[9:]*1e3
PITCH,PHI0=22.8254,104.0001
def at(fx,fz): rx=fx-math.sqrt(PITCH**2-(fz-6)**2); return rx,math.atan2(fz-6,fx-rx)
arc=lambda p: at(-15.2097+17*math.sin(math.radians(p)),17*math.cos(math.radians(p)))
r0,a0=arc(PHI0)
def pose(X,p):
    rx,a=arc(p); da=a-a0; c,s=math.cos(da),math.sin(da); x=X[:,0]-r0; z=X[:,2]-6
    return np.stack([rx+x*c-z*s,X[:,1],6+x*s+z*c],-1)
TH=math.radians(55.235441899007625)
def b2c(X):
    X=X+[19.133,0,-6.013]; c,s=math.cos(TH),math.sin(TH); return np.stack([X[:,0]*c-X[:,2]*s,X[:,1],X[:,0]*s+X[:,2]*c],-1)
def main(step):
    Xm,Fm=tess(W/"old_SliderBody_MidPlateV2.step",1.0); Xm=place(Xm,PL["A. Slider-1/SliderBody_MidPlateV2-1"]["T"])
    keep=(Xm[Fm].max(1)[:,0]>-32); M=trimesh.Trimesh(Xm,Fm[keep],process=False)
    n=M.face_normals; for_y={}
    for tri,no,ar in zip(M.triangles,n,M.area_faces):
        if abs(no[1])>.999: k=round(float(tri[:,1].mean()),3); for_y[k]=round(for_y.get(k,0)+ar,1)
    print("midplate y planes",for_y)
    X,_=tess(step,0.12); X=place(X,PL["A. Slider-1/PlateSliderV3-4"]["T"]); C=b2c(X)
    k=(C[:,0]>-3.5)&(C[:,0]<6)&(X[:,1]<8.2)&(C[:,2]>17.4)&(C[:,2]<24.5); X=X[k]; C=C[k]
    best=np.full(len(X),9.); bp=np.zeros(len(X)); push=np.full(len(X),9.); pp=np.zeros(len(X)); BP=np.zeros_like(X)
    for p in list(range(30,80,5))+list(range(80,104,2))+[PHI0]:
        Q=pose(X,p)
        for dy,b,q in ((0,best,bp),(.1,push,pp)):
            c,d,_=trimesh.proximity.closest_point(M,Q+[0,dy,0]); m=d<b; b[m]=d[m]; q[m]=p
            if dy: BP[m]=c[m]
    y=X[:,1]; g={"flat outer face":(abs(y-np.median(y[(y>5.5)&(y<6.05)&(C[:,0]>1)&(C[:,0]<3.5)&(C[:,2]<20)]))<.002)}
    out=y>4.5
    g["string round"]=(C[:,0]<0.2)&(C[:,2]<20.1)&out&(y<6.0); g["root round, z 20.2-21.2"]=(C[:,2]>20.15)&(C[:,2]<21.19)&out; g["head"]=C[:,2]>=21.19; g["rest"]=~np.any(list(g.values()),0)
    for n_,m in g.items():
        if not m.any(): print(n_,"-"); continue
        i=np.flatnonzero(m)[best[m].argmin()]; j=np.flatnonzero(m)[push[m].argmin()]
        print(f"{n_:26s} centred {best[i]:.3f} at C {C[i].round(2)} fold {bp[i]:.0f} | pushed {push[j]:.3f} at C {C[j].round(2)} fold {pp[j]:.0f} on plate {BP[j].round(3)}")
    return X,C,best,push
if __name__=="__main__": main(sys.argv[1])
