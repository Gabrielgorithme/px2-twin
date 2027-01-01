import sys,json,numpy as np,pickle
import build123d as b
P=json.load(open("data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json",encoding="utf-8"))["load_B"]["places"]
M=pickle.load(open("scratch/rear/m/scene.pkl","rb"))
for n in sys.argv[1:]:
    s=b.import_step(f"scratch/rear/step/{n}.step")
    t=P[n+"-1"]; R=np.array(t[:9]).reshape(3,3).T; o=np.array(t[9:12])*1e3
    v=np.array([list(k.to_tuple()) if hasattr(k,'to_tuple') else [k.X,k.Y,k.Z] for k in s.vertices()])@R.T+o
    V=M[n+"#1"][0]
    from scipy.spatial import cKDTree
    d=cKDTree(V).query(v)[0]
    print(n,"vertices off mesh: max",d.max().round(3),"p95",np.percentile(d,95).round(3),flush=True)
