"""FE-MOVE3: the backend pins (fe_fields._moving_pins_for_sample with the outer plate's load specs) against move3_cycle's rows,
every timeline sample; also the largest live force per load (max_live_force_N for the export).

    python docs/fe/fe_move/move3_pins_check.py
"""
import json, sys, time, math
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / 'docs/fe/fe_move')); sys.path.insert(0, str(REPO / 'docs/trigger_hw'))
t=time.time()
import move3 as M3
samps = M3.timeline()
print('timeline', round(time.time()-t,1), 's', len(samps))
from px2_twin.twin import fe_fields as F
from px2_twin.twin.effort_timeline import sample_loads
import trig_hw
meta = json.load(open(REPO / 'docs/fe/fe_move/stations_outplate_summary.json'))
loads = [{"id": p["id"], "force": p["force"], "position": p.get("position"),
          "path": {"station0": p["start"], "n": p["n"], "p0_mm": p.get("p0_mm", p.get("p0_deg", 0.0)),
                   "step_mm": p.get("step_mm", p.get("step_deg", 0.0))}} for p in meta["paths"]]
rows = {r["i"]: r for r in json.load(open(REPO / 'docs/fe/fe_move/move3.json'))["cycle"]["rows"]}
worst = {}
extra = 0
for i, s in enumerate(samps):
    sl = sample_loads(s)
    pins = {}
    for ld in loads:
        p = F._moving_pins_for_sample({"loads": [ld]}, s, sl)
        if p: pins[ld["id"]] = p[0]
    r = rows.get(i)
    if "lever_pivot" in pins:
        q, f = pins["lever_pivot"]; deg = (q - meta["paths"][3]["start"]) * 7.5
        if r is None or "pivot_N_per_plate" not in r:
            extra += 1; continue
        worst["piv_N"] = max(worst.get("piv_N", 0), abs(f - r["pivot_N_per_plate"]))
        worst["piv_deg"] = max(worst.get("piv_deg", 0), abs(deg - r["pivot_deg"]) if f > 1 else 0)
    if r is not None and "latched" in r:
        for nm in ("trigger", "sear", "nut"):
            f = pins.get(f"{nm}_pin", (0, 0))[1]
            worst[nm] = max(worst.get(nm, 0), abs(f - r["latched"][f"{nm}_N"]))
    elif any(k.endswith("_pin") for k in pins):
        extra += 1
print('worst abs diffs', worst, 'samples with a load the cycle did not have', extra)
mx = {}
for i, s in enumerate(samps):
    sl = sample_loads(s)
    for ld in loads:
        p = F._moving_pins_for_sample({"loads": [ld]}, s, sl)
        if p: mx[ld["id"]] = max(mx.get(ld["id"], 0), p[0][1])
print('max live force per load', {k: round(v, 1) for k, v in mx.items()})
