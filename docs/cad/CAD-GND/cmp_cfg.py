import json, numpy as np
L = json.load(open("before_Load.json"))["components"]; P = json.load(open("before_Preload.json"))["components"]
def M(t):
    R = np.array(t[:9]).reshape(3,3); T = np.array(t[9:12]); return R, T
for k in sorted(L):
    if "/" in k and not k.startswith(("A. Slider-1/SliderBody","A. Handles-1/Handle","A. Riser-1/Riser","A. Arm-1/PlateArm")): continue
    a, b = L[k], P.get(k)
    if b is None: continue
    Ra, Ta = M(a["T"]); Rb, Tb = M(b["T"])
    print(f"{k:45s} L supp{a['supp']} T={np.round(Ta*1000,3)}  P supp{b['supp']} T={np.round(Tb*1000,3)}  dR={np.abs(Ra-Rb).max():.2e}")
