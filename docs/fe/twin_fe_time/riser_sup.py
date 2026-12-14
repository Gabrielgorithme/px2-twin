import json, sys, numpy as np
sys.path.insert(0, ".")
from tools.fe import api
mL = json.load(open("data/fe_fields/RiserLeft/latched_E40.json")); mS = json.load(open("data/fe_fields/RiserLeft/shot_154gr_E40.json"))
print(mL["fe_key"], mS["fe_key"], mL["load_applied"][:200])
rL = api.load(mL["fe_key"]); rS = api.load(mS["fe_key"])
fL = rL.fields(); fS = rS.fields()
print(fL["nodes"].shape, fS["nodes"].shape, np.abs(fL["nodes"]-fS["nodes"]).max() if fL["nodes"].shape==fS["nodes"].shape else "diff")
print(fL.keys())
from tools.fe.twin import part_mesh, interpolate
from px2_twin.twin.fe_fields import vm_of, two_load_pair, compute_fe_scales, fe_sample_loads
X = np.asarray(part_mesh("RiserLeft#1", None, merged=False).vertices, float)
print("twin verts", X.shape, mL["n_vertices"])
def at(f):
    t = f["tets"][f["body"] == 0]
    s, _ = interpolate(f["nodes"].astype(float), t, f["stress"].astype(float), X)
    return s
sL = at(fL); sS = at(fS)
mask = np.zeros(len(X), bool)
for m in (mL, mS):
    for nc in m.get("not_converged") or []: mask[nc["vertices"]] = True
for m in (mL, mS):
    for bc in m.get("bc_regions") or []: mask[bc["vertices"]] = True
al = 503.0
win = np.zeros(len(X), bool)
for m in (mL, mS):
    win |= np.linalg.norm(X - np.asarray(m['governing_peak']['twin_at_B']), axis=1) <= 15.0
mask |= ~win  # the governing window: 15 mm round the two solves' governing peaks
uL = vm_of(sL) / al; uS = vm_of(sS) / al
print("peak u twin-interp latched", uL[~mask].max().round(4), "meta", mL["governing_peak"]["twin_u"], " shot", uS[~mask].max().round(4), "meta", mS["governing_peak"]["twin_u"])
pair = two_load_pair(mS, mL)
cL, cS, e0 = pair["c_lat"], pair["c_shot"], pair["e_ref"]
# pure patterns: A = bending pair at e0, no butt; Bn = butt push at cS
A = (cS * sL - cL * sS) / (cS - cL); Bn = (sS - sL) * cS / (cS - cL)
p = json.load(open("scratch/tl.json")); S = p["samples"]
sc = compute_fe_scales(p)
rows = []
u_ref_ex = (vm_of(sS) / al)[~mask].max()
keep = np.ones(len(X), bool)
for m in (mL, mS):
    for nc in m.get("not_converged") or []: keep[nc["vertices"]] = False
    for bc in m.get("bc_regions") or []: keep[bc["vertices"]] = False
for i, smp in enumerate(S):
    if smp["phase"] not in ("launch", "after_shot"): continue
    ld = fe_sample_loads(smp); e = ld["limb_strain_pct"]["value"]; c = ld["clamp_N"]["value"]
    s_ = (e / e0) * A + (c / cS) * Bn
    uex = vm_of(s_) / al
    k_ex = uex[~mask].max() / u_ref_ex
    k_app = sc["fields"]["RiserLeft/shot_154gr_E40"]["samples"][i]["scale"]
    painted = k_app * uS
    vert_err = np.abs(painted - uex)[keep].max() / uex[keep].max()
    rows.append((i, k_ex, k_app, k_app / k_ex - 1, vert_err))
R = np.array(rows)
print("k_app/k_exact-1: mean %.3f min %.3f max %.3f; per-vertex |painted-exact|/max exact: median %.3f max %.3f" % (R[:,3].mean(), R[:,3].min(), R[:,3].max(), np.median(R[:,4]), R[:,4].max()))
for r in R[::12]: print(np.round(r, 3))
