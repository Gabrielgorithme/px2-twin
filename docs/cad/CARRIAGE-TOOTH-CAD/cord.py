"""CARRIAGE-TOOTH-CAD: does the string keep its place? Right plate old and new, carriage frame C (as cord.py of CARRIAGE-TAPE-CAD, which does the distance to the post).
Place: how far out the tooth holds the string's leg (support of the tooth's section at the cord's height along the leg's normal). Beside it, the tooth thinned by its own
thickness instead (round 0.10 towards the middle). Needs scratch/old_PlateSliderV3_M.step (the CAD before) -> cord.json"""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np, gmsh
H=Path(__file__).resolve().parent; R=H.parents[2]
def mod(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C=mod("cord",H.parent/"CARRIAGE-TAPE-CAD/cord.py"); F=mod("solve",H/"solve.py").FF
F.STEP={"R":R/"scratch/old_PlateSliderV3_M.step"}; new=R/"scratch/tooth_R_new.step"; old=R/"scratch/tooth_R_old.step"
REPO=F.REPO; import shutil
def tob(step,out):
    F.STEP={"R":step}; keep=R/"scratch/fe_final_R.step"; bak=keep.read_bytes() if keep.exists() else None
    shutil.copy(F.to_b("R"),out)
    if bak: keep.write_bytes(bak)
tob(R/"scratch/old_PlateSliderV3_M.step",old); tob(H/"PlateSliderV3_M_drawn.step",new)
def section(step):
    """points of the tooth's round at the cord's height: the solid cut by thin slices across z of frame C"""
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.model.occ.importShapes(str(step)); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",0.03); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",0)
    S=[s for s in gmsh.model.getEntities(2)]
    def near(s):
        b=gmsh.model.getBoundingBox(*s); X=C.b2c(np.array([[x,y,z] for x in (b[0],b[3]) for y in (b[1],b[4]) for z in (b[2],b[5])])); y=-X[:,1]
        return y.min()<6.2 and y.max()>4 and y.max()<7.2 and X[:,0].min()<3 and X[:,0].max()>-2 and X[:,2].min()<20 and X[:,2].max()>18.5
    gmsh.model.setVisibility(gmsh.model.getEntities(),0); gmsh.model.setVisibility([s for s in S if near(s)],1,True); gmsh.option.setNumber("Mesh.MeshOnlyVisible",1)
    gmsh.model.mesh.generate(2); X=np.array(gmsh.model.mesh.getNodes()[1]).reshape(-1,3); gmsh.finalize(); X=C.b2c(X)*[1,-1,1]+[0,.1,0]
    return X[(abs(X[:,2]-19.389)<.02)&(X[:,0]<3.5)&(X[:,1]>4.2)&(X[:,1]<6.1)]
out={"label":"simulated (geometry)","string_leg_deg":{},"to_post_mm":{}}
P={"before":section(old),"now":section(new)}
S0=math.degrees(math.atan2(.355,.935))
for a in (S0+20,S0+5,S0,S0-1,S0-3):
    n=np.array([-math.sin(math.radians(a)),math.cos(math.radians(a))]); r={k:float((X[:,:2]@n).max()) for k,X in P.items()}
    i=(P["now"][:,:2]@n).argmax()
    out["string_leg_deg"][f"{a:.1f}"]=dict(outward_shift_mm=round(r["now"]-r["before"],4),leaves_at=P["now"][i].round(2).tolist())
for lab,st,yc in (("before",old,4.5),("now",new,4.5),("tooth thinned as a whole instead",old,4.4)):
    X=C.pts(st); out["to_post_mm"][lab]={k:C.gap(X,yc,math.radians(S0+a),d,.10)[0] for k,a,d in (("cord 2.67",0,2.67),("cord 2.85",0,2.85),("1 deg flatter",-1,2.67))}
(H/"cord.json").write_text(json.dumps(out,indent=1)+"\n",encoding="utf-8",newline="\n"); print(json.dumps(out,indent=1))
