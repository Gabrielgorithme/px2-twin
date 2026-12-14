"""Closest 3D distance between the raised floor (top face + rounds) and the served string / cable,
at every twin sample of the shot, the cocking stroke and the dry fire. Part frame of LeftCam."""
import json, sys, numpy as np
from scipy.spatial import cKDTree
import os
floor = np.load(sys.argv[1])
# ZMIN (FE-1212 session 11): keep only floor points above the track floor plane z 0.6. Points at or below it
# (the flush top face, pocket edges) cannot touch a string that already rides on that plane.
if os.environ.get('ZMIN'): floor = floor[floor[:,2] > float(os.environ['ZMIN'])]
print('floor pts', len(floor), flush=True); tree = cKDTree(floor)
R_STR = 2.845/2   # primary served end, upper band (string_spec.json)
R_CAB = 2.522/2   # cable loop_cam served, upper band
def seg_pts(P, step=0.1):
    out=[]
    for a,b in zip(P[:-1],P[1:]):
        n=max(2,int(np.linalg.norm(b-a)/step)+1); out.append(a+(b-a)*np.linspace(0,1,n)[:,None])
    return np.vstack(out)
def to_part(P, pose):
    o=np.array(pose["origin_B"]); a=np.radians(pose["angle_deg"]); c,s=np.cos(a),np.sin(a)
    Q=np.asarray(P,float)-o; x=c*Q[:,0]+s*Q[:,1]; y=-s*Q[:,0]+c*Q[:,1]
    return np.c_[x,y,Q[:,2]]
res={}
for tag in ("shot","dry"):
    d=json.load(open(f"scratch/clr/tl_{tag}.json"))
    cam=[x for x in d["parts"] if x["id"]=="cam_left"][0]["geometry_ref"]
    zt_p, zt_s = cam["primary_track_z_B"], cam["secondary_track_z_B"]
    seat_z=min(s["shapes"]["string_primary_left"]["points_B"][0][2] for s in d["samples"] if "string_primary_left" in s["shapes"])
    best={}; nskip=0; perphase={}
    for i,s in enumerate(d["samples"]):
        pose=s["poses"].get("cam_left")
        if pose is None: nskip+=1; continue
        oz=pose["origin_B"][2]
        for name,R in (("string","string_primary_left"),("cable","cable_secondary_left")):
            sh=s["shapes"].get(R)
            if sh is None: continue
            P=np.array(sh["points_B"]); rad=R_STR if name=="string" else R_CAB
            variants=[("twin z",P)]
            if name=="string":
                Q=P.copy(); Q[:,2]=seat_z; variants.append(("z at seat",Q))
            for vn,PP in variants:
                X=to_part(seg_pts(PP),pose); X=X[np.hypot(X[:,0],X[:,1])<40.0]
                if not len(X): continue
                dd,ii=tree.query(X); k=int(dd.argmin()); gap=float(dd[k]-rad)
                key=(name,vn)
                if key not in best or gap<best[key][0]:
                    best[key]=(gap, i, s["u"], s["phase"], X[k].round(3).tolist(), floor[ii[k]].round(3).tolist(), float(dd[k]))
                pk=(name,vn,s["phase"]); perphase[pk]=min(perphase.get(pk,9e9),gap)
    # wrapped string / cable in the grooves (fixed in the part frame): whole groove polylines, conservative
    oz0=d["samples"][0]["poses"]["cam_left"]["origin_B"][2]
    for name,key,zp,rad,vn in (("string wrap","primary_local_xy",zt_p-oz0,R_STR,"groove pitch"),("string wrap","primary_local_xy",0.6+R_STR,R_STR,"on track floor"),
                               ("string wrap nominal","primary_local_xy",0.6+2.673/2,2.673/2,"on track floor"),("cable wrap","secondary_local_xy",zt_s-oz0,R_CAB,"groove pitch")):
        G=np.array(cam[key],float)
        X=seg_pts(np.c_[G,np.full(len(G),zp)],0.02); dd,ii=tree.query(X); k=int(dd.argmin())
        best[(name,vn)]=(float(dd[k]-rad),None,None,"static",X[k].round(3).tolist(),floor[ii[k]].round(3).tolist(),float(dd[k]))
    print(f"== {tag}: {len(d['samples'])} samples, {nskip} without a cam pose; seat z_B {seat_z}, track z_B p {zt_p} s {zt_s}")
    for k,v in sorted(best.items(), key=lambda kv: kv[1][0]):
        print(f"  {k[0]:12s} {k[1]:13s} gap {v[0]:7.3f} mm (centre {v[6]:.3f})  sample {v[1]} u {v[2]} {v[3]}  string/cable pt {v[4]}  floor pt {v[5]}")
    for k in sorted(perphase): print("   per phase", k, round(perphase[k],3))
    res[tag]={f"{a}|{b}":v for (a,b),v in best.items()}
json.dump(res, open(sys.argv[2], "w", newline=chr(10)), indent=1)
