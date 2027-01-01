# new plate outline against the handle's own outline, B x-z: gap, silhouettes, and old-against-new forward of x -265
import json,numpy as np,gmsh,sys
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union,polygonize
d=json.load(open('scratch/before.json'))['T'];F=json.load(open('scratch/step/files.json'))
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0)
def prof(step,t,y):
    """outline of the planar faces lying at y (B)"""
    gmsh.clear();gmsh.model.occ.importShapes(step);gmsh.model.occ.synchronize()
    R=np.array(t[:9]).reshape(3,3);T=np.array(t[9:12])*1e3;ps=[]
    for _,f in gmsh.model.getEntities(2):
        cl=gmsh.model.getBoundary([(2,f)],oriented=False)
        segs=[]
        for _,e in cl:
            e=abs(e);lo,hi=gmsh.model.getParametrizationBounds(1,e);u=np.linspace(lo[0],hi[0],200)
            P=np.array(gmsh.model.getValue(1,e,u)).reshape(-1,3)@R+T
            segs.append(P)
        if not segs or max(abs(s[:,1]-y).max() for s in segs)>.02: continue
        g=list(polygonize(unary_union([LineString(np.round(s[:,[0,2]],6)) for s in segs])))
        if g: g.sort(key=lambda a:-a.area); ps.append(g[0].difference(unary_union(g[1:])) if len(g)>1 else g[0])
    return unary_union(ps)
k="A. Slider-1/SliderBody_MidPlate2-1"
old=prof(F[d[k]['path']],d[k]['T'],10.5);new=prof(sys.argv[1],d[k]['T'],10.5)
H=prof(F[d["A. Handles-1/HandleLeft-1"]['path']],d["A. Handles-1/HandleLeft-1"]['T'],10.5)
import pickle;pickle.dump((old,new,H),open('scratch/prof.pkl','wb'))
print('areas',old.area,new.area,(old.area-new.area)*3)
fw=box(-265.0,-50,-150,60);print('forward of -265 changed mm2',old.intersection(fw).symmetric_difference(new.intersection(fw)).area)
hh=Polygon(max([H] if H.geom_type=='Polygon' else H.geoms,key=lambda g:g.area).exterior)
beh=box(-400,-50,-266.77,60)
print('old past handle outline mm2',old.intersection(beh).difference(hh.buffer(.002)).area,' new',new.intersection(beh).difference(hh.buffer(.002)).area)
for x in (-313.5,-310,-307,-304.4,-302,-299,-296,-290,-280,-270,-267.0):
    l=LineString([(x,-20),(x,30)]);f=lambda g:g.intersection(l).bounds[1]
    print(x,'handle %.2f plate %.2f inside %.2f'%(f(hh),f(new),f(new)-f(hh)))
c=LineString([p for p in new.exterior.coords if -313.5<p[0]<-267.5 and p[1]<5.2]); hb=hh.exterior
g=[hb.distance(Point(p)) for p in c.coords];print('normal gap min %.3f max %.3f'%(min(g),max(g)))
