import gmsh, json, math
import numpy as np
from scipy.spatial import cKDTree
O=json.load(open("scratch/se/outlines.json"))
E=[e for e in json.load(open("docs/cad/SEAR-EDGE/layer_edges.json")) if e["kind"]=="concave"]
c0=math.cos(math.radians(2.7907889)); s0=math.sin(math.radians(2.7907889)); T=(-195.432737,5.249998,9.590099)
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
gmsh.model.occ.importShapes("docs/fe/inputs/Sear_2026-12-20.step"); gmsh.model.occ.synchronize()
lay={"2":("0.0","5.25"),"1":("10.5","5.25")}
rows=[]
for e in E:
    v=str(e["vol"]); ch=np.vstack(O[v][lay[v][0]]); ce=np.vstack(O[v][lay[v][1]])
    lo,hi=gmsh.model.getParametrizationBounds(1,e["curve"])
    P=np.array(gmsh.model.getValue(1,e["curve"],list(np.linspace(lo[0],hi[0],41)[2:-2]))).reshape(-1,3)
    x,y=P[:,0],P[:,1]; B=np.c_[-c0*x-s0*y+T[0], s0*x-c0*y+T[2]]
    dc,_=cKDTree(ch).query(B); dk,_=cKDTree(ce).query(B)
    on_centre = np.median(dk)<np.median(dc)   # the step edge lies on the centre outline (the centre wall), ledge = gap to the cheek outline
    led = dc if on_centre else dk
    rows.append(dict(half="+y" if v=="2" else "-y", B=[e["B"][0],e["B"][2]], L=e["L"], wall="centre" if on_centre else "cheek",
                     ledge_min=round(float(led.min()),3), ledge_med=round(float(np.median(led)),3), ledge_max=round(float(led.max()),3)))
gmsh.finalize()
json.dump(rows,open("docs/cad/SEAR-EDGE/ledges.json","w",newline="\n"),indent=1)
for r in rows: print(r)
