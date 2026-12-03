import trimesh, numpy as np
M='data/cad_exports/2026-11-30_v1/meshes/'
m=trimesh.load(M+'LeftCam__Default.stl'); v=m.vertices; r=np.hypot(v[:,0],v[:,1])
for lo,hi in [(4.9,5.01),(5.9,6.01),(6.01,7.6)]:
    s=(r>lo)&(r<hi); print(lo,hi, np.unique(np.round(v[s,2],3)))
