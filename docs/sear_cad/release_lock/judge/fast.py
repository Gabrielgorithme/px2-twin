import json, math, sys
import numpy as np, shapely
from geom import load
MAIN="C:/PX2work/main"
for q in ("", "/docs/trigger_chk1","/docs/trig_hold"): sys.path.insert(0,MAIN+q)
mir=lambda R: np.c_[-np.asarray(R,float)[:,0], np.asarray(R,float)[:,1]]
def R(deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return np.array([[c,-s],[s,c]])
class K:
    """nut polygon (nut frame, sim axes) vs a circle of radius r on the sear."""
    def __init__(s, nut_local):
        s.P=np.asarray(nut_local,float); s.ring=shapely.LinearRing(s.P); s.poly=shapely.Polygon(s.P); shapely.prepare(s.poly); shapely.prepare(s.ring)
    def touch(s, Dw, N, r, th_lo=-6.0, th_hi=30.0):
        """smallest nut angle (scanning up) at which the nut touches a circle centre Dw (world)."""
        def f(ths):
            ths=np.atleast_1d(ths); c,si=np.cos(np.radians(ths)),np.sin(np.radians(ths)); d=Dw-N
            x=c*d[0]+si*d[1]; y=-si*d[0]+c*d[1]; pts=shapely.points(np.c_[x,y])
            dist=shapely.distance(s.ring,pts); inside=shapely.contains(s.poly,pts)
            return np.where(inside,-dist,dist)-r, np.c_[x,y]
        ths=np.arange(th_lo,th_hi,0.1); g,_=f(ths)
        if g[0]<=0: return None
        i=np.argmax(g<=0)
        if g[i]>0: return None
        lo,hi=ths[i-1],ths[i]
        for _ in range(30):
            m=.5*(lo+hi); gm,_=f(m)
            if gm[0]>0: lo=m
            else: hi=m
        _,q=f(lo); q=q[0]
        # nearest point on ring
        cl=s.ring.interpolate(s.ring.project(shapely.Point(q))); cl=np.array([cl.x,cl.y])
        Cw=R(lo)@cl+N; n=(Dw-Cw)/np.linalg.norm(Dw-Cw)
        return lo,Cw,n,cl
    def state(s, al, dc, S, N, r):
        Dw=R(al)@dc+S; t=s.touch(Dw,N,r)
        if t is None: return None
        th,C,n,cl=t; rc=C-S; lever=rc[0]*n[1]-rc[1]*n[0]; Rr=np.linalg.norm(rc)
        return dict(al=al,th=th,C=C,n=n,cl=cl,D=Dw,lever=lever,R=Rr,farm=float(rc@n),push=math.degrees(math.atan2(abs(lever),float(rc@n))))
    def dip(s, dc, S, N, r, a0=3.0, a1=-24.0):
        best=None; prev=None
        als=np.arange(a0,a1,-0.5); st=[s.state(a,dc,S,N,r) for a in als]
        st=[x for x in st if x is not None]
        if not st: return None,[]
        # keep only before the lever sign flips / first local min
        m=min(st,key=lambda x:x["push"])
        fine=[s.state(a,dc,S,N,r) for a in np.arange(m["al"]+0.6,m["al"]-0.6,-0.02)]
        fine=[x for x in fine if x is not None]
        m2=min(fine,key=lambda x:x["push"])
        return m2, st
def base():
    sp,dj=load("f0"); pr=sp["profiles_rel_B"]
    nut=mir(pr["nut"]); dc=mir(pr["sear_vs_nut"][1]).mean(0)
    return sp,dj,nut,dc
if __name__=="__main__":
    import chk1, hold_twin as H
    rng=np.random.default_rng(H.MC_SEED); S=[chk1.sample(rng,chk1.BANDS["wide"]) for _ in range(500)]
    sp0,dj0,nut,dc0=base(); k=K(nut)
    sp1,dj1=load("f154"); dc154=mir(sp1["profiles_rel_B"]["sear_vs_nut"][1]).mean(0)
    print("nut outline same f0/f154:", np.allclose(sp0["profiles_rel_B"]["nut"],sp1["profiles_rel_B"]["nut"]))
    # calibrate: dc(sim) = dc_nom + mirror(tol_nose) ; piv_sim = piv_nom + mirror(_piv)
    t0,t1=np.array(S[0]["tol_nose_dowel_B"]),np.array(S[154]["tol_nose_dowel_B"])
    print("dc diff sim", dc154-dc0, "tol diff B", t1-t0)
    for b in ("nut","sear"):
        print(b,"piv diff sim", np.array(dj1["pivots_sim"][b])-np.array(dj0["pivots_sim"][b]), "_piv diff B", np.array(S[154]["_piv"][b])-np.array(S[0]["_piv"][b]))
    json.dump({"S0":S[0],"S154":S[154]},open("samples_chk.json","w"),default=float)
