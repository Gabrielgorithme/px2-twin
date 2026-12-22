"""DRYFIRE-REJUDGE: peak loads of the normal 190 gr shot on today's p2_sized at limb E 35 and 37 GPa.

    python -m docs.dryfire.rejudge.shot_load   -> docs/dryfire/rejudge/shot_load.json

Same chain as DRYFIRE-EA-LOAD (``setup_case``: the build's own limb root, cams, nut-held energy) with a 190 gr bolt in
place of the dry fire: EA 222.5 kN, the twin's losses. It settles which cable peak belongs to E 37:
TENSIONER-RESOLVE's 1348.7 N (the twin's preset) or BOLT-190's 1404.3 N (before the 12-17 limb root).
Simulated on assumed inputs. Loads per side, N: Tp string half, Ts cable, pin axle, clamp tip assembly on the limb."""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRAIN_G = 0.06479891


def main() -> None:
    from docs.dryfire.ea_load.ea_load_study import definition, setup_case
    from px2_twin.sims.shot_dynamics.model import simulate
    from px2_twin.sims.shot_dynamics.sim import peak_phase, simulate_kwargs

    out = {"note": "simulated on assumed inputs; p2_sized, knob (b), 190 gr bolt; loads per side, N", "rows": []}
    for e in (35.0, 37.0):
        c = setup_case(definition(False), e)
        for ea in (222.5, 255.875, 272.0) if e == 37.0 else (222.5,):
            for dt in (0.5, 0.25):
                r = simulate(c["setup"].fields(ea * 1e3), 190.0 * GRAIN_G, c["e_shot"], c["x_l"], **simulate_kwargs(dt))
                out["rows"].append({"limb_E_GPa": e, "EA_kN": ea, "dt_us": dt, "E_shot_J": c["e_shot"],
                                    "v_bolt_mps": float(r.v_bolt_mps), "KE_bolt_J": float(r.KE_bolt_J),
                                    "Tp": r.Tp_peak_N, "Ts": r.Ts_peak_N, "pin": r.axle_peak_N, "clamp": r.clamp_peak_N,
                                    "phase": peak_phase(r)})
                print(out["rows"][-1], flush=True)
    (HERE / "shot_load.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
