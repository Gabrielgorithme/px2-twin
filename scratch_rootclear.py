import numpy as np, math
C=np.array([12.5805,8.5594]); THR=np.array([11.7643,-3.4129])
T1=np.array([16.2523,6.9726]); T2=np.array([8.7273,7.4856])
def dseg(p,a,b):
    ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-(a+t*ab))
def clear(theta, rho):
    u=np.array([math.cos(math.radians(theta)),math.sin(math.radians(theta))])
    worst=9
    for dl in np.linspace(0,rho,25):
        z=0.3+rho-math.sqrt(max(rho**2-(rho-dl)**2,0))
        p=C+(4.0+dl)*u
        # cord: legs (segments T->throat) and the eye wrap arc (cord centre on R4.0, -23.4..195.5)
        h=min(dseg(p,T1,THR),dseg(p,T2,THR))
        a=math.degrees(math.atan2(*(p-C)[::-1]))%360
        inwrap = (a>=336.6) or (a<=195.5)
        if inwrap: h=min(h, abs(np.linalg.norm(p-C)-4.0))
        worst=min(worst, math.hypot(h, 2.1-z)-1.5)
    return worst
for th in range(180,275,5):
    row=[]
    for rho in (0.25,0.5,0.75,1.0,1.5):
        row.append(f"{rho}:{clear(th,rho):+.2f}")
    print(th, ' '.join(row))
