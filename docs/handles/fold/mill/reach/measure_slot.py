"""MILL-REACH: how deep the bow piece's slot is, along three cutter directions, with rays through its solid.
Run: python measure_slot.py <folder of easy.py> <bow_piece.step> [...]  (easy.py: docs/handles/fold/easy_mill, branch run2/HANDLE-EASY-MILL)"""
import gmsh, numpy as np, trimesh, sys, math
sys.path.insert(0,sys.argv[1])
import easy as E
for f in sys.argv[2:]:
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
    gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",1.5); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",24); gmsh.model.mesh.generate(2)
    t,c,_=gmsh.model.mesh.getNodes(); c=c.reshape(-1,3); ix={k:i for i,k in enumerate(t)}
    _,n=gmsh.model.mesh.getElementsByType(2); gmsh.finalize()
    F=np.array([ix[k] for k in n]).reshape(-1,3)
    q=c[:,[0,2]]-E.C0; P=np.c_[q@E.FN,c[:,1],q@E.FS]
    m=trimesh.Trimesh(P,F); print(f,m.is_watertight,m.bounds.round(2).tolist(),round(abs(m.volume),1))
    # rays from the open side down the slot's axis, at y=0 (slot) and y=+-4.6..9 (arms)
    for nm,ax,up in (("tilted from rear",E.AX,E.UP),("square from rear",np.array([1.,0]),np.array([0.,1])),("from below",np.array([0.,-1]),np.array([1.,0]))):
        A0=np.array(E.B["A0"]); out=[]
        for s in np.arange(-26,40,1.0):
            r=[]
            for y in (0.,3.9,5.0,6.5,8.0,9.0):
                o=A0+up*s+ax*80
                L,_,_=m.ray.intersects_location([[o[0],y,o[1]]],[[-ax[0],0,-ax[1]]])
                r.append(round(max((L[:,[0,2]]-A0)@ax),1) if len(L) else None)
            if r[0] is not None or r[3] is not None: out.append((round(s,0),r))
        print(nm); [print("  ",*k) for k in out]
