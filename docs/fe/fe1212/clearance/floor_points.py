"""Surface points of the raised floor (top face and its rounds) from a cam STEP, part frame."""
import sys, os, numpy as np, gmsh
from matplotlib.path import Path
step, out = sys.argv[1], sys.argv[2]
OUT = [(-3.332,6.831),(-5.962,12.224),(-0.964,17.667)]
c=np.array([3.214034,15.996704]); a0=np.arctan2(17.667-c[1],-0.964-c[0]); a1=np.arctan2(11.529-c[1],3.750-c[0])
if a1>a0: a1-=2*np.pi
OUT += [tuple(c+4.5*np.array([np.cos(t),np.sin(t)])) for t in np.linspace(a0,a1,30)]
OUT += [(0.969,11.195)]
c2=np.array([1.1,10.103]); OUT += [tuple(c2+1.1*np.array([np.cos(t),np.sin(t)])) for t in np.linspace(np.pi/2+0.08,np.pi,10)]
OUT += [(0,7.6)]
OUT += [tuple(7.6*np.array([np.cos(t),np.sin(t)])) for t in np.linspace(np.pi/2,np.radians(116),12)]
poly=Path(np.array(OUT))
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
gmsh.model.occ.importShapes(step); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax",2.0); gmsh.option.setNumber("Mesh.MeshSizeMin",0.02)
gmsh.option.setNumber("Mesh.MeshSizeFromPoints",0); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",0); gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary",0)
bf=gmsh.model.mesh.field.add("Box"); F=gmsh.model.mesh.field
F.setNumber(bf,"VIn",0.06); F.setNumber(bf,"VOut",2.0)
for k,v in (("XMin",-7),("XMax",5),("YMin",6),("YMax",19.5),("ZMin",-0.1),("ZMax",1.4)): F.setNumber(bf,k,v)
F.setAsBackgroundMesh(bf)
# mesh only faces near the floor region
keep=[]
for dim,tag in gmsh.model.getEntities(2):
    x0,y0,z0,x1,y1,z1=gmsh.model.getBoundingBox(dim,tag)
    if z1>0.05 and z0<1.0 and x1>-7 and x0<5 and y1>6 and y0<19: keep.append(tag)
print("faces", len(keep))
gmsh.model.mesh.generate(2)
sel=[]; info=[]
def inpoly(Q,pad):
    return poly.contains_points(Q[:,:2],radius=pad) | poly.contains_points(Q[:,:2],radius=-pad)
for t in keep:
    _,xyz,_=gmsh.model.mesh.getNodes(2,t,includeBoundary=True)
    Q=xyz.reshape(-1,3); typ=gmsh.model.getType(2,t)
    if np.ptp(Q[:,2])<1e-3 and abs(Q[0,2]-0.6)<1e-3:      # top face (may be merged with the track floor): inside the outline only
        q=Q[inpoly(Q,0.0)]
    elif Q[:,2].max()<=float(os.environ.get("ZCAP","0.905")) and inpoly(Q,0.4).mean()>=0.5:   # rounds and step faces of the floor
        q=Q[inpoly(Q,0.4) & (Q[:,2]>=0.05)]
    else:
        q=Q[:0]
    print("  all", t, typ, len(Q), Q[:,2].min().round(3), Q[:,2].max().round(3), round(float(inpoly(Q,0.4).mean()),2), len(q))
    if len(q): sel.append(q); info.append((t,typ,len(q),Q[:,2].min().round(3),Q[:,2].max().round(3)))
gmsh.finalize()
for i in info: print(" face",i)
sel=np.vstack(sel); print("floor pts", len(sel)); np.save(out, sel)
