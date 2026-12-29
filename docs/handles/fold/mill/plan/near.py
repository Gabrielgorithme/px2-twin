"""HANDLE-MILL-PLAN: how far the solver's halves (up_bone_<side>.brep) are from the final shape (halves.py, the CAD's own triangles) within 2, 4 and 8 mm of each judged spot: the table in the handoff. Run: python near.py"""
import sys; sys.path[:0]=["docs/handles/fold/mill/plan"]  # from the worktree root
import numpy as np, trimesh, json, gmsh
import halves as H
M=H.M; d=json.load(open("docs/handles/fold/mill/plan/fe.json"))
def cad(p): p=np.array(p,float); return np.array([(p[[0,2]]-M.O)@M.X,(p[[0,2]]-M.O)@M.Zv,p[1]])
for side in ("left","right"):
    f=f"scratch/mill_plan/up_{side}.stl"
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
    gmsh.model.occ.importShapes(f"C:/PX2work/wt2/w1/scratch/mill_plan/up_bone_{side}.brep"); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",40); gmsh.option.setNumber("Mesh.MeshSizeMax",1.5); gmsh.model.mesh.generate(2); gmsh.write(f); gmsh.finalize()
    a=trimesh.load(f); v=a.vertices; a=trimesh.Trimesh(np.c_[(v[:,[0,2]]-M.O)@M.X,(v[:,[0,2]]-M.O)@M.Zv,v[:,1]],a.faces)
    b=trimesh.load(f"C:/PX2work/scratch/handle_final/final_bone_{side}.ply",process=False)
    pa,_=trimesh.sample.sample_surface(a,150000,seed=1); pb,_=trimesh.sample.sample_surface(b,150000,seed=1)
    da=np.concatenate([trimesh.proximity.closest_point(b,c)[1] for c in np.array_split(pa,150)]); db=np.concatenate([trimesh.proximity.closest_point(a,c)[1] for c in np.array_split(pb,150)])
    P=np.r_[pa,pb]; D=np.r_[da,db]
    for c in ("tongue_down_fine","lock_folded","arm_folded","side_down","side_down_right","side_folded","grip_left_edge_third","grip_right_edge_third"):
        if side=="right" and c in("side_down","side_folded","grip_left_edge_third") or side=="left" and "right" in c: continue
        for t in d[c]["parts"]["bone"]["MPa_at_x_y_z"][:3]:
            q=cad(t[1:4]); r=np.linalg.norm(P-q,axis=1)
            out=[]
            for R in (2,4,8):
                m=r<R; i=np.argmax(np.where(m,D,-1)); out.append((R,int(m.sum()),round(float(D[i]),2),np.round(P[i],1).tolist()))
            print(side,c,t[:4],"in CAD axes",q.round(1).tolist(),out)
