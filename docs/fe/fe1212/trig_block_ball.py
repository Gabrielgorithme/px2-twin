"""FE-1212 item 2 (coordinator 12-12 16:05): the release block on the 12-12 STEP with ONE refinement ball at its new
peak, convergence rule unchanged (5 % between the two densities).

trig_block.block_case (FE-TRIG's field case, body 2 from the 12-12 STEP) plus a ball r 0.35 at the hole edge,
B (-197.975, 1.12, -0.315): it holds both earlier peaks (h 0.28: y 1.415; h 0.14: y 0.823, both z -0.31, 0.30 mm from
the centre). The ball is at h 0.28 then 0.14 like FE-TRIG's four balls, so only the ball regions halve between passes.
A separate file so trig_block.py (the geometry module, hashed into the cache keys) keeps its keys.

  python docs/fe/fe1212/trig_block_ball.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402

WHERE = os.environ.get("PX2_FE_WHERE", "local")
NEW_PEAK_BALL = (-197.975, 1.12, -0.315)


def ball_case(hb: float) -> dict:
    from docs.fe.fe1212.trig_block import block_case
    c = block_case(hb)
    c["name"] = c["name"] + "_hole"
    c["refine"] = list(c["refine"]) + [{"at": list(NEW_PEAK_BALL), "r": 0.35, "h": hb}]
    # 12-12 23:50: gmsh's high-order optimisation aborted on the hole edge ("Failed to reach critical value in
    # pass 1 for measure(s): ScaledJac"). Straight mid-edge nodes and no optimisation, as the cam cases do.
    c["second_order_linear"] = 1
    c["high_order_optimize"] = 0
    return c


def main() -> None:
    from docs.fe.fe1212.run_fe1212 import post, _save
    from docs.fe.fe1212.trig_block import CKPT
    from docs.fe.trig import post_trigger_block as P
    out = {}
    for hb in (0.28, 0.14):
        c = ball_case(hb)
        print(f"--- {c['name']}", flush=True)
        r = fe.checkpoint_solve(CKPT, c["name"], c, where=WHERE, post_fn=post, timeout_s=5400)
        wp = P.window_peaks(r, c["peak_in"])
        out[hb] = dict(key=r["key"], peak=r["peak_vm"], block=wp["2"], n_nodes=r.get("n_nodes"), mem_GB=r.get("mem_GB"))
        _save(c["name"], dict(part="TriggerReleaseBlock#1", fe_key=r["key"], where=WHERE, **post(r), window_peaks=wp,
                              warnings=r.get("warnings") or []))
        print(json.dumps(out[hb], default=float), flush=True)
        del r
    ch = 100.0 * (out[0.14]["block"]["vm_MPa"] - out[0.28]["block"]["vm_MPa"]) / out[0.14]["block"]["vm_MPa"]
    print(json.dumps(dict(two_density_change_pct=round(ch, 2), converged=abs(ch) <= 5.0)), flush=True)


if __name__ == "__main__":
    main()
