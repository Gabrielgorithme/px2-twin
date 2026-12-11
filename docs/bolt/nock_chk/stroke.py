import math, json, numpy as np
from px2_twin.twin.build import run_build
r = run_build("p2_sized")
sd = r.sims["shot_dynamics"]; sd = sd if isinstance(sd, dict) else sd.model_dump()
tl = sd["timeline"]; ZC = 25.51
rows=[]
for s in tl:
    nx = s["nock_B"][0]; tx, ty = s["primary_tangent_xy_B"]
    # nock leave point ~ (nx, kink) ; plan half length to tangent point
    L = math.hypot(tx-nx, ty-0.0); ux = (tx-nx)/L
    Tp = s["Tp_N"]; N = 2*Tp*max(ux,0)
    rows.append(dict(t_ms=s["time_s"]*1e3, x=nx, contact=s["contact"], Tp=Tp, ux=ux, L=L, N=N,
                     hold01=0.1*ux*L, hold02=0.2*ux*L, hold03=0.3*ux*L))
json.dump(rows, open("docs/bolt/nock_chk/stroke.json","w",newline="\n"), indent=0)
brace_x = min(r_["x"] for r_ in rows)
print("t_ms  x  contact Tp ux L N hold(0.1/0.2/0.3) mm")
pick = [0,2,4,8,12,16,20,24,28,32,36,40,44,48,52,56,60,64,68,72,76,80,84]
for i,r_ in enumerate(rows):
    if i in pick or (i>0 and rows[i-1]["contact"] and not r_["contact"]):
        print("%.2f %.2f %s %.1f %.3f %.1f %.1f %.2f %.2f %.2f" % (r_["t_ms"], r_["x"], r_["contact"], r_["Tp"], r_["ux"], r_["L"], r_["N"], r_["hold01"], r_["hold02"], r_["hold03"]))
print("Nmax", max(r_["N"] for r_ in rows if r_["contact"]))
