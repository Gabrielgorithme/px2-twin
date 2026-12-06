"""MID-BR: how much of the MidPocket the as-drawn carriage head leaves unswept, per |y| layer (option b room).

    python docs/carriage/MID-BR/pocket_fill.py      # prints the swept and free pocket area per |y|

Sweep: inputs/PlateSliderV3_CAD-CARW.STL sections, CAD stow poses, + 0.3 mm. Labels: CAD geometry, CAD kinematics.
"""
import sys, math; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path[:0]=[str(H), str(H.parent/"CAR-W"), str(H.parents[2])]
import numpy as np, geom, car_w_study as S
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
geo,plate,cx=geom.load_all()
poses=S.stow_poses(cx)
sec=geom.front_section(geo,5.0,-60)
hull=Polygon(sec.exterior)
# MidPocket = top cut-out: region under z 23 between x -12 and 4 not in the hull
pocket=box(-12,5,4,23.0).difference(hull).buffer(0)
pk=[g for g in getattr(pocket,"geoms",[pocket]) if g.bounds[3]>22.9]
pocket=max(pk,key=lambda g:g.area)
print("MidPocket (open top) area",round(pocket.area,2),[round(v,2) for v in pocket.bounds])
res={}
for y in (3.6,3.95,4.5,5.0,5.5,5.85,6.3,6.6,7.0,7.45):
    pc=geom.plate_section_C(plate,y)
    if pc.is_empty: res[y]=None; print("y",y,"plate empty"); continue
    sw=unary_union([S.c_to_b(pc,q[0],q[1],q[2]) for q in poses]).buffer(0).buffer(0.3)
    free=pocket.difference(sw)
    print("y",y,"pocket swept",round(pocket.intersection(sw).area,2),"free",round(free.area,2),"free pieces",[ (round(g.area,2),[round(v,1) for v in g.bounds]) for g in getattr(free,'geoms',[free]) if g.area>0.2])
