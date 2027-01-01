import json,sys,numpy as np,trimesh
sys.path.insert(0,".")
from tools.fe.twin import part_mesh
S="px2_2027-01-01"
ALL=[p for p in json.load(open(f"data/meshes/{S}/parts.json",encoding="utf-8"))["parts"]]
def near(lo,hi):
    o=[]
    for p in ALL:
        a,b=np.array(p["bbox_B"])
        if (a<hi).all() and (b>lo).all(): o.append(p["node"])
    return o
if __name__=="__main__":
    print(near(np.array([-325,-45,-15]),np.array([-285,45,40])))
