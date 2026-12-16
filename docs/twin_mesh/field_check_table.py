"""Every FE field whose twin peak check (peak_within_one_element, peak_value_within_5pct) fails now or at HEAD: (old, new). TWIN-MESH session 4."""
import json, subprocess, glob, os
rows=[]
for jp in sorted(glob.glob("data/fe_fields/*/*.json")):
    d=jp.split(os.sep)[-2] if os.sep in jp else jp.split("/")[-2]
    if d.startswith("_"): continue
    try: n=json.load(open(jp,encoding="utf-8"))
    except Exception: continue
    if n.get("format")!="px2.fe_field": continue
    c=n.get("check") or {}
    try: o=json.loads(subprocess.check_output(["git","show","HEAD:"+jp.replace(os.sep,"/")],stderr=subprocess.DEVNULL))
    except Exception: o={}
    oc=o.get("check") or {}
    ok=lambda c: (c.get("peak_within_one_element"), c.get("peak_value_within_5pct"))
    if ok(c)!=(True,True) or ok(oc)!=(True,True):
        gp=n.get("governing_peak",{}); 
        rows.append((jp.replace(os.sep,"/")[15:], n.get("mesh_set"), ok(oc), oc.get("peak_value_diff_pct"), ok(c), c.get("peak_value_diff_pct"), c.get("peak_gap_mm"), c.get("element_size_at_peak_mm"), gp.get("sampling"), (o.get("governing_peak") or {}).get("sampling"), bool(n.get("not_converged"))))
for r in rows: print(r)
