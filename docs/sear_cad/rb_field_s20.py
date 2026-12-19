"""SEAR-CAD session 20: local maxima of the read-back FE field (fields.npz of a tools/fe cache entry) at the places
that governed before: the face's foot (R1.5 now), the outer junction, the old step behind the lug, the nose-dowel hole
edge on the layer joint, the bore; each also with the layer joint excluded (|y - 3.5| > 0.15 mm: a sharp re-entrant
layer step is singular, its value grows with the mesh).
    python docs/sear_cad/rb_field_s20.py <fe_cache_dir> <out.json>
Labels: simulated (CalculiX C3D10 field)."""
import sys, json
import numpy as np
sys.path.insert(0, "docs/sear_cad"); sys.path.insert(0, ".")
import tooth3d_s10 as T
f = np.load(sys.argv[1] + "/fields.npz", allow_pickle=True)
X, vm = f["nodes"], f["vm"]
PS = np.array(T.PS)
def zmax(c, r, off_joint=False):
    m = np.hypot(X[:, 0] - c[0], X[:, 2] - c[1]) < r
    if off_joint:
        m &= np.abs(X[:, 1] - 3.5) > 0.15
    i = np.argmax(np.where(m, vm, -1)); return [round(float(vm[i]), 1), np.round(X[i], 3).tolist()]
P = {"face foot R1.5 (1.0 mm of B(-196.2,15.1))": ((-196.2, 15.1), 1.0),
     "outer junction (1.0 mm of B(-195.5,19.5))": ((-195.5, 19.5), 1.0),
     "old step behind the lug (1.2 mm of B(-193.6,18.8))": ((-193.6, 18.8), 1.2),
     "nose-dowel hole edge (0.6 mm of B(-193.43,14.43))": ((-193.43, 14.43), 0.6),
     "bore (1.6 mm of the pivot)": (tuple(PS), 1.6)}
out = {"_labels": "simulated (CalculiX C3D10 field); [vM MPa, node (x, y, z) B mm]"}
for k, (c, r) in P.items():
    out[k] = {"all": zmax(c, r), "off_joint": zmax(c, r, True)}
    print(k, out[k])
open(sys.argv[2], "w", newline="\n").write(json.dumps(out, indent=1) + "\n")
