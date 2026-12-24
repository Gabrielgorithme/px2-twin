"""CLOSER-CLEAR-CAD: pinch and latch margin of the candidate flanges and of the moved pin hole (first scan; output in compare.txt).
    python docs/cad/CLOSER-CLEAR-CAD/compare.py     (from the repo root, 9 min)"""
import sys,json,math; sys.path.insert(0,'.')
from concurrent.futures import ProcessPoolExecutor
from shapely import affinity
from shapely.geometry import Point, box
from px2_twin.sims.latch_contact import latch_margin as L
from px2_twin.twin.build import build_design, load_definition
from px2_twin.core.cad_import import load_snapshot
R0=None
def shapes(b0):
    disc=Point(0,0).buffer(3.0,quad_segs=90)
    o={'drawn':(b0,0),'down.40':(b0.buffer(-.40),0),'down.45':(b0.buffer(-.45),0),'down.50':(b0.buffer(-.5),0),'fwd.45':(b0,.45),'fwd.50':(b0,.5),'disc':(disc,0)}
    for h in (2.4,2.5,2.55,2.6,2.65,2.7,2.75,2.8):
        o[f'rear{h}']=(b0.intersection(box(-h,-9,9,9)),0)
        o[f'sym{h}']=(disc.intersection(box(-h,-9,h,9)),0)
    return o
def run(k):
    ds=build_design(load_definition("p2_sized")); c=L.drawn_closer(ds); b,f=shapes(c['bush_C'])[k]
    c={**c,'pin_C':(c['pin_C'][0]+f,c['pin_C'][1]),'bush_C':b}
    p=L.pinch(ds,c); m=L.turn_back_margin(ds,load_snapshot(),lambda cfg:L.put_drawn_closer(cfg,c))
    print(k,p,m,flush=True)
if __name__=='__main__':
    ds=None
    from shapely.geometry import Point as P
    ks=list(shapes(P(0,0).buffer(3)))
    with ProcessPoolExecutor(4) as ex: list(ex.map(run,ks))
