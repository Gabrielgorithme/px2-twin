"""CAM-STRONGER-CAD: the normal 190 gr shot at limb E 37 with the cord at EA 222.5 (design) and 313 kN (his stiffest, 272 x 1.15).
Same chain as docs/dryfire/rejudge/shot_load.py; 222.5 must give its 1415.7 N again. Simulated on assumed inputs.
  python -m docs.cam_stronger.shot_ea313   -> docs/cam_stronger/shot_ea313.json"""
import json
from pathlib import Path

from docs.dryfire.ea_load.ea_load_study import definition, setup_case
from docs.dryfire.rejudge.shot_load import GRAIN_G
from px2_twin.sims.shot_dynamics.model import simulate
from px2_twin.sims.shot_dynamics.sim import simulate_kwargs

c, rows = setup_case(definition(False), 37.0), []
for ea in (222.5, 313.0):
    for dt in (0.5, 0.25):
        r = simulate(c["setup"].fields(ea * 1e3), 190.0 * GRAIN_G, c["e_shot"], c["x_l"], **simulate_kwargs(dt))
        rows.append(dict(limb_E_GPa=37.0, EA_kN=ea, dt_us=dt, Tp=r.Tp_peak_N, Ts=r.Ts_peak_N, KE_bolt_J=float(r.KE_bolt_J)))
        print(rows[-1], flush=True)
Path(__file__).with_suffix(".json").write_text(json.dumps(dict(label="simulated on assumed inputs", rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
