"""Every FE field: check on main (12-12 cascadio), at HEAD (12-14 gmsh) and now (12-14 cascadio)."""
import json, subprocess, glob, os, sys
def show(ref, p):
    try: return json.loads(subprocess.check_output(["git","show",ref+":"+p],stderr=subprocess.DEVNULL))
    except Exception: return {}
ok=lambda c: (c.get("peak_within_one_element"), c.get("peak_value_within_5pct"))
n_all=n_fail=0; fails=[]; head_fail=0; fixed=0
for jp in sorted(glob.glob("data/fe_fields/*/*.json")):
    p=jp.replace(os.sep,"/")
    if p.split("/")[-2].startswith("_"): continue
    try: n=json.load(open(jp,encoding="utf-8"))
    except Exception: continue
    if n.get("format")!="px2.fe_field": continue
    n_all+=1
    c=n.get("check") or {}; m=(show("main",p).get("check") or {}); h=(show("HEAD",p).get("check") or {})
    hf = ok(h)!=(True,True)
    head_fail+=hf
    if ok(c)!=(True,True):
        n_fail+=1; fails.append((p[15:], n.get("mesh_set"), "main",ok(m),m.get("peak_value_diff_pct"),"head",ok(h),h.get("peak_value_diff_pct"),"now",ok(c),c.get("peak_value_diff_pct"),c.get("peak_gap_mm")))
    elif hf: fixed+=1
print("fields",n_all,"fail now",n_fail,"fail at HEAD",head_fail,"fixed vs HEAD",fixed)
for f in fails: print(f)
