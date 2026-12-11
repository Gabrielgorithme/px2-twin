"""NOCK-CHK: release dynamics in x-z. Nut (rigid, I about its pivot, latch_contact polygon), cord (served cord as a
point of radius RS, small lumped mass), bolt (mass, x only, tab face pushes the cord). Penalty contact cord-nut,
Coulomb friction (regularised) cord-tab and cord-nut. Constant string force F forward (ratios scale with F).
Hand-built estimate for the study, not a twin sim."""
import math, json, sys, numpy as np
from px2_twin.twin.build import run_build
r = run_build("p2_sized")
lc = r.sims["latch_contact"]; lc = lc if isinstance(lc, dict) else lc.model_dump()
P = np.array(lc["nut_poly_rel_B"])*1e-3; piv = np.array(lc["nut_pivot_B"])*1e-3
A = P; B = np.roll(P,-1,axis=0); AB = B-A; L2 = np.maximum((AB**2).sum(1),1e-18)
F = float(lc["F_string_N"]); I_NUT = 1.94e-7; M_S = 0.5e-3
RS = float(sys.argv[1]) if len(sys.argv)>1 else 1.5e-3
K = float(sys.argv[2]) if len(sys.argv)>2 else 2e7; C = 2.0      # contact stiffness N/m, damping N s/m
ZCAM = 25.51e-3; KZ = 2*171.0/0.140   # string vertical restoring (2T/L), N/m
fr=[f for f in lc["frames"] if f["phase"]=="fire"]
c0 = np.array(fr[0]["string_B"])*1e-3; th0 = math.radians(fr[0]["nut_deg"])
def nearest(th, c):
    t=-th; R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
    a=A@R.T+piv; ab=AB@R.T
    tt=np.clip(((c-a)*ab).sum(1)/L2,0,1); q=a+ab*tt[:,None]; d=np.sqrt(((c-q)**2).sum(1)); i=int(d.argmin())
    return d[i], q[i]
def run(mb, mu, gap=0.0, rs=RS):
    xc, zc = c0[0], c0[1]; vx = 0.0; vz = 0.0; th = th0; w = 0.0; xb = xc + gap  # tab face position (relative)
    vb = 0.0; t = 0.0; dt = 2e-8; zmin = zc; out=None; free_steps=0
    while t < 3e-3:
        d, q = nearest(th, np.array([xc, zc]))
        pen = rs - d
        n = (np.array([xc,zc])-q)/max(d,1e-12)
        Nc = 0.0; ft = np.zeros(2)
        rq = q - piv
        vq = np.array([w*rq[1], -w*rq[0]])          # opening rotation (top forward)
        if pen > 0:
            vrel = np.array([vx,vz]) - vq; vn = vrel@n
            Nc = max(0.0, K*pen - C*vn)
            tvec = np.array([-n[1], n[0]]); vt = vrel@tvec
            ft = -mu*Nc*math.tanh(vt/1e-3)*tvec      # on cord
            free_steps = 0
        else:
            free_steps += 1
        fc = Nc*n + ft                                 # on cord from nut
        # tab contact: cord x tied to the bolt while touching
        touching = xc >= xb - 1e-9 or gap == 0.0
        tau = rq[0]*(-fc[1]) - rq[1]*(-fc[0])          # world CCW torque on nut
        w += (-tau / I_NUT) * dt                       # theta opening = -world angle
        th += w*dt
        if th < th0: th, w = th0, max(w,0.0)
        if touching:
            # bolt+cord move together in x; Nt from cord balance
            ax = (F + fc[0]) / (mb + M_S); Nt = mb*ax
            if Nt < 0: Nt = 0.0; ax = (F + fc[0]) / M_S
            vx += ax*dt; xc += vx*dt; xb = xc; vb = vx
            ftab = -mu*Nt*math.tanh(vz/1e-3)
        else:
            vx += (F + fc[0])/M_S*dt; xc += vx*dt; ftab = 0.0
        fz = fc[1] + ftab - KZ*(zc - ZCAM)
        vz += fz/M_S*dt; zc += vz*dt
        zmin = min(zmin, zc)
        t += dt
        if free_steps > 200 and d > rs + 0.3e-3:
            out = dict(t_ms=round(t*1e3,4), travel_mm=round((xc-c0[0])*1e3,3), nut_deg=round(math.degrees(th),2),
                       z_release_mm=round(zc*1e3,3), z_min_mm=round(zmin*1e3,3), drop_mm=round((c0[1]-zmin)*1e3,3),
                       vz_mps=round(vz,3), v_mps=round(vx,2))
            break
    return out
res={}
for gr,mb in ((154,9.979e-3),(250,16.20e-3),(400,25.92e-3)):
    for mu in (0.1,0.2,0.3):
        o=run(mb,mu); res[f"{gr}_{mu}"]=o; print(gr,mu,o, flush=True)
json.dump(res, open(f"docs/bolt/nock_chk/release_rs{int(round(RS*1e6))}um_k{int(K/1e6)}.json","w",newline="\n"), indent=1)
