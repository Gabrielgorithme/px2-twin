"""Dump a sha256 of every preset's full engine result (timings_ms removed: wall-clock, differs run to run).

Usage, from the repo root, once on the base commit and once on the branch, then compare:
    PYTHONPATH=. python docs/core/check_presets_bit_identical.py <out.json> [empty]
Every preset in data/presets/ (seven on 2026-12-01). With `empty`, the branch is run with an empty
CalibrationData (CORE-03: must give the same hashes as no calibration).
"""
import json, sys, hashlib
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.paths import PRESETS_DIR
kw = {}
if len(sys.argv) > 2 and sys.argv[2] == "empty":
    from px2_twin.core.schema import CalibrationData
    kw["calibration"] = CalibrationData()
out = {}
cad = load_snapshot()
for name in sorted(p.stem for p in PRESETS_DIR.glob("*.json")):
    res = TwinEngine().run(load_preset(name), cad=cad, **kw)
    s = json.dumps(res.summary, sort_keys=True, default=repr)
    try:
        d = res.model_dump(mode="json"); d.pop("timings_ms", None); full = json.dumps(d, sort_keys=True, default=repr)
    except Exception as e:
        full = repr(res)
    out[name] = {"summary": json.loads(s), "full_sha256": hashlib.sha256(full.encode()).hexdigest(), "full_len": len(full)}
    print(name, out[name]["full_sha256"], len(full), flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True)
