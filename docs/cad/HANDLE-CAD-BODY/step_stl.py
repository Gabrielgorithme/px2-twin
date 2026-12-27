import sys,gmsh,numpy as np
T={"HandleLeft":(-284.994,-2.721,19.853),"HandleRight":(-326.509,-37.46,7.683),"HandleMiddle":(-236.804,28.552,14.006),"HandleStock":(-255.887,10.5,23.0)}
f,p,out=sys.argv[1:4]; h=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
gmsh.initialize(); g=gmsh; o=g.model.occ; g.option.setNumber("General.Terminal",0)
e=o.importShapes(f)
if p in T: o.rotate(e,0,0,0,0,0,1,np.pi/2); o.translate(e,*T[p])
elif p!="B":
    o.translate(e,*map(float,p.split(",")))
o.synchronize()
for k,v in (("Mesh.MeshSizeFromCurvature",60),("Mesh.MeshSizeMax",h),("Mesh.MeshSizeMin",0.05),("Mesh.Algorithm",6),("Mesh.Binary",1)): g.option.setNumber(k,v)
g.model.mesh.generate(2); g.write(out)
