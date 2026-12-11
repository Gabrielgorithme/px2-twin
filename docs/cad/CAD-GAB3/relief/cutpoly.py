import math, numpy as np, json
import os
XEND = float(os.environ.get("XEND", "-303.0"))
cc = np.array([-247.8603, 11.6731]); R = 3.5155 + 0.3
dS = np.array([0.6820, 0.73135]); dS /= np.linalg.norm(dS); nS = np.array([-dS[1], dS[0]])
dT = np.array([0.9744, -0.2249]); dT /= np.linalg.norm(dT); nT = np.array([-dT[1], dT[0]])
T1 = cc + R*nS; T2 = cc + R*nT
Pb = T1 + dS*((XEND - T1[0])/dS[0])
E = T2 + dT*((-240.5 - T2[0])/dT[0])
IN = 1.5; Ri = 3.5155 - IN
T1i = cc + Ri*nS; T2i = cc + Ri*nT
Pbi = T1i + dS*((XEND - T1i[0])/dS[0]); Ei = T2i + dT*((-240.5 - T2i[0])/dT[0])
Q1 = Ei; Qb = Pbi
def arcpts(n=24, RR=None):
    RR = R if RR is None else RR
    a1 = math.atan2(*(T1-cc)[::-1]); a2 = math.atan2(*(T2-cc)[::-1])
    return [cc + RR*np.array([math.cos(a), math.sin(a)]) for a in np.linspace(a1, a2, n)]
LOOP = dict(Pb=Pb, T1=T1, T2=T2, E=E, Ei=Ei, T2i=T2i, T1i=T1i, Pbi=Pbi, cc=cc, R=R, Ri=Ri)
POLY = [Pb] + arcpts() + [E, Ei] + arcpts(RR=Ri)[::-1] + [Pbi]
if __name__ == '__main__':
    for k, v in LOOP.items(): print(k, np.round(v, 4))
SA = float(os.environ.get("SA", "30.0"))
base0 = T1 - nS*0.3
PA_o = T1 - dS*SA; PA_i = T1i - dS*SA
ZA = [PA_o] + arcpts() + [E, Ei] + arcpts(RR=Ri)[::-1] + [PA_i]
ZB = [Pb, PA_o + dS*0.0, PA_i, Pbi]
