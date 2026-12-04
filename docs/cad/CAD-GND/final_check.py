import json, numpy as np
FRAME = "A. Slider-1/SliderBody_MidPlate2-1"
def load(f): return json.load(open(f))["components"]
def H(v):
    m = np.eye(4); m[:3,:3] = np.array(v["T"][:9]).reshape(3,3); m[3,:3] = v["T"][9:12]; return m
def rel(D, k): return H(D[k]) @ np.linalg.inv(H(D[FRAME]))
out = {}
for cfg in ("Load", "Preload"):
    A, B = load(f"before_disk_{cfg}.json"), load(f"after_{cfg}.json")
    worst, worst_k, diffs = 0, None, []
    mirrorA = {k: rel(A, k) for k in A if "MirrorM4x12" in k and A[k]["supp"]}
    mirrorB = {k: rel(B, k) for k in B if "MirrorM4x12" in k and B[k]["supp"]}
    for k in A:
        if "MirrorM4x12" in k: continue
        if k not in B: diffs.append((k, "missing")); continue
        if A[k]["supp"] != B[k]["supp"]: diffs.append((k, "suppression changed")); continue
        if not A[k]["supp"]: continue
        ra, rb = rel(A, k), rel(B, k)
        d = max(np.abs(ra[3,:3]-rb[3,:3]).max(), np.abs(ra[:3,:3]-rb[:3,:3]).max())
        if k == "A. Slider-1": diffs.append((k, "subassembly origin, world identity; rel x %.5f -> %.5f mm" % (ra[3,0]*1e3, rb[3,0]*1e3))); continue
        if d > 1e-6: diffs.append((k, "%.3e" % d))
        if d > worst: worst, worst_k = d, k
    # mirror screws: match by pose
    mm = 0
    for ka, ra in mirrorA.items():
        best = min(max(np.abs(ra[3,:3]-rb[3,:3]).max(), np.abs(ra[:3,:3]-rb[:3,:3]).max()) for rb in mirrorB.values())
        mm = max(mm, best)
    fa, fb = H(A[FRAME]), H(B[FRAME])
    out[cfg] = {"compared": sum(1 for k in A if A[k]["supp"]), "worst_rel_change": worst, "worst_component": worst_k,
                "differences_over_1e-6": diffs, "mirror_screws_matched_by_pose_max": mm, "mirror_screw_names": [sorted(mirrorA), sorted(mirrorB)],
                "frame_world_before_mm": list(np.round(fa[3,:3]*1e3, 6)), "frame_world_after_mm": list(np.round(fb[3,:3]*1e3, 6))}
L, P = load("after_Load.json"), load("after_Preload.json")
fl, fp = H(L[FRAME]), H(P[FRAME])
out["frame_Load_vs_Preload_after"] = {"dT_m": float(np.abs(fl[3,:3]-fp[3,:3]).max()), "dR": float(np.abs(fl[:3,:3]-fp[:3,:3]).max())}
for k in ["A. Riser-1", "A. Handles-1", "A. Slider-1/NutV2-1", "A. Arm-1/PlateArm-1"]:
    out.setdefault("world_after_mm", {})[k] = {"Load": list(np.round(H(L[k])[3,:3]*1e3, 5)), "Preload": list(np.round(H(P[k])[3,:3]*1e3, 5))}
for k in ["LoadPrimaryString_ext-1", "LoadCableP_ext-1", "LoadCableM_ext-1", "PreloadPrimaryString_ext-1", "PreloadCableP_ext-1", "PreloadCableM_ext-1"]:
    D = L if k.startswith("Load") else P
    out.setdefault("strings_world_after_mm", {})[k] = list(np.round(H(D[k])[3,:3]*1e3, 6))
json.dump(out, open("relative_pose_check.json", "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float)[:4000])
