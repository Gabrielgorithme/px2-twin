import trimesh, numpy as np, json
from shapely.geometry import Polygon
M='data/cad_exports/2026-11-30_v1/meshes/'
tf=json.load(open('data/cad_exports/2026-11-30_v1/transforms.json'))
k=[k for k in tf if 'Tensioner' in k][0]; print(k, {kk:(vv if not isinstance(vv,list) or len(vv)<20 else '...') for kk,vv in tf[k].items()})
m=trimesh.load(M+'Tensioner__Default.stl'); print(m.bounds)
def rings(m, origin, normal):
    s=m.section(plane_origin=origin, plane_normal=normal)
    P,T=s.to_2D() if False else (None,None)
    out=[]
    for e in s.entities:
        pts=s.vertices[e.points]
        out.append(pts)
    return out
# section normal to the part's thin direction: find the thin axis
ext=m.bounds[1]-m.bounds[0]; print('extent',ext)
