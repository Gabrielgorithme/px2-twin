"""The bones' lower edges over the web of the hand: 2.5 outside, 1.5 inside (were 1.5 and sharp)."""
import links as L
import numpy as np
import trimesh
from links import D
from shapely.geometry import LineString, Point
YI,YO=D["plate_in"],D["plate_out"]
def path():
    n=L.neck(); e=LineString(n.exterior.coords)
    a,b=e.project(Point(-331.5,-43.9)),e.project(Point(-298.3,-52.5))
    a,b=min(a,b),max(a,b)
    m=e.interpolate((a+b)/2)
    if abs(m.z if m.has_z else m.y)+0<38 or m.y>-40: a,b=b,a+e.length
    t=np.linspace(a,b,46); q=np.array([e.interpolate(k%e.length).coords[0] for k in t]); 
    if q[0,0]>q[-1,0]: q=q[::-1]
    d=np.gradient(q,axis=0); nn=np.c_[-d[:,1],d[:,0]]/np.linalg.norm(d,axis=1)[:,None]
    for _ in range(2): nn[1:-1]=(nn[:-2]+2*nn[1:-1]+nn[2:])/4
    nn/=np.linalg.norm(nn,axis=1)[:,None]
    if n.contains(Point(q[20]+nn[20])): nn=-nn
    return q,nn                                               # points, normal out of the metal
def sections(R,s,outer):
    q,n=path(); k=np.minimum(np.arange(len(q)),np.arange(len(q))[::-1])/7.0; r=0.25+(R-0.25)*np.clip(k,0,1)**.8
    sg=1 if outer else -1; y0=YO if outer else YI; out=[]
    for p,m,rr in zip(q,n,r):
        a=np.radians(np.linspace(0,90,13)); u=-rr+rr*np.sin(a); y=-rr+rr*np.cos(a)      # u along the normal, y towards the face
        U=np.r_[u,1.5,1.5,-rr]; Y=np.r_[y,-rr,1.5,1.5]
        out.append(np.c_[p[0]+m[0]*U, s*(y0+sg*Y), p[1]+m[1]*U])
    return out
def mesh(R,s,outer):
    S=sections(R,s,outer); n=len(S[0]); V=np.vstack(S); F=[]
    for i in range(len(S)-1):
        for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F+=[[a,b,b+n],[a,b+n,a+n]]
    c0,c1=len(V),len(V)+1; V=np.vstack([V,S[0][[0,12,13,14,15]].mean(0),S[-1][[0,12,13,14,15]].mean(0)]); l=(len(S)-1)*n
    for j in range(n): F+=[[c0,(j+1)%n,j],[c1,l+j,l+(j+1)%n]]
    m=trimesh.Trimesh(V,F); m.fix_normals(); assert m.is_volume,'tool'; return m
def occ_tool(occ,R,s,outer,off=0.05):
    """the same round for the stress solids: `off` further out, so that it cuts the faces at a small angle instead of just touching them (touching left faces of zero area)"""
    q,n=path(); S=sections(R,s,outer); m=len(S)-1; sg=1 if outer else -1; w=[]
    for k in sorted({0,3,6,*range(11,m-8,6),m-6,m-3,m}):
        c=S[k]+off*np.array([n[k][0],s*sg,n[k][1]])
        p=[occ.addPoint(*v) for v in c]; w.append(occ.addWire([occ.addSpline([p[0],p[4],p[8],p[12]]),*[occ.addLine(p[i],p[(i+1)%16]) for i in range(12,16)]]))
    return [e for e in occ.addThruSections(w,makeSolid=True,makeRuled=False) if e[0]==3]


TOOLS=((2.5,True),(1.5,False))
