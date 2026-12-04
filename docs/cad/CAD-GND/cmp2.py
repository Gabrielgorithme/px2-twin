import json, sys, numpy as np
L = json.load(open("before_Load.json"))["components"]; P = json.load(open("before_Preload.json"))["components"]
pre = sys.argv[1]
for k in sorted(L):
    if not k.startswith(pre): continue
    a, b = L[k], P.get(k)
    if b is None: print(k, "missing in P"); continue
    Ta = np.array(a["T"][9:12])*1000; Tb = np.array(b["T"][9:12])*1000
    dR = np.abs(np.array(a["T"][:9])-np.array(b["T"][:9])).max()
    print(f"{k:50s} L{a['supp']} {np.round(Ta,3)}  P{b['supp']} {np.round(Tb,3)} d={np.round(Tb-Ta,3)} dR={dR:.1e}")
