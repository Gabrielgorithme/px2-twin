import trimesh, numpy as np
from shapely.geometry import LineString, MultiLineString
M='data/cad_exports/2026-11-30_v1/meshes/'
m=trimesh.load(M+'LeftCam__Default.stl')
def rays(z, angs):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    ML=MultiLineString([s.vertices[e.points][:,:2] for e in s.entities])
    out=[]
    for a in angs:
        u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
        I=LineString([u*0.01,u*40]).intersection(ML)
        pts=[I] if I.geom_type=='Point' else list(getattr(I,'geoms',[]))
        r=sorted(set(round(float(np.hypot(p.x,p.y)),2) for p in pts if p.geom_type=='Point'))
        out.append(r)
    return out
angs=list(range(0,360,10))
for z in [-4.1,-3.0,-2.1,-0.45,-0.1,0.15,0.45,1.0,2.1,3.0,3.9,4.1]:
    R=rays(z,angs)
    print(z, ' '.join(f"{a}:{'/'.join(str(x) for x in r[:4])}" for a,r in zip(angs,R)))
