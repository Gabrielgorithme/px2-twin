"""CAD-RESYNC-REAR: this whole-bow read against the last one (CAD-RESYNC-TRIM, 1 January 12:00), part by part -> compare.json.
    python docs/cad/CAD-RESYNC-REAR/compare.py"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S = HERE.parents[2] / "data/cad_sync"
new = next(p for p in (S / "records/2027-01-01_wholebow_rear.json", S / "pending/2027-01-01_resyncrear.json") if p.exists())
A, B = (json.loads(p.read_text(encoding="utf-8")) for p in (S / "records/2027-01-01_resynctrim.json", new))
a, b = A["parts"], B["parts"]
ROT, MM = 1e-7, 1e-4
shape, moved, inst = {}, {}, lambda q: {i["name"]: np.array(i["transform"]) for i in q["instances"]}
for k in sorted(a.keys() & b.keys()):
    x, y = a[k], b[k]
    d = {}
    for q, tol in (("volume_mm3", 1e-3), ("mass_g", 2e-6), ("com_mm", 1e-3), ("box_mm", 1e-3)):
        if np.abs(np.array(x[q], float) - np.array(y[q], float)).max() > tol:
            d[q] = [x[q], y[q]]
    if x["material"] != y["material"]:
        d["material"] = [x["material"], y["material"]]
    cx, cy = x.get("cylinders"), y.get("cylinders")
    if (cx is None) != (cy is None) or (cx and len(cx) != len(cy)):
        d["n_cylinders"] = [len(cx or []), len(cy or [])]
    if d:
        shape[k] = d
    I, J = inst(x), inst(y)
    for n in sorted(I.keys() | J.keys()):
        if n not in I or n not in J:
            moved[n] = "on one side only"
            continue
        r, t = float(np.abs(I[n][:9] - J[n][:9]).max()), float(np.abs(I[n][9:12] - J[n][9:12]).max())
        if r > ROT or t > MM:
            box = np.abs(np.array(x["box_mm"], float)).max()
            moved[n] = {"turn": r, "shift_mm": round(t, 5), "largest_move_at_the_part_mm": round(t + 3 * r * box, 5)}
fa, fb = (r["cad_files"]["files"] for r in (A, B))
tot = [round(sum(q["mass_g"] * len(q["instances"]) for q in r.values()), 2) for r in (a, b)]
out = {"label": "measured from CAD", "n_parts": [len(a), len(b)], "n_instances": [sum(len(q["instances"]) for q in r.values()) for r in (a, b)], "only_old": sorted(a.keys() - b.keys()), "only_new": sorted(b.keys() - a.keys()),
       "bow_mass_g": tot, "shape_changes": shape, "moved": moved, "files_changed": sorted(k for k in fa.keys() | fb.keys() if fa.get(k, {}).get("sha256") != fb.get(k, {}).get("sha256")),
       "whats_wrong": [A["whats_wrong"], B["whats_wrong"]], "axle": [A["axle"]["axle_B"], B["axle"]["axle_B"]]}
pa, pb = A["preload_pads"], B["preload_pads"]
out["moved_preload"] = {n: round(float(np.abs(np.array(pa[n]) - np.array(pb[n]))[:12].max()), 6) for n in pa.keys() & pb.keys() if np.abs(np.array(pa[n]) - np.array(pb[n]))[:12].max() > 1e-3}
(HERE / "compare.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
m = [v for v in moved.values() if isinstance(v, dict)]
print(json.dumps({k: v for k, v in out.items() if k not in ("moved", "files_changed", "moved_preload", "shape_changes")}, indent=0))
for k, v in shape.items(): print(k, json.dumps(v)[:500])
print(len(out["files_changed"]), "files changed;", len(moved), "instances moved; worst", sorted(((v["largest_move_at_the_part_mm"], v["turn"], v["shift_mm"], k) for k, v in moved.items() if isinstance(v, dict)), reverse=True)[:14], [k for k, v in moved.items() if isinstance(v, str)])
print("preload moved", len(out["moved_preload"]), sorted(out["moved_preload"].items(), key=lambda z: -z[1])[:10])
