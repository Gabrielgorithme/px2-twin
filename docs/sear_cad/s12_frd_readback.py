"""SEAR-CAD session 3 (python docs/sear_cad/s12_frd_readback.py -> pivot3d.json runs[..._frd0351]): S12 from the finished Winder result of fe key b008f0d247b0b695 (03:51), read straight from its
.frd (nodes, elements with their material number, last-increment stress), masks as docs/sear_cad/pivot3d.py post()."""
import json, sys
import numpy as np
sys.path.insert(0, ".")
from tools.fe import ccx
F = "C:/PX2work/fe_cache/b008f0d247b0b695/searcad_pivot3d_todayboss_half_h240_p120_y55.frd"
PS = (-195.4327, 9.5901)
FACE = 5.40
lines = open(F, "rb").read().split(b"\n")
X = {}; mat = {}; i = 0
while not lines[i].startswith(b"    2C"): i += 1
i += 1
while lines[i].startswith(b" -1"):
    s = lines[i]; X[int(s[3:13])] = (float(s[13:25]), float(s[25:37]), float(s[37:49])); i += 1
while not lines[i].startswith(b"    3C"): i += 1
i += 1
elm_mat = []
while lines[i].startswith(b" -1"):
    m = int(lines[i].split()[4]); i += 1
    ids = []
    while i < len(lines) and lines[i].startswith(b" -2"):
        ids += [int(v) for v in lines[i].split()[1:]]; i += 1
    elm_mat.append((m, ids))
n = max(X) 
XY = np.full((n, 3), np.nan)
for k, v in X.items(): XY[k - 1] = v
nb = np.full(n, -1)
for m, ids in elm_mat:
    nb[np.array(ids) - 1] = m - 1
fr = ccx.read_frd(__import__("pathlib").Path(F), n)
S = fr["STRESS"]; vm = ccx.von_mises(S)
print("materials", sorted(set(m for m, _ in elm_mat)), "nodes", len(X), "elements", len(elm_mat))
rr = np.hypot(XY[:, 0] - PS[0], XY[:, 2] - PS[1]); ay = np.abs(XY[:, 1])
ring = (nb == 0) & (rr <= 1.65) & (rr >= 1.49)
def mx(msk):
    if not msk.any(): return None
    j = int(np.nanargmax(np.where(msk, vm, -1.0))); s = S[j]
    T = np.array([[s[0], s[3], s[5]], [s[3], s[1], s[4]], [s[5], s[4], s[2]]])
    return {"vm_MPa": round(float(vm[j]), 1), "at_B": [round(float(v), 3) for v in XY[j]], "p1_MPa": round(float(np.linalg.eigvalsh(T)[-1]), 1)}
out = {"source": "fe key b008f0d247b0b695 .frd (Winder, 03:51), standalone read-back, session 3", "n_nodes": len(X),
       "S12_face_mask": mx(ring & (ay >= 3.70) & (ay <= FACE - 0.2)), "S12_cheek_interior": mx(ring & (ay >= 3.70) & (ay <= 5.05)),
       "S12_cheek_interior_0p4": mx(ring & (ay >= 3.70) & (ay <= 4.85)), "S12_centre_interior": mx(ring & (ay <= 3.30)),
       "bore_cheek_face_edges": mx(ring & (((ay > 3.505) & (ay < 3.70)) | (ay > 5.05))),
       "ring_vm_max_by_y": {f"{y0:.1f}": round(float(vm[ring & (ay >= y0) & (ay < y0 + 0.1)].max()), 1)
                            for y0 in np.arange(3.0, 5.45, 0.1) if (ring & (ay >= y0) & (ay < y0 + 0.1)).any()},
       "sear_max": mx(nb == 0), "pin_max_mid": mx((nb == 1) & (ay <= 5.0))}
reac = ccx.read_reactions(__import__("pathlib").Path(F.replace(".frd", ".dat")))
out["reactions_raw"] = {k: [round(float(x), 2) for x in v] for k, v in reac.items()}
print(json.dumps(out, indent=1))
P = "docs/sear_cad/pivot3d.json"
res = json.loads(open(P, encoding="utf-8").read())
res.setdefault("runs", {})["todayboss_half_h240_p120_y55_frd0351"] = {
    **out, "face_y": FACE, "loads": "v -1.00 latch set (1319 N pivot reaction at 600 N mu 0.30), pivot3d.py"}
open(P, "w", encoding="utf-8", newline="\n").write(json.dumps(res, indent=1) + "\n")
