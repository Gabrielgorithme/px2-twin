"""NOCK-CHK release kick: cup (NutV2 claw) force on the cord while the nut opens, from latch_contact's fire frames
(quasi-static geometry: nut angle vs string x, contact normal) plus inertia (nut I, bolt mass). Hand estimate."""
import math, json, numpy as np
from px2_twin.twin.build import run_build
r = run_build("p2_sized")
lc = r.sims["latch_contact"]; lc = lc if isinstance(lc, dict) else lc.model_dump()
P = np.array(lc["nut_poly_rel_B"]); piv = np.array(lc["nut_pivot_B"])
F = float(lc["F_string_N"])
I_NUT = 1.94e-7  # kg m2, TRIG-HW section 7 (assumed, D2 nut outline)
M_S = 0.5e-3     # kg, string mass lumped at the nock (assumed: ~1/3 of 2 x 165 mm x 4.42 g/m)
RS = 1.5
def near(poly, c):
    best=(1e9,None)
    for i in range(len(poly)):
        a=poly[i]; b=poly[(i+1)%len(poly)]
        ab=b-a; t=np.clip(np.dot(c-a,ab)/max(np.dot(ab,ab),1e-12),0,1); q=a+t*ab
        d=np.linalg.norm(c-q)
        if d<best[0]: best=(d,q)
    return best
fr=[f for f in lc["frames"] if f["phase"]=="fire"]
# monotone part: string x increasing while held by nut
rows=[]; seen=set()
for f in fr:
    x=f["string_B"][0]
    if f["holder"]!="nut" or x in seen: continue
    seen.add(x); rows.append((x, f["string_B"][1], math.radians(f["nut_deg"])))
rows.sort()
x=np.array([r_[0] for r_ in rows]); z=np.array([r_[1] for r_ in rows]); th=np.array([r_[2] for r_ in rows])
x0=x[0]; s=(x-x0)*1e-3  # m
# smooth theta(s) with a cubic fit per window for derivatives
dth=np.gradient(th, s); d2th=np.gradient(dth, s)
geo=[]
for i in range(len(x)):
    t=-th[i]; R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
    poly=P@R.T+piv; c=np.array([x[i],z[i]]); d,q=near(poly,c)
    n=(c-q)/max(d,1e-9)
    geo.append((q,n,d))
print("frames held by nut:", len(x), "string travel to free %.3f mm, nut %.2f deg, string z %.3f -> %.3f" %
      ((x[-1]-x0), math.degrees(th[-1]), z[0], z[-1]))
res={}
for gr,mb in ((154,9.979e-3),(250,16.20e-3),(400,25.92e-3)):
    out=[]
    for mu in (0.1,0.2,0.3):
        worst=(0,None); vz_max=0
        for i in range(1,len(x)-1):
            q,n,d=geo[i]
            if d>RS+0.05: continue
            a=F/(mb+M_S)
            for _ in range(50):
                v2=2*a*s[i]
                alpha=d2th[i]*v2+dth[i]*a          # rad/s2 (theta opening +)
                tau=I_NUT*alpha                    # N m
                rq=(q-piv)*1e-3
                # force on nut = -Nc*n ; torque about pivot, opening sense = world -y rotation (sgn -1): use z-x cross
                arm=-(rq[0]*(-n[1])-rq[1]*(-n[0]))  # m, opening-positive moment per unit Nc
                Nc=max(0.0, tau/arm) if arm>1e-6 else 0.0
                a_new=(F-Nc*(-n[0]))/(mb+M_S)
                if abs(a_new-a)<1e-6*a: break
                a=a_new
            Nt=mb*a
            # cup surface velocity at q relative to the cord (cord moving +x at v, z fixed)
            v=math.sqrt(2*a*s[i]); w=dth[i]*v
            vq=np.array([w*rq[1], -w*rq[0]])  # opening rotation: top forward
            rel=vq-np.array([v,0.0]); tan=np.array([-n[1],n[0]]); rt=np.dot(rel,tan)*tan
            tz=rt[1]/max(np.linalg.norm(rt),1e-12)
            Fz=Nc*n[1]+mu*Nc*tz
            mreq=max(0.0,-Fz)/max(Nt,1e-9)
            if mreq>worst[0]: worst=(mreq,dict(x=round(x[i],3),deg=round(math.degrees(th[i]),2),Nc=round(Nc,1),Nt=round(Nt,1),nz=round(n[1],3),Fz=round(Fz,2),a_g=round(a/9.81)))
        out.append((mu, round(worst[0],4), worst[1]))
    res[gr]=out
    print(gr, out)
json.dump(res, open("docs/bolt/nock_chk/kick.json","w",newline="\n"), indent=1)
