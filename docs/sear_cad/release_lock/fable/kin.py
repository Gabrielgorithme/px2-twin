import json, math, sys
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import nearest_points
from geom import load, rot
mir=lambda R: np.c_[-np.asarray(R,float)[:,0], np.asarray(R,float)[:,1]]
def circ_fit(ring):
    P=np.asarray(ring,float); c=P.mean(0); r=np.hypot(*(P-c).T).mean(); return c,r, np.hypot(*(P-c).T).std()
class Model:
    def __init__(s,tag,design="l2cad_v-0.52_c2.8_s-14.0"):
        sp,dj=load(tag,design); s.dj=dj
        pr=sp["profiles_rel_B"]; s.N=np.array(dj["pivots_sim"]["nut"]); s.S=np.array(dj["pivots_sim"]["sear"])
        s.nut=mir(pr["nut"]); c,r,sd=circ_fit(mir(pr["sear_vs_nut"][1])); s.dc=c; s.r=r; s.sd=sd
    def nutpoly(s,th): return Polygon(rot(s.nut,th)+s.N)
    def D(s,al,dc=None,S=None):
        dc=s.dc if dc is None else dc; S=s.S if S is None else S
        return rot(np.array([dc]),al)[0]+S
    def contact(s,al,dc=None,S=None,r=None,th0=-3,th1=25):
        r=s.r if r is None else r; S=s.S if S is None else S
        D=Point(*s.D(al,dc,S))
        f=lambda th: s.nutpoly(th).exterior.distance(D)-r if not s.nutpoly(th).contains(D) else -r
        # scan up from th0 for first touching
        th=th0; step=0.25
        if f(th)<0: return None
        while th<th1 and f(th+step)>0: th+=step
        if th>=th1: return None
        lo,hi=th,th+step
        for _ in range(40):
            m=(lo+hi)/2
            if f(m)>0: lo=m
            else: hi=m
        P=s.nutpoly(lo); C=nearest_points(P.exterior,D)[0]; C=np.array([C.x,C.y]); Dn=np.array([D.x,D.y])
        n=(Dn-C)/np.linalg.norm(Dn-C); rc=C-S
        lever=rc[0]*n[1]-rc[1]*n[0]; R=np.linalg.norm(rc)
        return dict(al=al,th=lo,C=C,n=n,lever=lever,R=R,push=math.degrees(math.asin(min(1,abs(lever)/R))),
                    farm=float(rc@n), sgn=np.sign(lever))
    def sweep(s,a0=3.0,a1=-30,da=0.05,**k):
        out=[]
        for al in np.arange(a0,a1,-da):
            c=s.contact(al,**k)
            if c is None: break
            out.append(c)
        return out
    def dip(s,**k):
        sw=s.sweep(**k)
        # only where lever sign same as at start (opening)
        m=min(sw,key=lambda c:c["push"]); return m, sw
if __name__=="__main__":
    for tag,des in (("f0",None),("f1",None),("f12",None),("f96",None),("f154",None),("f154","l2cad_v-0.60_c3.25_s-16.9")):
        M=Model(tag,*( [des] if des else []))
        m,sw=M.dip()
        tr=M.dj["trace"] or [[0,0,0,0]]; k=min(tr,key=lambda r:r[3])
        print(tag,des or "", "dowel c",np.round(M.dc,3),"r",round(M.r,4),round(M.sd,4),"| exact dip %.2f at sear %.2f nut %.2f lever %.3f R %.3f farm %.3f | twin sampled min %.2f at sear %.2f nut %.2f"%(m["push"],m["al"],m["th"],m["lever"],m["R"],m["farm"],k[3],k[1],k[0]), "| start push %.1f th %.2f"%(sw[0]["push"],sw[0]["th"]))
