"""Own 2-body dynamic estimate of the release (NOT the twin): nut (driven by the string) pushes the O3 nose dowel of the sear.
Penalty contact + Coulomb kinetic friction at the contact, Coulomb friction at the sear pivot pin (r 1.5), constant sear-spring
closing torque. Inertias estimated from the outlines. Labels: estimate."""
import json, math, sys
import numpy as np, shapely
from fast import K, R, base, mir, load
sp0,dj0,nut,dc0=base(); k=K(nut); pr=sp0["profiles_rel_B"]
def polyJ(P, n=200):
    poly=shapely.Polygon(P); x0,y0,x1,y1=poly.bounds; xs=np.linspace(x0,x1,n); ys=np.linspace(y0,y1,n); X,Y=np.meshgrid(xs,ys)
    inside=shapely.contains_xy(poly,X.ravel(),Y.ravel()); dA=(xs[1]-xs[0])*(ys[1]-ys[0])
    return poly.area, float(((X.ravel()**2+Y.ravel()**2)*inside).sum()*dA)
An,Jn=polyJ(nut); As,Js=polyJ(mir(pr["sear"])); At,Jt=polyJ(mir(pr["trigger"]))
I_nut=7.7e-6*6.625*Jn*1e-6       # kg m2 (steel, 6.625 wide)
t_s=3399.0/As; I_sear=2.81e-6*t_s*Js*1e-6 + 1.5e-3*(14.5e-3)**2   # 7075 outline scaled to the CAD volume 3399 mm3, + ~1.5 g steel roller/axle at the tail (guess)
I_trig=2.81e-6*7.0*Jt*1e-6       # trigger 7075, 7 mm (guess)
print("areas nut %.0f sear %.0f trig %.0f mm2; I_nut %.2e I_sear %.2e I_trig %.2e kg m2"%(An,As,At,I_nut,I_sear,I_trig))
def run(dc,S,N,mu,mu_p,m_eff=0.04,F=517.0,trig_frac=0.8,spring=40.0,kc=2.0e5,r=1.5,rp=1.5,al0=2.8,tmax=6e-3,dt=2e-7,log=False):
    arm=8.83; T=F*arm
    I_n=I_nut+m_eff*(arm*1e-3)**2; I_s=I_sear+trig_frac*I_trig
    st=k.state(al0,dc,S,N,r); th=st["th"]; al=al0; w_n=0.0; w_s=0.0; t=0.0; minpush=90; stuck_t=0; hist=[]
    while t<tmax:
        c,si=math.cos(math.radians(th)),math.sin(math.radians(th))
        Dw=R(al)@dc+S; d=Dw-N; q=np.array([c*d[0]+si*d[1],-si*d[0]+c*d[1]])
        pt=shapely.Point(q); dist=k.ring.distance(pt); inside=k.poly.contains(pt)
        g=(-dist if inside else dist)-r
        tau_n=T; tau_s=spring   # +al = closing
        Nf=0.0
        if g<0:
            cl=k.ring.interpolate(k.ring.project(pt)); cl=np.array([cl.x,cl.y]); Cw=R(th)@cl+N
            n=(Dw-Cw); n/= (np.linalg.norm(n) or 1)
            if inside: n=-n
            rn=Cw-N; rs=Cw-S
            vn=np.array([-rn[1],rn[0]])*w_n; vs=np.array([-rs[1],rs[0]])*w_s; vrel=vn-vs   # nut surface relative to dowel, mm/s
            tg=np.array([-n[1],n[0]]); vt=float(vrel@tg); vnn=float(vrel@n)
            Nf=max(0.0,kc*(-g)+ 30.0*vnn)      # light damping
            Ft=mu*Nf*math.tanh(vt/20.0)        # on the sear, dragged with the nut
            Fs=Nf*n+Ft*tg
            tau_s+=rs[0]*Fs[1]-rs[1]*Fs[0]; tau_n-=rn[0]*Fs[1]-rn[1]*Fs[0]
            Rmag=float(np.linalg.norm(Fs))
            tau_s-=mu_p*rp*Rmag*math.tanh(w_s/5.0)
            tau_n-=0.1*1.51*Rmag*math.tanh(w_n/5.0)
            push=math.degrees(math.atan2(abs(rs[0]*n[1]-rs[1]*n[0]),abs(float(rs@n)))); minpush=min(minpush,push)
        w_n+=tau_n*1e-3/I_n*dt; w_s+=tau_s*1e-3/I_s*dt
        th+=math.degrees(w_n*dt); al+=math.degrees(w_s*dt); t+=dt
        if al>al0: al=al0; w_s=min(w_s,0.0)   # close stop
        if log and int(t/dt)%500==0: hist.append((t*1e3,th,al,w_n,w_s,Nf))
        if th>25 or al<-28: return dict(fired=True,t_ms=t*1e3,th=th,al=al,minpush=minpush,hist=hist)
        if t>1e-3 and abs(w_n)<0.5 and abs(w_s)<0.5 and g<0:
            stuck_t+=dt
            if stuck_t>3e-4: return dict(fired=False,t_ms=t*1e3,th=th,al=al,minpush=minpush,hist=hist)
        else: stuck_t=0
    return dict(fired=None,t_ms=t*1e3,th=th,al=al,minpush=minpush,hist=hist)
if __name__=="__main__":
    sp1,dj1=load("f154"); dc=mir(sp1["profiles_rel_B"]["sear_vs_nut"][1]).mean(0); S=np.array(dj1["pivots_sim"]["sear"]); N=np.array(dj1["pivots_sim"]["nut"])
    out=[]
    for (mu,mu_p) in ((0.15,0.10),(0.30,0.15),(0.30,0.30),(0.40,0.15),(0.45,0.15),(0.45,0.30),(0.50,0.15),(0.55,0.15),(0.60,0.15),(0.60,0.45),(0.70,0.15)):
        for (m_eff,tf) in ((0.04,0.8),(0.02,0.0),(0.08,0.8)):
            r=run(dc,S,N,mu,mu_p,m_eff=m_eff,trig_frac=tf)
            print("build154 mu %.2f pivot %.2f m_eff %.0f g trig %.1f -> fired %s t %.2f ms nut %.1f sear %.1f"%(mu,mu_p,m_eff*1e3,tf,r["fired"],r["t_ms"],r["th"],r["al"]),flush=True)
            out.append(dict(mu=mu,mu_p=mu_p,m_eff=m_eff,trig=tf,**{k_:v for k_,v in r.items() if k_!="hist"}))
    json.dump(out,open("dyn.json","w"),indent=1)
