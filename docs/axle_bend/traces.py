"""AXLE-BEND: the axle's force over time, at limb E 37 GPa: dry fire at the real cord (EA 313 kN, DRYFIRE-EA-LOAD's model) and the 190 gr shot (EA 222.5).

    python -m docs.axle_bend.traces     -> docs/axle_bend/traces.json (t ms, axle force in frame B, one side)
"""
from __future__ import annotations

import inspect
import json
from pathlib import Path

import numpy as np

from docs.dryfire.ea_load import ea_load_study as S

HERE = Path(__file__).resolve().parent


def main():
    from px2_twin.sims.shot_dynamics import model
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace
    from px2_twin.sims.shot_dynamics.sim import simulate_kwargs

    c = S.setup_case(S.definition(False), 37.0)
    out = {"label": "simulated", "limb_E_GPa": 37.0}
    src, end = inspect.getsource(model.simulate), "(s < 0.0 and sd > 0.0 and bd > 0.0) or "      # whole first stop, as whole_window does
    assert src.count(end) == 1
    ns = dict(vars(model))
    exec(compile("from __future__ import annotations\n" + src.replace(end, ""), "simulate_whole", "exec"), ns)
    ea = S.EA_TOP * S.FACTOR * 1e3
    dry = ns["simulate"](fields_past_brace(c["setup"], ea, c["tab"], c["poses"], c["free"]), 0.0, c["e_shot"], c["x_l"], dry_fire_past_brace=True,
                         t_max_ms=S.T_END_MS, **simulate_kwargs())
    shot = model.simulate(c["setup"].fields(222.5e3), 190 * 0.06479891, c["e_shot"], c["x_l"], **simulate_kwargs())
    for k, r in (("dry", dry), ("shot190", shot)):
        h = {a: np.asarray(b, float) for a, b in r.history.items()}
        t = h["t_s"] * 1e3
        keep = np.r_[True, np.diff(t) > 0]
        g = lambda a: [round(float(v), 2) for v in h[a][keep]]  # noqa: E731, B023
        out[k] = {"t_ms": [round(float(v), 4) for v in t[keep]], "Fx": g("pin_x_N"), "Fy": g("pin_y_N"), "clamp": g("clamp_N") if "clamp_N" in h else None}
        F = np.hypot(h["pin_x_N"], h["pin_y_N"])
        i = int(np.argmax(F))
        print(k, "keys", list(h), "peak", F[i], "at", t[i], "angle", np.degrees(np.arctan2(h["pin_y_N"][i], h["pin_x_N"][i])) % 360, "n", len(t))
    (HERE / "traces.json").write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
