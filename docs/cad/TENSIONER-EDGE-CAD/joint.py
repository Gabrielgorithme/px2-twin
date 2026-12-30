"""The chosen shape with its real joint (screw, washer, knob in contact) as TENSIONER-CHAMFER judged it, block's sides held; then submodels at two densities. joint.py <name> <step> <Ts> [Ts ...]"""
import sys, os, json, numpy as np
from pathlib import Path
REPO=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(REPO))
from docs.dryfire.parts import chamfer as C
from tools import fe
HERE=str(REPO/'scratch/tensioner_edge')+'/'; os.makedirs(HERE,exist_ok=True); T,DS,DR,TU,G=C.T,C.DS,C.DR,C.TU,C.G
SUB=dict(rear_top=([-219.2,12.86,22.0],[-224.3,6.0,-213.0,19.0]),low_edge=([-219.5,11.8,17.4],[-224.3,6.0,-213.0,19.0]),root_rear=C.SUB['root_rear'],front=C.SUB['front'],middle=C.SUB['old_pocket'])
def run(name,step,Ts):
    shape=dict(C.NOW,step=step); s=C.sha(shape); out=f'{HERE}joint_{name}_{int(Ts)}.json'; kw=dict(C.LIGHT,Ts=Ts)
    with TU.part(TU.HOLE): c=DR.case(f'TENSEDGE_{name}_{int(Ts)}',**kw)
    c['geometry']={'py':'docs.dryfire.parts.chamfer:whole_build','cache_tag':'c1','args':dict(c['geometry']['args'],shape=shape,sha_new=s)}
    c['refine']+=[dict(at=a,r=2.0,h=0.4) for a,_ in SUB.values()]; c['refine']=[dict(b,h=max(b['h'],1.1)) for b in c['refine']]; c['h']=3.0
    r=fe.solve(c,where='winder',timeout_s=7200,quiet=True); t,g=T.sc.increments(r)[-1]; X,vm=g['nodes'],g['vm']; nb=np.isin(np.arange(len(X)),np.unique(g['tets'][g['body']==0]))
    row=dict(name=name,Ts=Ts,key=r['key'],fraction=t,equilibrium=r['reaction_audit'].get('equilibrium_error_pct'),n=r['n_nodes'],solve_s=r['solve_s'],warnings=r['warnings'],spots={k:T.top(X,vm,nb&(np.linalg.norm(X-a,axis=1)<2.5),1)[0] for k,(a,_) in SUB.items()},joint=T.top(X,vm,nb&(np.linalg.norm(X[:,:2]-C.S,axis=1)<=13),2,2.0),sub={})
    print(json.dumps(row,default=float),flush=True)
    for k,(at,box) in SUB.items():
        with C.new_wing(shape): planes=DS.cuts(box)
        fix=[fe.fix(fe.plane(a,v),'y') if abs(v-G.Y_SYM)<1e-9 else fe.fix_field(fe.plane(a,v),r['key']) for a,v in planes]; row['sub'][k]={}
        for h in (0.25,0.12):
            q=fe.solve(dict(name=f'TENSEDGE_sub_{name}_{int(Ts)}_{k}_{int(h*100)}',material=T.case('x',**DR.BASE)['material'][0],fix=fix,loads=[],h=1.2,refine=[dict(at=at,r=1.5,h=h)],curvature=0,peak_in={'ball':[*at,2.5]},converge=False,second_order_linear=1,high_order_optimize=0,
                geometry={'py':'docs.dryfire.parts.chamfer:sub_build','cache_tag':'c1','args':{'box':box,'shape':shape,'sha':s}}),where='winder',timeout_s=1800,quiet=True)
            f=np.load(DS.CACHE/q['key']/'fields.npz'); row['sub'][k][str(h)]=[*T.top(f['nodes'],f['vm'],np.linalg.norm(f['nodes']-at,axis=1)<2.0,1)[0],q['n_nodes']]
        print(name,Ts,k,row['sub'][k],flush=True)
    json.dump(row,open(out,'w',newline='\n'),default=float,indent=1)
if __name__=='__main__':
    for x in sys.argv[3:]: run(sys.argv[1],sys.argv[2],float(x))
