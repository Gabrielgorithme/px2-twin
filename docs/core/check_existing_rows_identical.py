"""CORE-02: sha256 of every preset's sim outputs, pre-existing check rows and summary values, leaving out
what CORE-02 adds (rows from sim 'core_targets', and the pass/warn/fail counts that include them).

Run once with the base commit on PYTHONPATH and once with the branch, then compare the two files:
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<clone> python docs/core/check_existing_rows_identical.py <out.json>
"""
import hashlib, json, sys
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset

NEW_SIMS = {"core_targets"}
COUNTS = {"pass_count", "warn_count", "fail_count"}
out = {}
cad = load_snapshot()
for name in ["cad_baseline", "frozen_2026_11_29", "frozen_cad_nut_z16", "asbuilt_2026_11_30", "trigger_v3_candidate"]:
    res = TwinEngine().run(load_preset(name), cad=cad)
    sims = json.dumps(res.sims, sort_keys=True, default=repr)
    checks = json.dumps([c.model_dump(mode="json") for c in res.checks if c.sim not in NEW_SIMS], sort_keys=True)
    summ = json.dumps({k: v for k, v in res.summary.items() if k not in COUNTS}, sort_keys=True, default=repr)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()
    out[name] = {"sims": h(sims), "existing_checks": h(checks), "summary_values": h(summ),
                 "n_existing_checks": sum(1 for c in res.checks if c.sim not in NEW_SIMS)}
    print(name, out[name], flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True)
