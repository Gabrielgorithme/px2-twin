"""render: view.py out.png view[,view..] [swapdir]   scene in frame B; STLs in swapdir replace nodes by name"""
import sys,pickle,numpy as np,pyvista as pv
from pathlib import Path
M=pickle.load(open("scratch/rear/m/scene.pkl","rb"))
WOOD=("HandleWood","HandleCheek"); BLACK=("M2.5","M3","M4","M5","M6","LoadCable"); STEEL=("HandlePin","Dowel")
COL={"HandleBowPiece":"#d9443a","HandleBone":"#3f78d6","HandleWoodInlay":"#c98a4b","HandleSeal":"#222222","HandleLink":"#9a6fd0","HandleLeft":"#e0a030","HandleRight":"#e0a030","HandleMiddle":"#3aa055","HandleKey":"#d97aa5","SliderBody_MidPlate2":"#7fd6d6"}
def color(n,code):
    if code:
        for k,c in COL.items():
            if n.startswith(k): return c
    if n.startswith("HandleSeal"): return "#1d1f22"
    if n.startswith(WOOD): return "#8a5a36"
    if n.startswith(BLACK): return "#2b2e33"
    if n.startswith(STEEL): return "#b9b3a8"
    return "#bcc3cd"
EDGE={}                                                              # finer parts: the lines still come from the plain mesh
# name: (camera pos, focal, up, angle)
V={"his":((-420,110,-70),(-312,12,3),(0,0,1),22),
   "his2":((-430,95,35),(-318,8,2),(0,0,1),24),
   "mark4":((-470,70,75),(-322,10,8),(0,0,1),22),
   "behind":((-560,0,0),(-318,0,0),(0,0,1),22),
   "side":((-310,330,-8),(-310,0,-8),(0,0,1),22),
   "below":((-390,90,-150),(-312,8,0),(0,0,1),22),
   "seam":((-345,120,-45),(-300,14,0),(0,0,1),22),
   "close":((-372,128,-62),(-303,15,-2),(0,0,1),22),
   "full":((-520,260,60),(-290,0,-40),(0,0,1),30)}
def load(swap=None):
    o={n:pv.PolyData.from_regular_faces(v,f) for n,(v,f) in M.items()}
    t=Path("scratch/rear/m/MidPlate2.stl")
    if t.exists():
        for i,s in ((1,1),(2,-1)):
            k=pv.read(t); 
            if s<0: k=k.reflect((0,1,0),point=(0,0,0)).flip_faces() if hasattr(k,'flip_faces') else k.reflect((0,1,0))
            o[f"SliderBody_MidPlate2#{i}"]=k
    if swap:
        for f in Path(swap).glob("*.stl"):
            o[f.stem+"#1"]=pv.read(f)
    return o
def fine(o,kinds=("now","new")):
    """near-exact triangles with the surface's own normals (fine.py) for the handle's parts where they exist"""
    o=dict(o); EDGE.clear()
    for w in kinds:
        for q in Path(f"scratch/rear/pic_{w}").glob("*.npz"):
            k=q.stem+"#1"
            if k in o:
                z=np.load(q); EDGE[k]=o[k]; o[k]=pv.PolyData.from_regular_faces(z["X"],z["T"]); o[k].point_data.active_normals=z["N"].astype(np.float32)
    return o
def scene(p,o,code=False,T=None,hide=()):
    for n,m in o.items():
        if n.startswith(tuple(hide)) and hide: continue
        if T and n in T: m=m.transform(T[n],inplace=False)
        p.add_mesh(m,color=color(n,code),smooth_shading=True,**({} if n in EDGE and m.n_cells!=EDGE[n].n_cells else {"split_sharp_edges":True,"feature_angle":25}),specular=.3,specular_power=20)
        if n.startswith("Handle") or n.startswith(("Riser","SliderBody")):
            e=EDGE.get(n,m)
            if T and n in T and n in EDGE: e=e.transform(T[n],inplace=False)
            e=e.clean().extract_feature_edges(25,boundary_edges=False,manifold_edges=False,non_manifold_edges=False)
            if e.n_points: p.add_mesh(e,color="#1f2227",line_width=1.3)
def shot(o,v,code=False,size=(900,800),T=None,hide=()):
    p=pv.Plotter(off_screen=True,window_size=size); p.set_background("#e9ebef")
    scene(p,o,code,T,hide); c=V[v] if isinstance(v,str) else v
    p.camera_position=[c[0],c[1],c[2]]; p.camera.view_angle=c[3]; p.enable_anti_aliasing("ssaa")
    im=p.screenshot(return_img=True); p.close(); return im
if __name__=="__main__":
    from PIL import Image
    a=[q for q in sys.argv[1:] if q!="code"]; code="code" in sys.argv
    o=load(a[2] if len(a)>2 else None); ims=[shot(o,v,code) for v in a[1].split(",")]
    k=2 if len(ims)>1 else 1; r=-(-len(ims)//k); W,H=900,800
    c=Image.new("RGB",(k*W,r*H))
    for i,m in enumerate(ims): c.paste(Image.fromarray(m),((i%k)*W,(i//k)*H))
    c.save(a[0])
