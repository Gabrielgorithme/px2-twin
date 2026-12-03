import trimesh, numpy as np
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.ops import polygonize, unary_union
M='data/cad_exports/2026-11-30_v1/meshes/'
def secpoly(m, origin, normal, drop):
    s=m.section(plane_origin=origin,plane_normal=normal)
    if s is None: return None
    keep=[i for i in range(3) if i!=drop]
    segs=[LineString(s.vertices[e.points][:,keep]) for e in s.entities]
    polys=list(polygonize(unary_union(segs)))
    res=Polygon()
    for p in polys:
        d=sum(1 for q in polys if q is not p and q.contains(p.representative_point()))
        res = res.union(p) if d%2==0 else res.difference(p)
    return res
for n in ['LimbClamp','ExtLimbClamp','LimbClampSpacer']:
    m=trimesh.load(M+n+'__Default.stl')
    print('==',n, np.round(m.bounds,3).tolist())
    # cylinders: find vertices on circles: report unique radii about candidate axes
    b=m.bounds
    for z in np.linspace(b[0,2]+0.05,b[1,2]-0.05,7):
        P=secpoly(m,[0,0,z],[0,0,1],2)
        if P is None: continue
        geoms=[P] if P.geom_type=='Polygon' else list(P.geoms)
        print(' z=%.2f'%z, [ (np.round(g.bounds,2).tolist(), [np.round(Polygon(h).bounds,2).tolist() for h in g.interiors]) for g in geoms])
print('######')
for n in ['LimbClamp','ExtLimbClamp']:
    m=trimesh.load(M+n+'__Default.stl'); b=m.bounds
    for ax in (0,1):
        for c in np.linspace(b[0,ax]+0.05,b[1,ax]-0.05,7):
            o=[0,0,0]; o[ax]=c; nn=[0,0,0]; nn[ax]=1
            P=secpoly(m,o,nn,ax)
            if P is None: continue
            geoms=[P] if P.geom_type=='Polygon' else list(P.geoms)
            print(n,'ax',ax,'=%.2f'%c, [ (np.round(g.bounds,2).tolist(), round(g.area,1), [np.round(Polygon(h).bounds,2).tolist() for h in g.interiors]) for g in geoms])
