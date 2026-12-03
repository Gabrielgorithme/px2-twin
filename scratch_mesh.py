import trimesh, numpy as np, sys
M='data/cad_exports/2026-11-30_v1/meshes/'
for n in ['LeftCam','6X25','LimbClamp','ExtLimbClamp','CableKnob','Tensioner']:
    m=trimesh.load(M+n+'__Default.stl')
    print(n, 'bounds', np.round(m.bounds,3).tolist(), 'vol', round(m.volume,2))
m=trimesh.load(M+'LeftCam__Default.stl')
v=m.vertices
r=np.hypot(v[:,0],v[:,1])
print('cam: min r of vertices', r.min(), ' near-axis rings:', np.unique(np.round(r[r<8],3))[:20])
for z in np.arange(m.bounds[0,2]+0.05, m.bounds[1,2], 0.5):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    if s is None: continue
    p,_=s.to_2D(to_2D=np.eye(4))
    polys=p.polygons_full
    holes=[ (np.array(h.coords)) for P in polys for h in P.interiors]
    hs=[(round(float(np.hypot(*h.mean(0))),2), round(float(np.ptp(h[:,0])),3), np.round(h.mean(0),3).tolist()) for h in holes]
    print(round(z,2), 'n_poly',len(polys), 'area',round(sum(P.area for P in polys),1),'holes',hs)
