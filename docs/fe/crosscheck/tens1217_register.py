import json, sys
from pathlib import Path
R = json.loads(Path("docs/fe/crosscheck/fe_bow1217_tensioner.json").read_text(encoding="utf-8"))["cases"]
p = Path("data/fe_fields/manifest.json")
raw = p.read_text(encoding="utf-8")
m = json.loads(raw)
es = m if isinstance(m, list) else m["entries"]
by_lc = {r["load_case"]: (k, r) for k, r in R.items()}
n = 0
for e in es:
    if e["part"] != "Tensioner#1" or e["load_case"] not in by_lc:
        continue
    slot, r = by_lc[e["load_case"]]
    old = e["fe_key"]
    assert old == r["old_12_04"]["fe_key"], (old, r["old_12_04"])
    e["fe_key"] = r["fe_key"]
    e["source"] = (e["source"].split(" [LIMB-TWIN")[0] +
                   f" [LIMB-TWIN 12-18: re-solved on the 12-17 Tensioner (BOW-CAD T6 wing), docs/fe/crosscheck/fe_bow1217.py "
                   f"febow1217_tens_{slot}, washer plane z 10.4; was {old}]")
    e["display_mesh_note"] = (
        "Symmetric half-model (sym_y -0.05): no display mesh (the FE boundary is half the part); uses the v1.1 "
        "twin-vertex field. Solved on the 12-17 Tensioner cut from PX2_2026-12-17.STEP (BOW-CAD T6 wing; "
        "docs/fe/inputs/fe_bow1217/Tensioner_1217_frameB.step, max node-to-twin 0.032 mm, LIMB-TWIN); the peak lies "
        "between coarse twin vertices and is carried onto the nearest vertex (peak_to_nearest_vertex, never lowers a value).")
    n += 1
assert n == 3, n
p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("updated", n)
