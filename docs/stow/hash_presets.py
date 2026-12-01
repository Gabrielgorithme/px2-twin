"""sha256 of stow_kinematics outputs + checks on every preset: PYTHONPATH=. python docs/stow/hash_presets.py out.json"""
import json,hashlib,time,sys
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.stow_kinematics.sim import SIM as STOW_SIM
cad=load_snapshot()
res={}
for p in ['asbuilt_2026_11_30','asbuilt_2026_12_01','asbuilt_2026_12_01_gabriel_limits','cad_baseline','frozen_2026_11_29','frozen_cad_nut_z16','trigger_v3_candidate']:
    d=load_preset(p); t=time.time()
    df,_=DRAW_SIM.run(d,cad,{})
    t1=time.time()
    out,ch=STOW_SIM.run(d,cad,{'draw_force':df})
    js=out.model_dump_json()+json.dumps([c.model_dump() for c in ch],sort_keys=True,default=str)
    h=hashlib.sha256(js.encode()).hexdigest()
    res[p]={'sha':h,'brace_x':df.brace.x_B,'hook_r':cad.hook_pin_r_mm,'out':{k:v for k,v in out.model_dump().items() if k not in('samples','plate_local_with_bridge_C')},'checks':[(c.id,c.value,c.margin,c.status) for c in ch],'t_draw':t1-t,'t_stow':time.time()-t1, 'n':len(out.samples)}
    print(p,h[:16],df.brace.x_B,res[p]['checks'],round(t1-t,1),round(time.time()-t1,1),flush=True)
json.dump(res,open(sys.argv[1],'w'),indent=1,default=str)
