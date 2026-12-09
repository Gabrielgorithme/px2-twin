"""FE-KNOB batch on Winder (checkpointed: a rerun resumes from the cache). Usage: python docs/fe/knob/run_knob.py [knob|m6|bush|ext|rest|small|twin|all]"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fe_knob as K  # noqa: E402

what = sys.argv[1] if len(sys.argv) > 1 else "all"
jobs = []
if what in ("knob", "all"):
    # spot two-density at the groove and the seat (h 0.2 / 0.14 at the spots); the global peak is the rigid seat rim
    # (singular, masked), so no auto-refinement there (decision 10)
    jobs += [("knob_brace_coarse", lambda: K.knob_case("brace", 0.35, None, converge=False, h_spot=0.2)),
             ("knob_brace_fine", lambda: K.knob_case("brace", 0.35, None, converge=False, h_spot=0.14)),
             ("knob_rear", lambda: K.knob_case("rear", 0.35, None, converge=False, h_spot=0.2))]
if what == "rest":
    jobs += [("bush_yank", lambda: K.bush_case()), ("bush_pull45", lambda: K.bush_case(F=100.0, name="bush_pull45")),
             ("m6_brace", lambda: K.m6_case())]
if what == "small":
    jobs += [("bush_yank", lambda: K.bush_case()), ("bush_pull45", lambda: K.bush_case(F=100.0, name="bush_pull45")),
             ("extclamp_shot", lambda: K.ext_case()), ("m6_brace", lambda: K.m6_case())]
if what == "twin":   # field solves on the twin's own knob meshes (decision 9)
    jobs += [(f"knobtwin_{k}_{p[-1]}", (lambda k=k, p=p: K.knob_twin_case(k, p)))
             for p in ("CableKnob#1", "CableKnob#2") for k in ("brace", "rear")]
if what == "extspot":
    jobs += [("extclamp_bore_edge", lambda: K.ext_spot_case())]
if what == "extfield":
    jobs += [("extclamp_field", lambda: K.ext_field_case())]
if what in ("m6", "all"):
    jobs += [("m6_brace", lambda: K.m6_case())]
if what == "all":
    jobs += [("bush_yank", lambda: K.bush_case()), ("bush_pull45", lambda: K.bush_case(F=100.0, name="bush_pull45"))]
if what in ("ext", "all"):
    jobs += [("extclamp_shot", lambda: K.ext_case())]
for slot, mk in jobs:
    t0 = time.time()
    try:
        r = K.solve(mk())
        K._save(slot, K.summary(r))
        print(f"== {slot}: peak {r['peak_vm']:.1f} MPa conv {r.get('converged')} ({r.get('change_pct')} %) "
              f"key {r['key']} {time.time() - t0:.0f} s", flush=True)
    except Exception as e:  # noqa: BLE001
        print(f"== {slot}: FAILED {type(e).__name__}: {e}", flush=True)
