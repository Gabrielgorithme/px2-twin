"""TENSIONER-RESOLVE: cable tension Ts at the CableKnob (b) for the three cases, from the twin itself.

1. The twin's own cycle (TwinService.timeline, build p2_sized as on main: limb E 37 GPa, knob (b), effort block run
   maxima, as MARGIN-SWEEP's scratch/ms/run_twin.py): the 190 gr shot at the build's EA 222.5 kN, and the dry fire at
   EA 222.5, 270.2 and 300 kN (EA 272, the top of STRING_EA_2026-12-10's wax-widened band, by linear interpolation
   between 270.2 and 300: the service answers only BAL-04's band and the build's own EA values).
2. The twin's dry fire stops at the brace crossing. DRY-LOADS (docs/dryfire/dry_loads.json) ran the same dry fire on
   solved past-brace poses to the bow's first stop: Ts there is 1.87-1.94x the crossing value at (b). That path no
   longer runs on today's p2_sized (LIMB-TWIN's limb polyline count differs from the solved poses'; past_brace.py
   stacks them), so the true peak here is today's crossing value x DRY-LOADS' ratio at (b), interpolated to E 37 and
   to the EA (labelled "simulated, scaled").
Everything simulated on assumed inputs (masses, EA, damping, limb E). No dynamic cord allowance (DRYFIRE-EA-LOAD).

    python docs/tens_resolve/loads.py   -> docs/tens_resolve/loads.json  (about 3 min)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
E_GPA = 37.0


def dry_loads_ratio():
    """DRY-LOADS' true-peak / crossing Ts ratio at (b) per EA, linear in limb E between E35 and E40."""
    d = json.loads((REPO / "docs" / "dryfire" / "dry_loads.json").read_text(encoding="utf-8"))
    out = {}
    for ea in ("158.9", "222.5", "270.2", "300"):
        r = {}
        for e in (35, 40):
            run = d["cases"][f"b E{e}"]["runs"][ea]
            r[e] = run["dry solved"]["whole"]["Ts"] / run["dry twin"]["whole"]["Ts"]
        out[float(ea)] = r[35] + (E_GPA - 35) / 5 * (r[40] - r[35])
    return out


def main():
    from px2_twin.twin.service import TwinService
    s = TwinService(answer_dir=REPO / "scratch" / "tens_resolve_answers", disk_cache=True)
    t0 = time.time()
    s.warm("p2_sized")
    res = {"note": "simulated on assumed inputs (TENSIONER-RESOLVE); twin p2_sized (E 37, knob (b)); Ts per cable",
           "runs": {}}
    for name, gr, dry, ea in (("shot 190 gr EA 222.5", 190, False, None), ("dry EA 222.5", None, True, 222.5),
                              ("dry EA 270.2", None, True, 270.2), ("dry EA 300", None, True, 300.0)):
        body = json.loads(s.timeline("p2_sized", bolt_gr=gr, dry_fire=dry, ea_kN=ea, n=241, include_shapes=False,
                                     effort=True))
        pk = body["effort"]["peaks"]
        ts = max(v["load_value"] for v in pk.values() if v.get("load") == "Ts_N")
        res["runs"][name] = {"Ts_N": round(ts, 1)}
        print(name, res["runs"][name], f"{time.time() - t0:.0f}s", flush=True)
    a, b = res["runs"]["dry EA 270.2"]["Ts_N"], res["runs"]["dry EA 300"]["Ts_N"]
    res["runs"]["dry EA 272 (interp.)"] = {"Ts_N": round(a + (272 - 270.2) / (300 - 270.2) * (b - a), 1)}
    rat = dry_loads_ratio()
    r272 = rat[270.2] + (272 - 270.2) / (300 - 270.2) * (rat[300.0] - rat[270.2])
    res["true_peak_ratio_dry_loads"] = {"222.5": round(rat[222.5], 4), "272": round(r272, 4),
                                        "source": "docs/dryfire/dry_loads.json, (b), E35/E40 linear to E37"}
    res["true_peak_Ts_N"] = {"222.5": round(res["runs"]["dry EA 222.5"]["Ts_N"] * rat[222.5], 1),
                             "272": round(res["runs"]["dry EA 272 (interp.)"]["Ts_N"] * r272, 1)}
    (HERE / "loads.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
