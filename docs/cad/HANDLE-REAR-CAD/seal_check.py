"""HandleSeal outside SolidWorks, from the same table (seal_shape.py): one piece? fits? -> scratch/rear/drawn/HandleSeal.stl. Argument: squeeze (0 closed, 0.1 free)"""
import sys, math, json
sys.path.insert(0,'docs/cad/HANDLE-REAR-CAD')
import seal_shape as H
import build123d as b, numpy as np
SQ=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
B=lambda x: min(0.0,.1192*(x-39.81))+.0
U=lambda x: -.086+.1184*(x-34.11)
def face(pts3):
    return b.Face(b.Wire.make_polygon([b.Vector(*p) for p in pts3],close=True))
def exY(pts,y0,y1):
    return b.Solid.extrude(face([(x,y0,z) for x,z in pts]),b.Vector(0,y1-y0,0))
def exX(pts,x0,x1): return b.Solid.extrude(face([(x0,y,z) for y,z in pts]),b.Vector(x1-x0,0,0))
def box(x0,x1,y0,y1,z0,z1): return exY([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1)
def cyl(c,ax,r,l): return b.Solid.make_cylinder(r,l,b.Plane(origin=c,z_dir=ax))
parts={}
up=lambda q:(q[0],q[1]+(SQ if len(q)>2 else 0))
def boxed(t):
    ax,a,e,o=t; o=[up(q) for q in o.values()]
    return exY(o,a,e) if ax=="xz" else exX(o,a,e)
def rim(x0,s):
    t=math.radians(2.65); pts=[]; E=[]
    p0=(x0,22.1+(x0-25.55)*math.tan(t)); x,y=25.55,22.1; E.append(b.Edge.make_line((p0[0],s*p0[1],0),(x,s*y,0))); t=math.pi+t
    for R,xn in ((74,17.5),(21,11.5),(10,7.75),(20,None)):
        cx,cy=x-math.sin(t)*R,y+math.cos(t)*R; t0=t
        t=math.pi-math.asin((xn-cx)/R) if xn else 2*math.pi-math.acos((cy-9.25)/R)
        q=lambda a:(cx+math.sin(a)*R,s*(cy-math.cos(a)*R),0)
        E.append(b.Edge.make_three_point_arc(q(t0),q((t0+t)/2),q(t))); x,y=q(t)[0],s*q(t)[1]
    w=b.Wire(E); f=face([(x0,s*(p0[1]-a),z) for a,z in [up(q) for q in H.LIP.values()]])
    return b.Solid.sweep(f,w,transition=b.Transition.RIGHT)
for n,s in (("Left",1),("Right",-1)):
    y0,y1=sorted((s*8.0,s*9.25)); parts["Rim"+n]=(rim(H.RIM_START[n],s)-box(4,6.95,y0,y1,-.5,1)).solids()[0]
for n,t in H.BOXES.items(): parts[n]=boxed(t)
parts["Wall"]=b.Solid.loft([b.Wire.make_polygon([b.Vector(x,*up(q)) for q in o.values()],close=True) for x,o in H.WALL.items()],True)
for y in H.LIP_PEGS: parts[f"peg{y}"]=cyl((*y,-2.5),(0,0,1),1.05,2.6)
K=H.CREST; C=(K["Centre_X"],K["Centre_Z"]); R=K["Crest_R"]; r=K["Hollow_R"]; Z0=K["Level_Z"]
zc=Z0+r; xc=C[0]+math.sqrt((R+r)**2-(zc-C[1])**2)
T=(C[0]+(xc-C[0])*R/(R+r),C[1]+(zc-C[1])*R/(R+r)); a1=math.atan2(T[1]-C[1],T[0]-C[0]); a0=math.acos((K["End_X"]-C[0])/R)
on=lambda a:(C[0]+R*math.cos(a),C[1]+R*math.sin(a)); h0=-math.pi/2; h1=math.atan2(T[1]-zc,T[0]-xc); h1-=2*math.pi*(h1>0); hm=lambda a:(xc+r*math.cos(a),zc+r*math.sin(a))
for s,n in ((1,"L"),(-1,"R")):
    Y=s*K["Edge_Y"]; v=lambda p:(p[0],Y,p[1]); X0=K["Start_X"]
    w=b.Wire([b.Edge.make_line(v((X0,Z0)),v((xc,Z0))),b.Edge.make_three_point_arc(v((xc,Z0)),v(hm((h0+h1)/2)),v(T)),b.Edge.make_three_point_arc(v(T),v(on((a0+a1)/2)),v(on(a0)))])
    parts["Tongue"+n]=b.Solid.sweep(face([(X0,s*(K["Edge_Y"]-a),Z0+zz) for a,zz in map(up,H.TONGUE.values())]),w,transition=b.Transition.RIGHT)
    for k,(ax,a,e,o) in H.LINKS.items(): parts[k+n]=boxed((ax,*sorted((s*a,s*e)),o))
    for px in H.SNAP_REAR_X:
        e=(px-C[0],math.sqrt(H.SNAP_REACH**2-(px-C[0])**2)); pz=C[1]+e[1]; e=(e[0]/H.SNAP_REACH,e[1]/H.SNAP_REACH); t=(-e[1],e[0]); y0,y1=sorted((s*7.8,s*8.55))
        parts[f"snap{n}{px}"]=cyl((px,s*7.8,pz),(0,s,0),1.0,.75); parts[f"neck{n}{px}"]=exY([(px+t[0]*q+e[0]*l,pz+t[1]*q+e[1]*l) for q,l in ((-.75,0),(.75,0),(.75,1.55),(-.75,1.55))],y0,y1)
    parts["snap"+n]=cyl((H.SNAP_FRONT[0],s*7.8,H.SNAP_FRONT[1]),(0,s,0),1.0,1.35); y0,y1=sorted((s*7.8,s*9.15)); parts["neck"+n]=box(7,8.5,y0,y1,-.9,.6)
S=None
for k,p in parts.items():
    if not p.is_valid or p.volume<=0: print("bad",k,p.is_valid,p.volume)
    S=p if S is None else S+p
S=b.Compound(children=list(S.solids())) if len(S.solids())>1 else S
print("solids",[(round(q.volume,2),[round(x,1) for x in (*q.bounding_box().min,*q.bounding_box().max)]) for q in S.solids()],"total",round(S.volume,1))
b.export_step(S,f"scratch/cad/HandleSeal_check{'_free' if SQ else ''}.step")
import trimesh
P=[]
for q in S.solids():
    v,t=q.tessellate(.01,.15); me=trimesh.Trimesh([(p.X,p.Y,p.Z) for p in v],t); me.merge_vertices(digits_vertex=4); me.update_faces(me.nondegenerate_faces()); P.append(me); print("watertight",me.is_watertight,round(me.volume,1))
me=trimesh.util.concatenate(P); me.apply_translation([-300,-.05,-3.474]); me.export(f"scratch/rear/drawn/../{'free' if SQ else 'drawn'}/HandleSeal.stl")
