"""From the work done ahead (27 December). fe_stop_A.json: this case at density A, solved (key 7e03bc4f995fdcf2). fe_stop_sharp_foot.json: density B
of a first shape whose foot round was not made again. Density B of the final shape is in Winder's queue (key 8d7227aea9104b85): read it, never launch it twice.
Sear stop hit (408 N) and latched hold (600 N) with the 0.3 mm pads and the pocket wall at R4.05.
Loads, holds and mesh of docs/fe/sear_stop (stop.py, rounds.py) and docs/fe/sear_edge/latched.py, unchanged except that the
axle's bearing length follows the thicker cheek (2.05 instead of 1.75 mm). Same mesh size as the stored '408_B' run of today's sear.
    python docs/cad/SMALL-PARTS/sear_pad_fe.py stop|latched      Stresses simulated (CalculiX on Winder)."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT),str(HERE)]
from docs.fe.sear_stop import rounds as R
S=R.S; AX=S.AXLE; RW=4.05; FL=3.2
def pocket(gmsh,sg):
    """thicken the cheek to |y| 3.2 inside RW of the axle, open the centre layer to RW, R0.75 at the wall's foot; sg=-1 or +1 half"""
    occ=gmsh.model.occ; body=[d for d in gmsh.model.getEntities(3)]
    y0=-5.2 if sg<0 else 3.9      # 1.3 thick, so that the metal the new round needs at its foot is there (first try: 0.4, left a sharp notch)
    slab=[(3,occ.addCylinder(AX[0],y0,AX[1],0,1.3,0,RW))]
    sl,_=occ.intersect(body,slab,removeObject=False,removeTool=True)          # cheek outline, with its axle hole
    occ.translate(sl,0,(1.6 if sg<0 else -1.6),0)                             # to |y| 2.3 .. 3.6, the tool below cuts it back
    b,_=occ.fuse(body,sl)
    a=-FL if sg<0 else 0.0
    c=occ.addCylinder(AX[0],a-(0 if sg<0 else .0),AX[1],0,FL,0,RW); occ.synchronize()
    ed=[e for e in gmsh.model.getBoundary([(3,c)],combined=False,oriented=False,recursive=False)]
    foot=[]
    for f in ed:
        for e in gmsh.model.getBoundary([f],oriented=False):
            bb=gmsh.model.getBoundingBox(*e)
            if abs(bb[1]-sg*FL)<1e-3 and abs(bb[4]-sg*FL)<1e-3 and e[1] not in foot: foot.append(e[1])
    tool=occ.fillet([c],foot,[.75])
    b,_=occ.cut([d for d in b if d[0]==3],tool); occ.synchronize()
def geo_stop(gmsh):
    S.geo(gmsh,'rounds'); pocket(gmsh,-1)
def geo_latched(gmsh):
    import math
    from docs.fe.sear_1219 import geom as G0
    occ=gmsh.model.occ; vols=[d for d in occ.importShapes(str(ROOT/R.STEP[0])) if d[0]==3]
    c,s,T=math.cos(math.radians(G0.FIT_DEG)),math.sin(math.radians(G0.FIT_DEG)),G0.FIT_T
    occ.affineTransform(vols,[-c,-s,0.,T[0],0.,0.,-1.,T[1],s,-c,0.,T[2]]); occ.fuse(vols[:1],vols[1:]); occ.synchronize()
    pocket(gmsh,-1); pocket(gmsh,1)
def check():
    import gmsh
    for g in (geo_stop,geo_latched):
        gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1)
        g(gmsh); v=gmsh.model.getEntities(3); print(g.__name__,len(v),[round(gmsh.model.occ.getMass(3,t),3) for _,t in v],gmsh.model.getBoundingBox(-1,-1))
        if g is geo_stop: gmsh.write(str(HERE/'sear_minus_half_new.step'))
        gmsh.finalize()
def main(w):
    if w=='check': return check()
    ck=HERE/'fe_ckpt.json'
    if w=='stop':
        old=json.loads((ROOT/'docs/fe/sear_stop/rounds.json').read_text(encoding='utf-8'))['runs']
        at=[s['at_B'] for s in old['408_A']['spots'].values() if s['vm_MPa']>=.6*S.LIM['408']]
        L,c=S.case('408','B','rounds',at)
        c['name']='smallparts_sear_stop_408_B'; c['geometry']={'py':'sear_pad_fe:geo_stop','args':{},'cache_tag':f'searpad2_{RW}_{FL}_{R.STEP[1][:12]}'}
        for ld in c['loads']:
            t=json.dumps(ld)
            if 'box' in t and str(round(AX[0]-1.5,3))[:6] in t: print('axle load',t[:300])
        ax=c['loads'][2]; j=json.dumps(ax); assert '-3.45' in j; c['loads'][2]=json.loads(j.replace('-3.45','-3.15'))
        r=S.fe.checkpoint_solve(ck,'stop_408_B2',c,where='winder',timeout_s=3600.); p=S.post(r,mask=True)
        o=old['408_B']['spots']; out={k:{'today':o[k]['vm_MPa'],'new':v['vm_MPa'],'at_B':v['at_B'],'u_408_new':round(v['vm_MPa']/S.LIM['408'],3),'u_408_today':round(o[k]['vm_MPa']/S.LIM['408'],3)} for k,v in p['spots'].items()}
        out={'key':p['key'],'n_nodes':p['n_nodes'],'today_key':old['408_B']['key'],'spots':out,'local_peaks':p['local_peaks'],'bore_share':p['bore_share_selected'],'warnings':p['warnings']}
    else:
        from docs.fe.sear_edge import latched as E
        old=json.loads((ROOT/'docs/fe/sear_edge/latched.json').read_text(encoding='utf-8')); pk=[s['at_B'] for s in old['stages']['A']['spots']]
        c=E.case('B',pk); c['name']='smallparts_sear_latched_600_B'; c['geometry']={'py':'sear_pad_fe:geo_latched','args':{},'cache_tag':f'searpad2L_{RW}_{FL}_{R.STEP[1][:12]}'}
        print(json.dumps(c['loads'])[:1500])
        r=S.fe.checkpoint_solve(ck,'latched_600_B',c,where='winder',timeout_s=5400.); p=E.post(r)
        out={'key':p['key'],'n_nodes':p['n_nodes'],'peak':p['peak_vm_MPa'],'peak_at':p['peak_at'],'today_peak_before_rounds':old['stages']['B']['peak_vm_MPa'],
             'spots':[{'region':a['region'],'today_before_rounds':a['vm_MPa'],'new':b['vm_MPa'],'at_B':b['at_B']} for a,b in zip(old['stages']['B']['spots'],p['spots'])],'local_peaks':p['local_peaks'],'warnings':p['warnings']}
    (HERE/f'fe_{w}.json').write_text(json.dumps(out,indent=1,default=str),newline='\n'); print(json.dumps(out,indent=1,default=str)[:5000])
if __name__=='__main__': main(sys.argv[1])
