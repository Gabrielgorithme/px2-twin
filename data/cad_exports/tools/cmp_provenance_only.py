import json, subprocess, sys
REF = sys.argv[1] if len(sys.argv) > 1 else "69a9a29"
def strip(o):
    if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k != "provenance"}
    if isinstance(o, list): return [strip(v) for v in o]
    return o
for f in ["manifest", "mass_properties", "mass_properties_preload", "transforms", "groups", "checks"]:
    p = f"data/cad_exports/2026-11-30_v1/{f}.json"
    new = json.load(open(p, encoding="utf-8"))
    old = json.loads(subprocess.run(["git", "show", REF + ":" + p], capture_output=True).stdout.decode("utf-8"))
    print(f, "identical apart from provenance:", strip(new) == strip(old))
