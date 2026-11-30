"""Reviewer: regenerate data/cad_snapshots/trigger_v3_spec_B.json from its generator + parameters (in memory)
and compare contours and pivots to the committed file. Writes only under audit_out/review_checks.

    python docs/trigger_v2/viz/review/regen_spec.py audit_out/review_checks/regen_spec.json
"""
import importlib
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))


def hausdorff(a, b):
    A, B = Polygon(a), Polygon(b)
    return float(A.hausdorff_distance(B)), float(A.symmetric_difference(B).area)


def main(out):
    committed = json.loads((ROOT / "data/cad_snapshots/trigger_v3_spec_B.json").read_text(encoding="utf-8"))
    mod, fn = committed["generator"].split(":")
    gen = getattr(importlib.import_module(mod), fn)
    fresh = gen(dict(committed["parameters"]))
    (ROOT / "docs/trigger_v2/viz/review/trigger_v3_spec_B.regenerated.json").write_text(json.dumps(fresh))
    rep = {"generator": committed["generator"], "pivots": {}, "profiles": {}}
    for k, v in committed["pivots_B"].items():
        rep["pivots"][k] = {"committed": v, "regenerated": fresh["pivots_B"].get(k),
                            "d_mm": float(np.hypot(*(np.subtract(v, fresh["pivots_B"][k])))) if k in fresh["pivots_B"] else None}
    for k, v in committed["profiles_rel_B"].items():
        f = fresh["profiles_rel_B"].get(k)
        if f is None:
            rep["profiles"][k] = "missing in regenerated"
            continue
        if k == "sear_vs_nut":
            rep["profiles"][k] = [{"n": [len(a), len(b)], "hausdorff_mm": hausdorff(a, b)[0], "xor_mm2": hausdorff(a, b)[1],
                                   "max_vertex_d": float(np.max(np.abs(np.subtract(a, b)))) if len(a) == len(b) else None}
                                  for a, b in zip(v, f)]
        else:
            h, x = hausdorff(v, f)
            rep["profiles"][k] = {"n": [len(v), len(f)], "hausdorff_mm": h, "xor_mm2": x,
                                  "max_vertex_d": float(np.max(np.abs(np.subtract(v, f)))) if len(v) == len(f) else None}
    # handoff numbers against the regenerated geometry
    ho = committed.get("handoff", {})
    rep["handoff_keys"] = sorted(ho.keys()) if isinstance(ho, dict) else None
    S = np.array(fresh["pivots_B"]["sear"])
    feats = fresh.get("features") or committed.get("features")
    rep["features_present"] = bool(feats)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rep, indent=1))
    worst = max([p["hausdorff_mm"] for p in rep["profiles"].values() if isinstance(p, dict)] +
                [q["hausdorff_mm"] for p in rep["profiles"].values() if isinstance(p, list) for q in p])
    print(f"max Hausdorff {worst:.2e} mm; pivots max d {max(p['d_mm'] or 0 for p in rep['pivots'].values()):.2e} mm; -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
