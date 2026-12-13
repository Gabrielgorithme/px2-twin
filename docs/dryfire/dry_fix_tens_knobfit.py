"""DRY-FIX (Gabriel 12-13 11:50, card (a)): fit of the knob hardware under a wing 2.5 mm thicker (bottom face z 12.9 ->
10.4). The M6 washer (OD 12, 1.6) and nut (5.0, 11.55 across corners) move down with the bottom face; the countersunk
screw head stays in the knob (top z 22.5), so its tip sits at 22.5 - L. Volumes at every knob position of the slot
(F/b, C, C+2, L) and mirrored, against every other part of the CAD export pack (Load and Preload poses), by
TENS-ROOT2's sampling (docs/tens_root/clearance2.py; search window 3 mm: an empty list means nothing within 3 mm).

    python docs/dryfire/dry_fix_tens_knobfit.py   -> docs/dryfire/dry_fix_tens_knobfit.json
"""
import sys, json, numpy as np
from pathlib import Path
from shapely.geometry import Point
import shapely
ROOT=Path('.').resolve()
for p in ("docs/tens_root","docs/tens_opt","data/cad_exports/tools/cad10"): sys.path.insert(0,str(ROOT/p))
import clearance2 as C, root2, geom_occ as O
SKIP=("Tensioner-1","M6 Washer-1","M6 Washer-2","CableKnob-1","CableKnob-2","M6x16 Countersunk-1","M6x16 Countersunk-2","M6 Nut-1","M6 Nut-2")
def disc(K,r0,r1,z0,z1,h=0.25):
    a=Point(*K).buffer(r1).difference(Point(*K).buffer(r0)) if r0>0 else Point(*K).buffer(r1)
    x0,y0,x1,y1=a.bounds; X,Y=np.meshgrid(np.arange(x0,x1,h),np.arange(y0,y1,h),indexing="ij")
    ins=shapely.contains_xy(a,X.ravel(),Y.ravel())
    return np.vstack([np.column_stack([X.ravel()[ins],Y.ravel()[ins],np.full(ins.sum(),z)]) for z in np.arange(z0,z1+1e-9,0.25)])

knobs={"F/b":root2.KB,"C":root2.KC,"C+2":root2.K2,"L":root2.KL}
out={}
for zwb,lab in ((12.9,"today"),(10.4,"T2")):
    zw0=zwb-1.5; zn0=zw0-5.0
    for scr,tip in (("M6x16",22.5-16),("M6x18",22.5-18),("M6x20",22.5-20)):
        if lab=="today" and scr!="M6x16": continue
        P=[]
        for K in knobs.values():
            P.append(disc(K,3.2,6.0,zw0,zwb-0.05))      # washer OD12
            P.append(disc(K,0,5.77,zn0,zw0))            # nut, across corners 11.55
            if tip<zn0: P.append(disc(K,0,3.0,tip,zn0))  # screw tip below the nut
        P=np.vstack(P); P=np.vstack([P,P*np.array([1,-1,1])+np.array([0,2*O.Y_SYM,0])])
        d=C.dist_to_parts(P,skip=SKIP)
        key=f"{lab} {scr}"; out[key]=dict(list(d.items())[:5]); out[key]["engaged_mm"]=round(min(5.0,zw0-tip),2)
        print(key,"nut z",round(zn0,2),"-",round(zw0,2),"tip",tip,"engaged",out[key]["engaged_mm"],list(d.items())[:4],flush=True)
Path("docs/dryfire/dry_fix_tens_knobfit.json").write_text(json.dumps(out,indent=1)+"\n",encoding="utf-8",newline="\n")
